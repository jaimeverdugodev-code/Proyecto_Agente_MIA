"""Agente de recomendación y Q&A.

Combina datos, cálculos deterministas, simulaciones y supuestos.
No toma decisiones irreversibles ni garantiza éxito.
"""

from __future__ import annotations

import re
from typing import Any

from .config import MODEL_LABELS
from .llm_client import LLMClient
from .models import AppInput, ModelResult
from .nlp import detect_intent, extract_text_signals
from .scenarios import numeric_or_none


def _score_models(results: dict[str, ModelResult], persona_sim: dict[str, Any] | None) -> dict[str, float]:
    scores = {k: 0.0 for k in results}
    # Financial score
    profits = {k: numeric_or_none(r.profit) for k, r in results.items()}
    valid_profits = [p for p in profits.values() if p is not None]
    max_p = max(valid_profits) if valid_profits else 0
    min_p = min(valid_profits) if valid_profits else 0
    for k, r in results.items():
        p = profits[k]
        if p is None:
            scores[k] -= 1.0
        else:
            if max_p != min_p:
                scores[k] += 2.0 * (p - min_p) / (max_p - min_p)
            else:
                scores[k] += 1.0
            if p < 0:
                scores[k] -= 0.8
        margin = numeric_or_none(r.margin_pct)
        if margin is not None:
            scores[k] += max(min(margin / 100.0, 1.0), -1.0)
        if r.break_even is None or r.break_even == "No calculable con los datos actuales":
            scores[k] -= 0.2
    # Persona score
    if persona_sim and persona_sim.get("personas"):
        for persona in persona_sim["personas"].values():
            pref = persona.get("preferred_model")
            if pref in scores:
                scores[pref] += 1.0
    return scores


def generate_recommendation(
    app_input: AppInput,
    results: dict[str, ModelResult],
    persona_sim: dict[str, Any] | None,
) -> dict[str, Any]:
    signals = extract_text_signals(app_input)
    scores = _score_models(results, persona_sim)
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    recommended = ranked[0][0] if ranked else "suscripcion"
    rec_result = results[recommended]

    persona_votes: dict[str, list[str]] = {}
    if persona_sim and persona_sim.get("personas"):
        for p in persona_sim["personas"].values():
            pref = p.get("preferred_model", "")
            persona_votes.setdefault(pref, []).append(p.get("persona", "Persona"))

    risks = []
    assumptions = []
    for r in results.values():
        for risk in r.risks:
            risks.append(f"{r.label}: {risk}")
        for a in r.assumptions:
            assumptions.append(f"{r.label}: {a}")
    # dedupe preserving order
    risks = list(dict.fromkeys(risks))[:8]
    assumptions = list(dict.fromkeys(assumptions))[:10]

    why = [
        f"Obtiene la mejor puntuación global ({scores[recommended]:.2f}) combinando viabilidad financiera y ajuste con personas.",
    ]
    if isinstance(rec_result.profit, (int, float)):
        why.append(f"Beneficio estimado: {rec_result.profit:.2f} € con margen {rec_result.margin_pct}.")
    if rec_result.break_even != "No calculable con los datos actuales":
        why.append(f"Punto de equilibrio: {rec_result.break_even} {rec_result.break_even_unit}.")
    if persona_votes.get(recommended):
        why.append(f"Personas que lo prefieren: {', '.join(persona_votes[recommended])}.")

    what_to_validate = [
        "Entrevistar clientes reales para validar disposición a pagar.",
        "Probar precios con experimentos A/B o pilotos controlados.",
        "Medir costes reales por usuario/uso y tasa de conversión.",
        "Revisar churn, retención y percepción de valor tras uso real.",
    ]

    recommendation = {
        "recommended_model": recommended,
        "recommended_label": MODEL_LABELS[recommended],
        "scores": scores,
        "ranking": [{"model": k, "label": MODEL_LABELS[k], "score": round(v, 3)} for k, v in ranked],
        "why": why,
        "persona_votes": persona_votes,
        "risks": risks,
        "assumptions": assumptions,
        "limitations": [
            "Las simulaciones de personas son hipotéticas y no sustituyen investigación real.",
            "Los resultados dependen de la calidad de los datos introducidos.",
            "No se garantiza rentabilidad ni éxito comercial.",
        ],
        "what_to_validate": what_to_validate,
        "nlp_signals": signals,
        "disclaimer": "Recomendación orientativa basada en datos introducidos, cálculos deterministas y simulaciones hipotéticas. La decisión final corresponde al fundador.",
    }

    # Optional LLM enrichment
    client = LLMClient()
    if client.status["available"]:
        system = (
            "Eres un asesor de pricing para startups. Usa solo los datos proporcionados. "
            "No inventes cifras ni datos de mercado. Sé claro, prudente y estructurado en español."
        )
        user = (
            f"Producto: {app_input.product.startup_name}. Problema: {app_input.product.problem}. "
            f"Propuesta: {app_input.product.value_proposition}. "
            f"Resultados: { {k:{'profit':v.profit,'margin':v.margin_pct,'break_even':v.break_even} for k,v in results.items()} }. "
            f"Votos personas: {persona_votes}. Recomendado: {MODEL_LABELS[recommended]}. "
            "Genera un resumen ejecutivo breve (max 120 palabras) con justificación, riesgo principal y siguiente validación."
        )
        text = client.chat(system, user)
        recommendation["llm_summary"] = text
        recommendation["mode"] = "llm_free"
    else:
        recommendation["llm_summary"] = (
            f"Recomendación preliminar: {MODEL_LABELS[recommended]}. "
            "Se basa en cálculos deterministas y simulaciones locales. "
            "Valida precios y conversión con clientes reales antes de decidir."
        )
        recommendation["mode"] = "fallback_local"
    recommendation["llm_status"] = client.status
    return recommendation


def answer_question(
    question: str,
    app_input: AppInput,
    results: dict[str, ModelResult],
    persona_sim: dict[str, Any] | None,
    recommendation: dict[str, Any] | None,
) -> str:
    intent = detect_intent(question)
    rec_model = (recommendation or {}).get("recommended_model")
    rec_label = MODEL_LABELS.get(rec_model, "No disponible")

    if intent == "why_recommendation":
        if not recommendation:
            return "Aún no hay recomendación generada. Ejecuta primero la simulación/recomendación."
        why = "; ".join(recommendation.get("why", [])[:3])
        return f"Recomiendo {rec_label} porque {why}. Recuerda: es orientativa y la decisión final es tuya."

    if intent == "risk":
        lines = []
        for k, r in results.items():
            lines.append(f"- {r.label}: " + (", ".join(r.risks[:2]) if r.risks else "Sin riesgos destacados con datos actuales."))
        return "Riesgos principales por modelo:\n" + "\n".join(lines)

    if intent == "validation":
        vals = (recommendation or {}).get("what_to_validate", [])
        if not vals:
            vals = ["Entrevistar clientes reales", "Medir costes reales", "Probar precios con pilotos"]
        return "Datos reales a validar antes de decidir:\n" + "\n".join(f"- {v}" for v in vals)

    if intent == "price_sensitivity":
        if persona_sim and persona_sim.get("personas", {}).get("price_sensitive"):
            p = persona_sim["personas"]["price_sensitive"]
            return (
                f"Para el perfil sensible al precio, el precio razonable hipotético es {p.get('reasonable_price')} "
                f"y el caro {p.get('expensive_price')}. Prefiere {p.get('preferred_model_label')}. "
                f"{p.get('disclaimer', '')}"
            )
        return "No hay simulación del perfil sensible al precio disponible."

    if intent == "what_if":
        # Simple deterministic what-if: detect number and adjust subscription/premium/use price heuristically
        nums = re.findall(r"\d+(?:[\.,]\d+)?", question)
        if nums:
            value = float(nums[0].replace(",", "."))
            q = question.lower()
            from .calculations import calculate_all
            fin = app_input.financial
            # clone via dict
            from dataclasses import asdict
            fin_dict = asdict(fin)
            if "suscrip" in q:
                fin_dict["subscription_price"] = value
                changed = "precio de suscripción"
            elif "uso" in q:
                fin_dict["price_per_use"] = value
                changed = "precio por uso"
            elif "premium" in q or "freemium" in q:
                fin_dict["premium_price"] = value
                changed = "precio premium"
            elif "conversi" in q:
                fin_dict["freemium_conversion_rate"] = min(max(value, 0), 100)
                changed = "tasa de conversión freemium"
            else:
                fin_dict["subscription_price"] = value
                changed = "precio de suscripción (supuesto)"
            from .models import FinancialInput
            new_fin = FinancialInput(**fin_dict)
            new_input = AppInput(product=app_input.product, financial=new_fin)
            new_results = calculate_all(new_input)
            parts = []
            for k, r in new_results.items():
                parts.append(f"{r.label}: beneficio {r.profit}, margen {r.margin_pct}")
            return f"Simulación what-if ({changed}={value}): " + "; ".join(parts) + ". Recalcula en la UI para ver gráficos actualizados."
        return "Puedo simular escenarios si indicas un valor numérico, por ejemplo: '¿Qué pasaría si bajo la suscripción a 7 €?'."

    # general
    best = max(results.items(), key=lambda kv: numeric_or_none(kv[1].profit) if numeric_or_none(kv[1].profit) is not None else -10**12)
    return (
        f"Con los datos actuales, el modelo con mayor beneficio estimado es {best[1].label} ({best[1].profit}). "
        f"La recomendación del agente es {rec_label}. Puedo explicar riesgos, comparar modelos o simular cambios de precio."
    )
