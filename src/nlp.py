"""Capacidades PLN basadas en reglas/heurísticas transparentes.

Estas funciones aportan extracción, clasificación e interpretación básica
sin depender de un LLM externo. El LLM, cuando está disponible, complementa
la generación; los cálculos siguen siendo deterministas.
"""

from __future__ import annotations

import re
from typing import Any

from .models import AppInput


FEATURE_KEYWORDS = {
    "automatizacion": ["automat", "resum", "planific", "organiza", "tarea"],
    "colaboracion": ["equipo", "compart", "colabor"],
    "seguridad": ["segur", "privac", "cumpl", "gdpr", "sso"],
    "soporte": ["soporte", "ayuda", "onboarding", "cliente"],
    "analitica": ["analit", "métrica", "reporte", "dashboard"],
    "integracion": ["integr", "api", "conecta"],
    "innovacion": ["ia", "intelig", "nuevo", "avanz", "innov"],
}


def extract_text_signals(app_input: AppInput) -> dict[str, Any]:
    p = app_input.product
    text = " ".join(
        [p.description, p.problem, p.value_proposition, p.main_features, p.differentiation, p.target_audience]
    ).lower()
    features_found = []
    for label, kws in FEATURE_KEYWORDS.items():
        if any(kw in text for kw in kws):
            features_found.append(label)
    price_sensitivity_hint = any(w in text for w in ["estudiante", "bajo coste", "barato", "económ", "gratis"])
    enterprise_hint = any(w in text for w in ["empresa", "equipo", "profesional", "productividad", "segur"])
    early_adopter_hint = any(w in text for w in ["innov", "nuevo", "beta", "temprano", "ia"])
    return {
        "features_detected": features_found,
        "audience_hints": {
            "price_sensitive": price_sensitivity_hint,
            "enterprise": enterprise_hint,
            "early_adopter": early_adopter_hint,
        },
        "summary": {
            "startup": p.startup_name or "Startup sin nombre",
            "problem": p.problem or "No especificado",
            "value_proposition": p.value_proposition or "No especificada",
        },
    }


def classify_persona_fit(persona_key: str, app_input: AppInput) -> dict[str, Any]:
    signals = extract_text_signals(app_input)
    features = set(signals["features_detected"])
    score = 0.5
    reasons = []
    if persona_key == "price_sensitive":
        if signals["audience_hints"]["price_sensitive"]:
            score += 0.2
            reasons.append("El público/descripcion sugiere sensibilidad al precio.")
        if "automatizacion" in features:
            score += 0.1
            reasons.append("La automatización puede justificar valor con coste controlado.")
        if not reasons:
            reasons.append("Se aplica perfil genérico sensible al precio.")
    elif persona_key == "enterprise":
        if signals["audience_hints"]["enterprise"]:
            score += 0.2
            reasons.append("La propuesta menciona necesidades profesionales/empresariales.")
        for f in ["seguridad", "soporte", "analitica", "integracion"]:
            if f in features:
                score += 0.05
                reasons.append(f"Se detecta señal relevante para empresa: {f}.")
        if not reasons:
            reasons.append("Se aplica perfil profesional genérico.")
    elif persona_key == "early_adopter":
        if signals["audience_hints"]["early_adopter"]:
            score += 0.2
            reasons.append("La propuesta destaca innovación o IA.")
        if "innovacion" in features:
            score += 0.1
            reasons.append("Se detectan atributos innovadores.")
        if not reasons:
            reasons.append("Se aplica perfil early adopter genérico.")
    return {"fit_score": round(min(score, 0.99), 2), "reasons": reasons, "features_detected": signals["features_detected"]}


def detect_intent(question: str) -> str:
    q = (question or "").lower()
    if any(w in q for w in ["por qué", "porque", "recomiend", "razón"]):
        return "why_recommendation"
    if any(w in q for w in ["qué pasaría", "que pasaria", "si bajo", "si subo", "cambio el precio", "cambiar precio"]):
        return "what_if"
    if any(w in q for w in ["riesg", "más arriesgado", "mas arriesgado"]):
        return "risk"
    if any(w in q for w in ["estudiante", "atractivo", "sensible al precio", "barato"]):
        return "price_sensitivity"
    if any(w in q for w in ["validar", "datos reales", "clientes reales", "entrevista"]):
        return "validation"
    return "general"
