"""Pricing War-Gamer - Streamlit app centrada en el agente."""

from __future__ import annotations

import json
from copy import deepcopy

import pandas as pd
import plotly.express as px
import streamlit as st

from src.agent import answer_question, generate_recommendation
from src.calculations import calculate_all
from src.checkpoint import HumanCheckpointDecision
from src.config import BASE_DIR, MODEL_LABELS, PERSONA_DISCLAIMER, get_settings
from src.llm_client import LLMClient
from src.models import ModelResult
from src.personas import simulate_personas
from src.report import build_report_md, report_html_from_md
from src.traces import list_traces, read_trace, write_trace
from src.validation import ValidationError, input_warnings, validate_app_input
from ui.layout import apply_style, badge, page_header, status_badge

st.set_page_config(page_title="Pricing War-Gamer", page_icon="📊", layout="wide")
apply_style()

DEMO_PATH = BASE_DIR / "data" / "demo_studyflow.json"
QUICK_QUESTIONS = [
    "¿Por qué recomiendas este modelo?",
    "¿Qué modelo es más arriesgado?",
    "¿Qué pasaría si bajo la suscripción a 7 €?",
    "¿Qué precio podría ser más atractivo para un estudiante?",
    "¿Qué datos reales debería validar antes de decidir?",
]


def load_demo() -> dict:
    return json.loads(DEMO_PATH.read_text(encoding="utf-8"))


def init_state() -> None:
    defaults = {
        "app_input": load_demo(),
        "results": None,
        "persona_sim": None,
        "recommendation": None,
        "checkpoint": HumanCheckpointDecision().to_dict(),
        "chat_history": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = deepcopy(v)


def get_app_input():
    return validate_app_input(st.session_state.app_input)


def result_objects() -> dict[str, ModelResult]:
    return {k: ModelResult(**v) for k, v in (st.session_state.results or {}).items()}


def compute_all(save_trace: bool = True) -> None:
    app_input = get_app_input()
    results = calculate_all(app_input)
    st.session_state.results = {k: v.to_dict() for k, v in results.items()}
    rec = generate_recommendation(app_input, results, st.session_state.persona_sim)
    st.session_state.recommendation = rec
    ck = HumanCheckpointDecision(**st.session_state.checkpoint)
    ck.ai_recommended_model = rec.get("recommended_model")
    st.session_state.checkpoint = ck.to_dict()
    if save_trace:
        write_trace("calculation_and_recommendation", {
            "input": app_input.to_dict(),
            "results": st.session_state.results,
            "recommendation": rec,
            "checkpoint": st.session_state.checkpoint,
        })


def ensure_results() -> bool:
    if st.session_state.results is None:
        try:
            compute_all()
        except ValidationError as exc:
            st.error(str(exc))
            return False
    return True


def run_personas() -> None:
    if not ensure_results():
        return
    app_input = get_app_input()
    res_objs = result_objects()
    sim = simulate_personas(app_input, res_objs)
    st.session_state.persona_sim = sim
    rec = generate_recommendation(app_input, res_objs, sim)
    st.session_state.recommendation = rec
    ck = HumanCheckpointDecision(**st.session_state.checkpoint)
    ck.ai_recommended_model = rec.get("recommended_model")
    st.session_state.checkpoint = ck.to_dict()
    write_trace("persona_simulation", {"input": app_input.to_dict(), "persona_sim": sim, "recommendation": rec})


def run_task_evidence(task: str) -> str:
    app_input = get_app_input()
    results = calculate_all(app_input)
    if task == "A":
        payload = {"task": "A_comparador_pricing", "input": app_input.to_dict(), "results": {k: v.to_dict() for k, v in results.items()}}
        return str(write_trace("task_a_comparador", payload, subdir="demo"))
    if task == "B":
        sim = simulate_personas(app_input, results)
        st.session_state.persona_sim = sim
        payload = {"task": "B_buyer_personas", "input": app_input.to_dict(), "results": {k: v.to_dict() for k, v in results.items()}, "persona_simulation": sim}
        return str(write_trace("task_b_personas", payload, subdir="demo"))
    sim = st.session_state.persona_sim or simulate_personas(app_input, results)
    rec = generate_recommendation(app_input, results, sim)
    ck = HumanCheckpointDecision(ai_recommended_model=rec.get("recommended_model"))
    ck.confirm(rec.get("recommended_model"), "Confirmación de evidencia demo desde UI.", app_input.to_dict())
    payload = {"task": "C_recomendacion_human_checkpoint", "input": app_input.to_dict(), "results": {k: v.to_dict() for k, v in results.items()}, "persona_simulation": sim, "recommendation": rec, "human_checkpoint": ck.to_dict()}
    st.session_state.persona_sim = sim
    st.session_state.recommendation = rec
    st.session_state.checkpoint = ck.to_dict()
    return str(write_trace("task_c_recomendacion_checkpoint", payload, subdir="demo"))


def sidebar() -> str:
    settings = get_settings()
    llm = LLMClient().status
    st.sidebar.markdown("## Pricing War-Gamer")
    st.sidebar.caption("Agente de IA para pricing de startups")
    page = st.sidebar.radio(
        "Navegación",
        ["Agente (centro)", "Datos del escenario", "Cálculos y comparativa", "Personas simuladas", "Decisión humana", "Informe y trazas"],
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Estado del agente")
    st.sidebar.markdown(f"LLM: {status_badge(llm['available'], 'Disponible', 'Fallback local')}", unsafe_allow_html=True)
    st.sidebar.caption(f"Modelo: {llm['model']}")
    st.sidebar.caption(f"API key: {'Configurada' if llm['has_api_key'] else 'No configurada'}")
    st.sidebar.caption(f"Modelo :free: {'Sí' if llm['model_is_free'] else 'No'}")
    ck = st.session_state.checkpoint
    st.sidebar.caption(f"Checkpoint: {ck.get('decision_status', 'pending')}")
    st.sidebar.markdown("---")
    if st.sidebar.button("Cargar demo StudyFlow AI", use_container_width=True):
        for k in ["app_input", "results", "persona_sim", "recommendation", "checkpoint", "chat_history"]:
            st.session_state[k] = deepcopy(load_demo() if k == "app_input" else (HumanCheckpointDecision().to_dict() if k == "checkpoint" else ([] if k == "chat_history" else None)))
        st.rerun()
    if st.sidebar.button("Ejecutar análisis completo", use_container_width=True):
        try:
            compute_all()
            st.rerun()
        except ValidationError as exc:
            st.sidebar.error(str(exc))
    st.sidebar.caption(f"Entorno: {settings.app_env} | Presupuesto 0€")
    return page


def agent_panel():
    rec = st.session_state.recommendation
    sim = st.session_state.persona_sim
    llm = LLMClient().status
    ck = st.session_state.checkpoint
    st.markdown("<div class='pw-agent'>", unsafe_allow_html=True)
    st.markdown("### Agente de Pricing War-Gamer")
    st.markdown(
        f"{badge('PLN activo', 'info')} {badge('LLM free' if llm['available'] else 'Fallback local', 'ok' if llm['available'] else 'warn')} "
        f"{badge('Cálculos deterministas', 'ok')} {badge('Human Checkpoint obligatorio', 'warn')}",
        unsafe_allow_html=True,
    )
    if rec:
        st.markdown(f"#### Recomendación actual: {rec.get('recommended_label', 'N/A')}")
        st.write(rec.get("llm_summary", ""))
        c1, c2, c3 = st.columns(3)
        c1.metric("Modelo recomendado", rec.get("recommended_label", "N/A"))
        c2.metric("Personas simuladas", "3" if sim and sim.get("personas") else "0")
        c3.metric("Decisión humana", ck.get("decision_status", "pending"))
    else:
        st.info("Carga la demo o introduce datos y ejecuta el análisis para que el agente genere una recomendación.")
    st.markdown("</div>", unsafe_allow_html=True)


def render_agent_center() -> None:
    page_header("Agente (centro)", "El agente analiza datos, simula personas, recomienda y responde preguntas. La decisión final siempre es humana.")
    agent_panel()
    if not ensure_results():
        return
    rec = st.session_state.recommendation or {}
    sim = st.session_state.persona_sim

    c1, c2, c3 = st.columns(3)
    if c1.button("1) Recalcular análisis", use_container_width=True):
        compute_all()
        st.rerun()
    if c2.button("2) Simular Buyer Personas", use_container_width=True):
        run_personas()
        st.rerun()
    if c3.button("3) Ir a Decisión humana", use_container_width=True):
        st.session_state["nav_hint"] = "checkpoint"
        st.info("Abre la sección 'Decisión humana' en el menú lateral para confirmar la estrategia.")

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("<div class='pw-card'>", unsafe_allow_html=True)
        st.subheader("Qué está haciendo el agente")
        st.markdown("- **Comprende** el contexto del producto con PLN (extracción y clasificación).\n- **Usa** cálculos deterministas de pricing (no inventa números).\n- **Simula** 3 Buyer Personas hipotéticas.\n- **Recomienda** con riesgos, supuestos y validaciones.\n- **Espera** confirmación humana antes de aprobar la estrategia.", unsafe_allow_html=False)
        st.subheader("Justificación")
        for w in rec.get("why", []):
            st.write(f"- {w}")
        st.subheader("Riesgos principales")
        for r in rec.get("risks", [])[:5]:
            st.write(f"- {r}")
        st.subheader("Qué validar con clientes reales")
        for v in rec.get("what_to_validate", []):
            st.write(f"- {v}")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='pw-card'>", unsafe_allow_html=True)
        st.subheader("Evidencias rápidas de rúbrica")
        b1, b2, b3 = st.columns(3)
        if b1.button("Generar evidencia Tarea A", use_container_width=True):
            p = run_task_evidence("A"); st.success(f"Traza A: {p}")
        if b2.button("Generar evidencia Tarea B", use_container_width=True):
            p = run_task_evidence("B"); st.success(f"Traza B: {p}")
        if b3.button("Generar evidencia Tarea C", use_container_width=True):
            p = run_task_evidence("C"); st.success(f"Traza C: {p}")
        st.caption("Las tareas A/B/C quedan registradas en `traces/demo/`.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='pw-card'>", unsafe_allow_html=True)
        st.subheader("Chat con el agente")
        st.caption("Pregunta por recomendaciones, riesgos, escenarios y validaciones. Los what-if numéricos se recalculan con Python.")
        for q in QUICK_QUESTIONS:
            if st.button(q, key=f"qq_{q}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                ans = answer_question(q, get_app_input(), result_objects(), st.session_state.persona_sim, st.session_state.recommendation)
                st.session_state.chat_history.append({"role": "assistant", "content": ans})
                write_trace("qa_interaction", {"question": q, "answer": ans})
                st.rerun()
        for msg in st.session_state.chat_history[-10:]:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
        question = st.chat_input("Escribe tu pregunta al agente...")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            ans = answer_question(question, get_app_input(), result_objects(), st.session_state.persona_sim, st.session_state.recommendation)
            st.session_state.chat_history.append({"role": "assistant", "content": ans})
            write_trace("qa_interaction", {"question": question, "answer": ans})
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    if sim and sim.get("personas"):
        st.markdown("<div class='pw-card'>", unsafe_allow_html=True)
        st.subheader("Resumen de Buyer Personas")
        cols = st.columns(3)
        for col, key in zip(cols, ["price_sensitive", "enterprise", "early_adopter"]):
            p = sim["personas"].get(key, {})
            with col:
                st.markdown(f"**{p.get('persona','')}**")
                st.write(f"Modelo preferido: {p.get('preferred_model_label', 'N/A')}")
                st.write(f"Valor percibido: {p.get('perceived_value','N/A')}")
                st.caption(p.get("disclaimer", PERSONA_DISCLAIMER))
        st.markdown("</div>", unsafe_allow_html=True)

def render_config() -> None:
    page_header("Datos del escenario", "Configura el producto y los datos financieros. El agente usará estos datos para calcular, simular y recomendar.")
    agent_panel()
    data = deepcopy(st.session_state.app_input)
    with st.form("config_form"):
        st.subheader("Información del producto")
        p = data["product"]
        c1, c2 = st.columns(2)
        p["startup_name"] = c1.text_input("Nombre de la startup/producto", p.get("startup_name", ""))
        p["product_type"] = c2.text_input("Tipo de producto", p.get("product_type", ""))
        p["description"] = st.text_area("Descripción", p.get("description", ""), height=90)
        p["problem"] = st.text_area("Problema que resuelve", p.get("problem", ""), height=80)
        p["value_proposition"] = st.text_area("Propuesta de valor", p.get("value_proposition", ""), height=80)
        st.subheader("Datos financieros")
        f = data["financial"]
        c1, c2, c3, c4 = st.columns(4)
        f["fixed_monthly_costs"] = c1.number_input("Costes fijos mensuales (€)", min_value=0.0, value=float(f.get("fixed_monthly_costs", 0.0)), step=100.0)
        f["variable_cost_per_user"] = c2.number_input("Coste variable por usuario (€)", min_value=0.0, value=float(f.get("variable_cost_per_user", 0.0)), step=0.1)
        f["variable_cost_per_use"] = c3.number_input("Coste variable por uso (€)", min_value=0.0, value=float(f.get("variable_cost_per_use", 0.0)), step=0.01)
        f["other_costs"] = c4.number_input("Otros costes (€)", min_value=0.0, value=float(f.get("other_costs", 0.0)), step=50.0)
        c1, c2, c3, c4 = st.columns(4)
        f["active_users"] = c1.number_input("Usuarios activos estimados", min_value=0, value=int(f.get("active_users", 0)), step=10)
        f["avg_uses_per_user"] = c2.number_input("Usos medios por usuario", min_value=0.0, value=float(f.get("avg_uses_per_user", 0.0)), step=1.0)
        f["subscription_price"] = c3.number_input("Precio suscripción (€)", min_value=0.0, value=float(f.get("subscription_price", 0.0)), step=0.5)
        f["price_per_use"] = c4.number_input("Precio por uso (€)", min_value=0.0, value=float(f.get("price_per_use", 0.0)), step=0.05)
        c1, c2, c3 = st.columns(3)
        f["premium_price"] = c1.number_input("Precio premium (€)", min_value=0.0, value=float(f.get("premium_price", 0.0)), step=0.5)
        f["freemium_conversion_rate"] = c2.slider("Conversión freemium (%)", 0.0, 100.0, float(f.get("freemium_conversion_rate", 0.0)), 0.5)
        f["paid_users_planned"] = c3.number_input("Usuarios de pago previstos", min_value=0, value=int(f.get("paid_users_planned", 0)), step=1)
        f["free_users_planned"] = st.number_input("Usuarios gratuitos previstos", min_value=0, value=int(f.get("free_users_planned", 0)), step=10)
        submitted = st.form_submit_button("Guardar y recalcular con el agente", type="primary")
    if submitted:
        try:
            st.session_state.app_input = validate_app_input(data).to_dict()
            compute_all()
            st.success("Datos guardados. El agente ha recalculado la recomendación.")
        except ValidationError as exc:
            st.error(str(exc))


def render_pricing() -> None:
    page_header("Cálculos y comparativa", "Base determinista que usa el agente. La IA no inventa estos números.")
    agent_panel()
    if not ensure_results():
        return
    keys = ["suscripcion", "pago_por_uso", "freemium"]
    rows = []
    for k in keys:
        r = st.session_state.results[k]
        rows.append({"Modelo": r["label"], "Ingresos": r["revenue"], "Costes totales": r["total_costs"], "Beneficio": r["profit"], "Margen %": r["margin_pct"], "Break-even": r["break_even"]})
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    chart_df = df.copy()
    for col in ["Ingresos", "Costes totales", "Beneficio", "Margen %"]:
        chart_df[col] = pd.to_numeric(chart_df[col], errors="coerce")
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.bar(chart_df.melt(id_vars="Modelo", value_vars=["Ingresos", "Costes totales", "Beneficio"]), x="Modelo", y="value", color="variable", barmode="group", title="Comparativa financiera"), use_container_width=True)
    c2.plotly_chart(px.bar(chart_df, x="Modelo", y="Margen %", title="Margen (%)", color="Modelo"), use_container_width=True)


def render_personas() -> None:
    page_header("Personas simuladas", "El agente simula 3 Buyer Personas hipotéticas. No son clientes reales.")
    agent_panel()
    if not ensure_results():
        return
    st.markdown(f"<div class='disclaimer'>{PERSONA_DISCLAIMER}</div>", unsafe_allow_html=True)
    if st.button("Generar/actualizar simulación de Buyer Personas", type="primary"):
        run_personas(); st.success("Simulación de personas actualizada.")
    sim = st.session_state.persona_sim
    if not sim:
        st.info("Aún no se ha generado la simulación."); return
    cols = st.columns(3)
    for col, key in zip(cols, ["price_sensitive", "enterprise", "early_adopter"]):
        p = sim.get("personas", {}).get(key, {})
        with col:
            st.markdown(f"### {p.get('persona','')}")
            st.write(f"**Modelo preferido:** {p.get('preferred_model_label', p.get('preferred_model','N/A'))}")
            st.write(f"**Valor percibido:** {p.get('perceived_value','N/A')}")
            for o in p.get("objections", [])[:3]: st.write(f"- {o}")


def render_checkpoint() -> None:
    page_header("Decisión humana", "El agente recomienda, pero la decisión final la tomas tú. Ninguna estrategia queda aprobada sin confirmación explícita.")
    agent_panel()
    if not ensure_results():
        return
    rec = st.session_state.recommendation or {}
    ck = HumanCheckpointDecision(**st.session_state.checkpoint)
    ck.ai_recommended_model = rec.get("recommended_model")
    st.markdown(f"<div class='pw-card'><b>Recomendación IA (orientativa):</b> {MODEL_LABELS.get(ck.ai_recommended_model, ck.ai_recommended_model or 'N/A')}</div>", unsafe_allow_html=True)
    options = ["suscripcion", "pago_por_uso", "freemium"]
    labels = [MODEL_LABELS[o] for o in options]
    default_idx = options.index(ck.selected_model) if ck.selected_model in options else options.index(ck.ai_recommended_model) if ck.ai_recommended_model in options else 0
    selected_model = options[labels.index(st.selectbox("Estrategia seleccionada por el fundador", labels, index=default_idx))]
    comment = st.text_area("Comentario / justificación del fundador", value=ck.founder_comment, height=100)
    c1, c2, c3 = st.columns(3)
    if c1.button("Confirmar estrategia final", type="primary"):
        ck.confirm(selected_model=selected_model, founder_comment=comment, modified_inputs=deepcopy(st.session_state.app_input))
        st.session_state.checkpoint = ck.to_dict(); write_trace("human_checkpoint_confirmed", st.session_state.checkpoint); st.success(f"Estrategia confirmada: {MODEL_LABELS[selected_model]}.")
    if c2.button("Rechazar recomendación IA"):
        ck.reject(founder_comment=comment); ck.selected_model = selected_model; st.session_state.checkpoint = ck.to_dict(); write_trace("human_checkpoint_rejected", st.session_state.checkpoint); st.warning("Recomendación IA rechazada.")
    if c3.button("Solicitar nueva simulación"):
        compute_all(); st.success("Simulación recalculada.")
    st.json(st.session_state.checkpoint)


def render_report_traces() -> None:
    page_header("Informe y trazas", "Exporta el informe final y revisa la evidencia del agente y de la decisión humana.")
    agent_panel()
    if not ensure_results():
        return
    state = {"product": st.session_state.app_input.get("product", {}), "financial": st.session_state.app_input.get("financial", {}), "results": st.session_state.results, "persona_sim": st.session_state.persona_sim or {}, "recommendation": st.session_state.recommendation or {}, "checkpoint": st.session_state.checkpoint}
    md = build_report_md(state); html = report_html_from_md(md)
    c1, c2 = st.columns(2)
    c1.download_button("Descargar informe Markdown", md, file_name="informe_pricing_war_gamer.md", mime="text/markdown")
    c2.download_button("Descargar informe HTML", html, file_name="informe_pricing_war_gamer.html", mime="text/html")
    with st.expander("Vista previa del informe"): st.markdown(md)
    traces = list_traces(100)
    if traces:
        selected = st.selectbox("Selecciona una traza", [str(p.relative_to(BASE_DIR)) for p in traces])
        st.json(read_trace(BASE_DIR / selected))
    else:
        st.info("No hay trazas todavía.")


def main() -> None:
    init_state()
    page = sidebar()
    {"Agente (centro)": render_agent_center, "Datos del escenario": render_config, "Cálculos y comparativa": render_pricing, "Personas simuladas": render_personas, "Decisión humana": render_checkpoint, "Informe y trazas": render_report_traces}[page]()


if __name__ == "__main__":
    main()
