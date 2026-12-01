"""Pricing War-Gamer - Flask app (HTML UI)."""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file, session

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

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "pricing-war-gamer-dev-secret")

DEMO_PATH = BASE_DIR / "data" / "demo_studyflow.json"


def load_demo() -> dict:
    return json.loads(DEMO_PATH.read_text(encoding="utf-8"))


def init_state() -> None:
    session.setdefault("app_input", load_demo())
    session.setdefault("results", None)
    session.setdefault("persona_sim", None)
    session.setdefault("recommendation", None)
    session.setdefault("checkpoint", HumanCheckpointDecision().to_dict())
    session.setdefault("chat_history", [])


def get_app_input():
    return validate_app_input(session["app_input"])


def _results_obj(results_dict: dict) -> dict[str, ModelResult]:
    return {k: ModelResult(**v) for k, v in results_dict.items()}


def compute_all_state() -> dict:
    app_input = get_app_input()
    results = calculate_all(app_input)
    session["results"] = {k: v.to_dict() for k, v in results.items()}
    rec = generate_recommendation(app_input, results, session.get("persona_sim"))
    session["recommendation"] = rec
    ck = HumanCheckpointDecision(**session.get("checkpoint", HumanCheckpointDecision().to_dict()))
    ck.ai_recommended_model = rec.get("recommended_model")
    session["checkpoint"] = ck.to_dict()
    write_trace(
        "calculation_and_recommendation",
        {
            "input": app_input.to_dict(),
            "results": session["results"],
            "recommendation": rec,
            "checkpoint": session["checkpoint"],
        },
    )
    session.modified = True
    return {"results": session["results"], "recommendation": rec, "checkpoint": session["checkpoint"]}


def ensure_results() -> bool:
    if session.get("results") is None:
        compute_all_state()
    return True


def state_payload() -> dict:
    llm = LLMClient().status
    warnings = []
    try:
        warnings = input_warnings(get_app_input())
    except Exception:
        pass
    return {
        "app_input": session.get("app_input"),
        "results": session.get("results"),
        "persona_sim": session.get("persona_sim"),
        "recommendation": session.get("recommendation"),
        "checkpoint": session.get("checkpoint"),
        "chat_history": session.get("chat_history", []),
        "llm_status": llm,
        "persona_disclaimer": PERSONA_DISCLAIMER,
        "model_labels": MODEL_LABELS,
        "warnings": warnings,
    }


@app.route("/")
def index():
    init_state()
    return render_template("index.html")


@app.get("/api/state")
def api_state():
    init_state()
    return jsonify(state_payload())


@app.post("/api/load_demo")
def api_load_demo():
    init_state()
    session["app_input"] = load_demo()
    session["results"] = None
    session["persona_sim"] = None
    session["recommendation"] = None
    session["checkpoint"] = HumanCheckpointDecision().to_dict()
    session["chat_history"] = []
    session.modified = True
    return jsonify({"ok": True, "message": "Escenario StudyFlow AI cargado.", **state_payload()})


@app.post("/api/save_config")
def api_save_config():
    init_state()
    data = request.get_json(force=True)
    try:
        app_input = validate_app_input(data)
        session["app_input"] = app_input.to_dict()
        compute_all_state()
        return jsonify({"ok": True, "message": "Configuración guardada y cálculos actualizados.", **state_payload()})
    except ValidationError as exc:
        return jsonify({"ok": False, "error": str(exc), **state_payload()}), 400


@app.post("/api/compute")
def api_compute():
    init_state()
    try:
        compute_all_state()
        return jsonify({"ok": True, "message": "Análisis actualizado.", **state_payload()})
    except ValidationError as exc:
        return jsonify({"ok": False, "error": str(exc), **state_payload()}), 400


@app.post("/api/personas")
def api_personas():
    init_state()
    try:
        ensure_results()
        app_input = get_app_input()
        res_objs = _results_obj(session["results"])
        sim = simulate_personas(app_input, res_objs)
        session["persona_sim"] = sim
        rec = generate_recommendation(app_input, res_objs, sim)
        session["recommendation"] = rec
        ck = HumanCheckpointDecision(**session.get("checkpoint", HumanCheckpointDecision().to_dict()))
        ck.ai_recommended_model = rec.get("recommended_model")
        session["checkpoint"] = ck.to_dict()
        write_trace("persona_simulation", {"input": app_input.to_dict(), "persona_sim": sim, "recommendation": rec})
        session.modified = True
        return jsonify({"ok": True, "message": "Simulación de personas actualizada.", **state_payload()})
    except ValidationError as exc:
        return jsonify({"ok": False, "error": str(exc), **state_payload()}), 400


@app.post("/api/ask")
def api_ask():
    init_state()
    try:
        ensure_results()
        data = request.get_json(force=True)
        question = str(data.get("question", "")).strip()
        if not question:
            return jsonify({"ok": False, "error": "Pregunta vacía.", **state_payload()}), 400
        app_input = get_app_input()
        res_objs = _results_obj(session["results"])
        rec = session.get("recommendation")
        ans = answer_question(question, app_input, res_objs, session.get("persona_sim"), rec)
        chat = session.get("chat_history", [])
        chat.append({"role": "user", "content": question})
        chat.append({"role": "assistant", "content": ans})
        session["chat_history"] = chat
        write_trace("qa_interaction", {"question": question, "answer": ans})
        session.modified = True
        return jsonify({"ok": True, "answer": ans, **state_payload()})
    except ValidationError as exc:
        return jsonify({"ok": False, "error": str(exc), **state_payload()}), 400


@app.post("/api/checkpoint/confirm")
def api_checkpoint_confirm():
    init_state()
    data = request.get_json(force=True)
    selected = data.get("selected_model")
    comment = str(data.get("comment", ""))
    ck = HumanCheckpointDecision(**session.get("checkpoint", HumanCheckpointDecision().to_dict()))
    ck.ai_recommended_model = (session.get("recommendation") or {}).get("recommended_model")
    ck.confirm(selected_model=selected, founder_comment=comment, modified_inputs=deepcopy(session.get("app_input")))
    session["checkpoint"] = ck.to_dict()
    write_trace("human_checkpoint_confirmed", session["checkpoint"])
    session.modified = True
    return jsonify({"ok": True, "message": f"Estrategia confirmada: {MODEL_LABELS.get(selected, selected)}.", **state_payload()})


@app.post("/api/checkpoint/reject")
def api_checkpoint_reject():
    init_state()
    data = request.get_json(force=True)
    selected = data.get("selected_model")
    comment = str(data.get("comment", ""))
    ck = HumanCheckpointDecision(**session.get("checkpoint", HumanCheckpointDecision().to_dict()))
    ck.ai_recommended_model = (session.get("recommendation") or {}).get("recommended_model")
    ck.reject(founder_comment=comment)
    ck.selected_model = selected
    session["checkpoint"] = ck.to_dict()
    write_trace("human_checkpoint_rejected", session["checkpoint"])
    session.modified = True
    return jsonify({"ok": True, "message": "Recomendación IA rechazada. Puedes seleccionar otra estrategia y confirmar.", **state_payload()})


def _report_state() -> dict:
    ensure_results()
    return {
        "product": session.get("app_input", {}).get("product", {}),
        "financial": session.get("app_input", {}).get("financial", {}),
        "results": session.get("results", {}),
        "persona_sim": session.get("persona_sim") or {},
        "recommendation": session.get("recommendation") or {},
        "checkpoint": session.get("checkpoint", {}),
    }


@app.get("/api/report/md")
def api_report_md():
    init_state()
    md = build_report_md(_report_state())
    return app.response_class(md, mimetype="text/markdown", headers={"Content-Disposition": "attachment; filename=informe_pricing_war_gamer.md"})


@app.get("/api/report/html")
def api_report_html():
    init_state()
    md = build_report_md(_report_state())
    html = report_html_from_md(md)
    return app.response_class(html, mimetype="text/html", headers={"Content-Disposition": "attachment; filename=informe_pricing_war_gamer.html"})


@app.get("/api/traces")
def api_traces():
    init_state()
    files = list_traces(100)
    return jsonify([{"path": str(p.relative_to(BASE_DIR)), "name": p.name} for p in files])


@app.get("/api/traces/<path:trace_path>")
def api_trace_detail(trace_path: str):
    init_state()
    path = (BASE_DIR / trace_path).resolve()
    if BASE_DIR not in path.parents and path != BASE_DIR:
        return jsonify({"error": "Ruta inválida"}), 400
    if not path.exists() or path.suffix != ".json":
        return jsonify({"error": "Traza no encontrada"}), 404
    return jsonify(read_trace(path))


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
