"""Generación de informe final en Markdown/HTML descargable."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from .config import MODEL_LABELS, PERSONA_DISCLAIMER


def _fmt(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if isinstance(value, int):
        return f"{value:,}".replace(",", ".")
    return str(value)


def build_report_md(state: dict[str, Any]) -> str:
    product = state.get("product", {})
    financial = state.get("financial", {})
    results = state.get("results", {})
    personas = state.get("persona_sim", {}).get("personas", {})
    recommendation = state.get("recommendation", {})
    checkpoint = state.get("checkpoint", {})
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append(f"# Informe de Pricing — {product.get('startup_name', 'Startup')}")
    lines.append("")
    lines.append(f"**Fecha de generación:** {now}  ")
    lines.append("**Herramienta:** Pricing War-Gamer (AI Pricing Simulator for Founders)  ")
    lines.append("**Aviso:** Resultados estimados basados en datos introducidos y cálculos deterministas. Las simulaciones de personas son hipotéticas.")
    lines.append("")

    lines.append("## 1. Datos del producto")
    for k, label in [
        ("startup_name", "Startup"), ("description", "Descripción"), ("problem", "Problema"),
        ("value_proposition", "Propuesta de valor"), ("target_audience", "Público objetivo"),
        ("product_type", "Tipo de producto"), ("sector", "Sector"), ("country", "País/mercado"),
        ("main_features", "Características"), ("differentiation", "Diferenciación"),
    ]:
        if product.get(k):
            lines.append(f"- **{label}:** {product.get(k)}")
    lines.append("")

    lines.append("## 2. Datos financieros introducidos")
    for k, label in [
        ("fixed_monthly_costs", "Costes fijos mensuales (€)"), ("variable_cost_per_user", "Coste variable por usuario (€)"),
        ("variable_cost_per_use", "Coste variable por uso (€)"), ("potential_customers", "Clientes potenciales"),
        ("active_users", "Usuarios activos"), ("avg_uses_per_user", "Usos medios por usuario"),
        ("subscription_price", "Precio suscripción (€)"), ("price_per_use", "Precio por uso (€)"),
        ("premium_price", "Precio premium (€)"), ("freemium_conversion_rate", "Conversión freemium (%)"),
        ("free_users_planned", "Usuarios gratuitos previstos"), ("paid_users_planned", "Usuarios de pago previstos"),
        ("other_costs", "Otros costes (€)"),
    ]:
        lines.append(f"- **{label}:** {_fmt(financial.get(k, 0))}")
    lines.append("")

    lines.append("## 3. Comparativa de modelos (cálculos deterministas)")
    lines.append("")
    lines.append("| Modelo | Ingresos | Costes totales | Beneficio | Margen % | Punto equilibrio |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for key in ["suscripcion", "pago_por_uso", "freemium"]:
        r = results.get(key, {})
        lines.append(
            f"| {MODEL_LABELS.get(key,key)} | {_fmt(r.get('revenue'))} | {_fmt(r.get('total_costs'))} | {_fmt(r.get('profit'))} | {_fmt(r.get('margin_pct'))} | {_fmt(r.get('break_even'))} {r.get('break_even_unit','')} |"
        )
    lines.append("")
    for key in ["suscripcion", "pago_por_uso", "freemium"]:
        r = results.get(key, {})
        lines.append(f"### {MODEL_LABELS.get(key,key)}")
        lines.append(f"- **Supuestos:** {'; '.join(r.get('assumptions', [])) or 'N/A'}")
        lines.append(f"- **Ventajas:** {'; '.join(r.get('advantages', []))}")
        lines.append(f"- **Inconvenientes:** {'; '.join(r.get('disadvantages', []))}")
        lines.append(f"- **Riesgos:** {'; '.join(r.get('risks', []))}")
        if r.get("warnings"):
            lines.append(f"- **Avisos:** {'; '.join(r.get('warnings', []))}")
        lines.append("")

    lines.append("## 4. Simulación de Buyer Personas")
    lines.append("")
    lines.append(f"> {PERSONA_DISCLAIMER}")
    lines.append("")
    for p in personas.values():
        lines.append(f"### {p.get('persona')}")
        lines.append(f"- **Perfil:** {p.get('profile','')}")
        lines.append(f"- **Valor percibido:** {p.get('perceived_value','')}")
        lines.append(f"- **Precio razonable hipotético:** {_fmt(p.get('reasonable_price'))}")
        lines.append(f"- **Precio caro hipotético:** {_fmt(p.get('expensive_price'))}")
        lines.append(f"- **Modelo preferido:** {p.get('preferred_model_label', p.get('preferred_model',''))}")
        lines.append(f"- **Objeciones:** {'; '.join(p.get('objections', []))}")
        lines.append(f"- **Funcionalidades por las que pagaría:** {'; '.join(p.get('pay_features', []))}")
        lines.append(f"- **Motivos de abandono:** {'; '.join(p.get('abandonment_reasons', []))}")
        lines.append(f"- **Disposición hipotética:** {p.get('hypothetical_willingness','')}")
        lines.append(f"- **Análisis:** {p.get('analysis','')}")
        lines.append("")

    lines.append("## 5. Recomendación del agente")
    rec = recommendation
    lines.append(f"- **Modelo recomendado:** {rec.get('recommended_label','N/A')}")
    lines.append(f"- **Modo:** {rec.get('mode','N/A')}")
    lines.append(f"- **Justificación:**")
    for why in rec.get("why", []):
        lines.append(f"  - {why}")
    lines.append(f"- **Riesgos:**")
    for r in rec.get("risks", []):
        lines.append(f"  - {r}")
    lines.append(f"- **Supuestos:**")
    for a in rec.get("assumptions", []):
        lines.append(f"  - {a}")
    lines.append(f"- **Limitaciones:**")
    for l in rec.get("limitations", []):
        lines.append(f"  - {l}")
    lines.append(f"- **Qué validar con clientes reales:**")
    for v in rec.get("what_to_validate", []):
        lines.append(f"  - {v}")
    lines.append("")
    lines.append(f"> {rec.get('disclaimer','La decisión final corresponde al fundador.')}")
    lines.append("")

    lines.append("## 6. Human Checkpoint / Decisión humana")
    lines.append(f"- **Estado:** {checkpoint.get('decision_status','pending')}")
    lines.append(f"- **Recomendación IA:** {MODEL_LABELS.get(checkpoint.get('ai_recommended_model',''), checkpoint.get('ai_recommended_model','N/A'))}")
    lines.append(f"- **Estrategia seleccionada por el fundador:** {MODEL_LABELS.get(checkpoint.get('selected_model',''), checkpoint.get('selected_model','Pendiente'))}")
    lines.append(f"- **Comentario del fundador:** {checkpoint.get('founder_comment','') or 'Sin comentarios'}")
    lines.append(f"- **Confirmado en (UTC):** {checkpoint.get('confirmed_at_utc','Pendiente')}")
    lines.append("")
    lines.append("---")
    lines.append("*Informe generado automáticamente por Pricing War-Gamer. No constituye asesoramiento financiero ni garantía de resultados.*")
    return "\n".join(lines)


def report_html_from_md(md: str) -> str:
    # Simple markdown-to-html conversion for download; keeps dependencies minimal.
    import html
    import re as _re
    body = html.escape(md)
    body = _re.sub(r"^# (.*)$", r"<h1>\1</h1>", body, flags=_re.M)
    body = _re.sub(r"^## (.*)$", r"<h2>\1</h2>", body, flags=_re.M)
    body = _re.sub(r"^### (.*)$", r"<h3>\1</h3>", body, flags=_re.M)
    body = _re.sub(r"^> (.*)$", r"<blockquote>\1</blockquote>", body, flags=_re.M)
    body = _re.sub(r"^- \*\*(.*?)\*\*: (.*)$", r"<li><strong>\1:</strong> \2</li>", body, flags=_re.M)
    body = _re.sub(r"^- (.*)$", r"<li>\1</li>", body, flags=_re.M)
    body = _re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", body)
    body = _re.sub(r"\n", "<br>\n", body)
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Informe Pricing War-Gamer</title>
    <style>body{{font-family:Arial,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1f2937}} table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #d1d5db;padding:.5rem}} blockquote{{border-left:4px solid #3b82f6;padding:.5rem 1rem;background:#eff6ff}}</style>
    </head><body>{body}</body></html>"""
