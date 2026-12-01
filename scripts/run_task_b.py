"""Tarea B - Simulación de Buyer Personas. Genera traza real."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calculations import calculate_all
from src.config import BASE_DIR
from src.personas import simulate_personas
from src.traces import write_trace
from src.validation import validate_app_input


def main() -> None:
    demo = json.loads((BASE_DIR / "data" / "demo_studyflow.json").read_text(encoding="utf-8"))
    app_input = validate_app_input(demo)
    results = calculate_all(app_input)
    sim = simulate_personas(app_input, results)
    payload = {
        "task": "B_buyer_personas",
        "input": app_input.to_dict(),
        "results": {k: v.to_dict() for k, v in results.items()},
        "persona_simulation": sim,
    }
    path = write_trace("task_b_personas", payload, subdir="demo")
    print(f"TRACE:{path}")
    for k, p in sim["personas"].items():
        print(f"{p.get('persona')}: preferred={p.get('preferred_model_label')} mode={p.get('mode')}")


if __name__ == "__main__":
    main()
