"""Tarea A - Comparador de modelos de pricing. Genera traza real."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calculations import calculate_all
from src.config import BASE_DIR
from src.traces import write_trace
from src.validation import validate_app_input


def main() -> None:
    demo = json.loads((BASE_DIR / "data" / "demo_studyflow.json").read_text(encoding="utf-8"))
    app_input = validate_app_input(demo)
    results = calculate_all(app_input)
    payload = {
        "task": "A_comparador_pricing",
        "input": app_input.to_dict(),
        "results": {k: v.to_dict() for k, v in results.items()},
        "summary": {
            k: {"beneficio": v.profit, "margen_pct": v.margin_pct, "break_even": v.break_even}
            for k, v in results.items()
        },
    }
    path = write_trace("task_a_comparador", payload, subdir="demo")
    print(f"TRACE:{path}")
    for k, v in results.items():
        print(f"{v.label}: beneficio={v.profit}, margen={v.margin_pct}, break_even={v.break_even}")


if __name__ == "__main__":
    main()
