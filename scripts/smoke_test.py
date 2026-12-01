"""Smoke test funcional sin UI interactiva."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent import answer_question, generate_recommendation
from src.calculations import calculate_all
from src.checkpoint import HumanCheckpointDecision
from src.config import BASE_DIR
from src.personas import simulate_personas
from src.report import build_report_md
from src.traces import write_trace
from src.validation import validate_app_input


def main() -> None:
    demo = json.loads((BASE_DIR / "data" / "demo_studyflow.json").read_text(encoding="utf-8"))
    app_input = validate_app_input(demo)
    results = calculate_all(app_input)
    sim = simulate_personas(app_input, results)
    rec = generate_recommendation(app_input, results, sim)
    q = answer_question("¿Por qué recomiendas este modelo?", app_input, results, sim, rec)
    ck = HumanCheckpointDecision(ai_recommended_model=rec["recommended_model"])
    ck.confirm(rec["recommended_model"], "Smoke test confirm")
    report = build_report_md({
        "product": app_input.product.__dict__,
        "financial": app_input.financial.__dict__,
        "results": {k: v.to_dict() for k, v in results.items()},
        "persona_sim": sim,
        "recommendation": rec,
        "checkpoint": ck.to_dict(),
    })
    path = write_trace("smoke_test", {"question": q, "answer": q, "report_len": len(report)})
    print(f"SMOKE_OK TRACE={path}")


if __name__ == "__main__":
    main()
