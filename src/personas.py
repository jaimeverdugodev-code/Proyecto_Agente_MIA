"""Simulación de Buyer Personas con LLM gratuito o fallback local.

Todas las salidas deben marcarse como simulación hipotética.
"""

from __future__ import annotations

import json
from typing import Any

from .config import PERSONA_DISCLAIMER
from .llm_client import LLMClient
from .models import AppInput, ModelResult
from .nlp import classify_persona_fit


PERSONA_DEFS = {
    "price_sensitive": {
        "name": "Cliente sensible al precio",
        "profile": "Presupuesto limitado, compara alternativas, valora versión gratuita y relación calidad-precio.",
    },
    "enterprise": {
        "name": "Cliente profesional / Enterprise",
        "profile": "Valora fiabilidad, soporte, seguridad, productividad y continuidad; acepta precio mayor si hay valor claro.",
    },
    "early_adopter": {
        "name": "Early Adopter",
        "profile": "Le gusta probar novedades, valora innovación y acceso temprano; tolera experimentación si ve diferencial.",
    },
}


def _model_price(app_input: AppInput, model_key: str) -> float:
    f = app_input.financial
    return {
        "suscripcion": f.subscription_price,
        "pago_por_uso": f.price_per_use,
        "freemium": f.premium_price,
    }.get(model_key, 0.0)


def _fallback_preferred_model(persona_key: str, results: dict[str, ModelResult], app_input: AppInput) -> str:
    # Heurística simple y transparente basada en perfil
    if persona_key == "price_sensitive":
        # Prefiere freemium si hay plan gratis, si no el menor precio visible
        if app_input.financial.free_users_planned > 0 or app_input.financial.freemium_conversion_rate >= 0:
            return "freemium"
        prices = {k: _model_price(app_input, k) for k in results}
        return min(prices, key=lambda k: prices[k] if prices[k] > 0 else float("inf"))
    if persona_key == "enterprise":
        # Valora suscripción por previsibilidad si no es claramente inviable
        sub = results.get("suscripcion")
        if sub and isinstance(sub.profit, (int, float)) and sub.profit >= 0:
            return "suscripcion"
        # si suscripción pierde, puede aceptar freemium premium o pago por uso según margen
        best = max(results.items(), key=lambda kv: kv[1].profit if isinstance(kv[1].profit, (int, float)) else -10**12)
        return best[0]
    # early adopter
    if app_input.financial.premium_price > 0:
        return "freemium"
    return "suscripcion"


def _fallback_persona(persona_key: str, app_input: AppInput, results: dict[str, ModelResult]) -> dict[str, Any]:
    persona = PERSONA_DEFS[persona_key]
    fin = app_input.financial
    fit = classify_persona_fit(persona_key, app_input)
    preferred = _fallback_preferred_model(persona_key, results, app_input)
    preferred_price = _model_price(app_input, preferred)

    if persona_key == "price_sensitive":
        reasonable = round(min(preferred_price, fin.subscription_price, fin.premium_price or preferred_price) * 0.9, 2)
        expensive = round(max(preferred_price, fin.subscription_price, fin.premium_price) * 1.2, 2)
        objections = [
            "El precio mensual puede ser alto frente a alternativas gratuitas.",
            "Necesita ver valor claro antes de pagar.",
            "Puede abandonar si la versión gratis es demasiado limitada o demasiado cara la premium.",
        ]
        pay_features = ["Funciones esenciales claras", "Límite gratuito útil", "Descuentos para estudiantes/anual"]
    elif persona_key == "enterprise":
        reasonable = round(max(fin.subscription_price, fin.premium_price) * 1.0, 2)
        expensive = round(max(fin.subscription_price, fin.premium_price) * 1.8, 2)
        objections = [
            "Falta de soporte, SLA o garantías de continuidad.",
            "Riesgo de seguridad o integración insuficiente.",
            "Un precio demasiado bajo puede generar desconfianza sobre calidad.",
        ]
        pay_features = ["Seguridad y cumplimiento", "Soporte prioritario", "Integraciones y analítica", "Fiabilidad"]
    else:
        reasonable = round(max(fin.subscription_price, fin.premium_price, fin.price_per_use * 20) * 1.0, 2)
        expensive = round(reasonable * 1.7, 2)
        objections = [
            "Si no hay novedades diferenciadas, pierde interés.",
            "Puede no pagar si la versión gratuita cubre lo básico.",
        ]
        pay_features = ["Acceso temprano a funciones IA", "Novedades frecuentes", "Límites ampliados", "Personalización"]

    return {
        "persona": persona["name"],
        "profile": persona["profile"],
        "disclaimer": PERSONA_DISCLAIMER,
        "mode": "fallback_local",
        "fit": fit,
        "perceived_value": "Alto" if fit["fit_score"] >= 0.7 else "Medio",
        "reasonable_price": reasonable,
        "expensive_price": expensive,
        "preferred_model": preferred,
        "preferred_model_label": {"suscripcion": "Suscripción fija", "pago_por_uso": "Pago por uso", "freemium": "Freemium"}[preferred],
        "objections": objections,
        "pay_features": pay_features,
        "abandonment_reasons": [
            "No percibe valor suficiente frente al precio.",
            "La fricción de uso o onboarding es alta.",
        ],
        "hypothetical_willingness": "Podría pagar si el valor percibido supera el precio y el riesgo." ,
        "analysis": (
            f"Basado en reglas locales, {persona['name']} muestra ajuste {fit['fit_score']:.2f}. "
            f"Modelo preferido hipotético: {preferred}. Esta salida es una simulación, no investigación real."
        ),
    }


def _llm_persona(persona_key: str, app_input: AppInput, results: dict[str, ModelResult], client: LLMClient) -> dict[str, Any] | None:
    persona = PERSONA_DEFS[persona_key]
    system = (
        "Eres un simulador de Buyer Persona para pricing. Responde SOLO JSON válido. "
        "No inventes datos de mercado ni estadísticas reales. "
        "Incluye el aviso: 'Simulación hipotética de Buyer Persona. No representa investigación real de clientes.'"
    )
    calc_summary = {
        k: {
            "label": v.label,
            "revenue": v.revenue,
            "total_costs": v.total_costs,
            "profit": v.profit,
            "margin_pct": v.margin_pct,
            "break_even": v.break_even,
            "warnings": v.warnings,
        }
        for k, v in results.items()
    }
    user = json.dumps(
        {
            "persona": persona,
            "product": app_input.product.__dict__,
            "financial": app_input.financial.__dict__,
            "deterministic_results": calc_summary,
            "required_fields": [
                "persona", "disclaimer", "perceived_value", "reasonable_price", "expensive_price",
                "preferred_model", "objections", "pay_features", "abandonment_reasons",
                "hypothetical_willingness", "analysis"
            ],
        },
        ensure_ascii=False,
    )
    content = client.chat(system, user)
    if not content:
        return None
    try:
        # extraer JSON si viene envuelto
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1:
            content = content[start : end + 1]
        data = json.loads(content)
    except Exception:  # noqa: BLE001
        return None
    data["mode"] = "llm_free"
    data["disclaimer"] = PERSONA_DISCLAIMER
    data["persona"] = persona["name"]
    data["profile"] = persona["profile"]
    # normalizar preferred_model
    pm = str(data.get("preferred_model", "")).lower()
    if "uso" in pm:
        data["preferred_model"] = "pago_por_uso"
    elif "freemium" in pm or "gratis" in pm:
        data["preferred_model"] = "freemium"
    elif "suscrip" in pm:
        data["preferred_model"] = "suscripcion"
    elif data.get("preferred_model") not in results:
        data["preferred_model"] = _fallback_preferred_model(persona_key, results, app_input)
    data["preferred_model_label"] = {"suscripcion": "Suscripción fija", "pago_por_uso": "Pago por uso", "freemium": "Freemium"}.get(data["preferred_model"], data["preferred_model"])
    return data


def simulate_personas(app_input: AppInput, results: dict[str, ModelResult]) -> dict[str, Any]:
    client = LLMClient()
    personas = {}
    used_llm = False
    for key in PERSONA_DEFS:
        llm_result = _llm_persona(key, app_input, results, client)
        if llm_result:
            personas[key] = llm_result
            used_llm = True
        else:
            personas[key] = _fallback_persona(key, app_input, results)
    return {
        "personas": personas,
        "mode": "llm_free" if used_llm else "fallback_local",
        "llm_status": client.status,
        "disclaimer": PERSONA_DISCLAIMER,
    }
