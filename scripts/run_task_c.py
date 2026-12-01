"""Tarea C - Recomendación y decisión humana. Genera traza real."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent import generate_recommendation
from src.calculations import calculate_all
from src.checkpoint import HumanCheckpointDecision
from src.config import BASE_DIR
from src.personas import simulate_personas
from src.traces import write_trace
from src.validation import validate_app_input


def main() -> None:
    demo = json.loads((BASE_DIR / "data" / "demo_studyflow.json").read_text(encoding="utf-8"))
    app_input = validate_app_input(demo)
    results = calculate_all(app_input)
    sim = simulate_personas(app_input, results)
    rec = generate_recommendation(app_input, results, sim)
    ck = HumanCheckpointDecision(ai_recommended_model=rec.get("recommended_model"))
    # Simulated human decision for demo evidence: founder confirms selected strategy explicitly.
    ck.confirm(
        selected_model=rec.get("recommended_model"),
        founder_comment="Confirmo la estrategia recomendada tras revisar riesgos y validar supuestos con clientes piloto.",
        modified_inputs=app_input.to_dict(),
    )
    payload = {
        "task": "C_recomendacion_human_checkpoint",
        "input": app_input.to_dict(),
        "results": {k: v.to_dict() for k, v in results.items()},
        "persona_simulation": sim,
        "recommendation": rec,
        "human_checkpoint": ck.to_dict(),
    }
    path = write_trace("task_c_recomendacion_checkpoint", payload, subdir="demo")
    print(f"TRACE:{path}")
    print(f"RECOMMENDED:{rec.get('recommended_label')}")
    print(f"CONFIRMED:{ck.selected_model} STATUS:{ck.decision_status}")


if __name__ == "__main__":
    main()
