"""Comparación y utilidades de escenarios."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .config import NOT_CALCULABLE
from .models import ModelResult


def results_to_dataframe(results: dict[str, ModelResult]) -> pd.DataFrame:
    rows = []
    for key, r in results.items():
        rows.append(
            {
                "modelo_key": key,
                "Modelo": r.label,
                "Ingresos": r.revenue,
                "Costes variables": r.variable_costs,
                "Costes fijos": r.fixed_costs,
                "Costes totales": r.total_costs,
                "Beneficio": r.profit,
                "Margen %": r.margin_pct,
                "Punto de equilibrio": r.break_even,
                "Unidad equilibrio": r.break_even_unit,
            }
        )
    return pd.DataFrame(rows)


def numeric_or_none(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


def best_by_profit(results: dict[str, ModelResult]) -> ModelResult | None:
    candidates = []
    for r in results.values():
        profit = numeric_or_none(r.profit)
        if profit is not None:
            candidates.append((profit, r))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def compare_models(results: dict[str, ModelResult]) -> dict[str, Any]:
    df = results_to_dataframe(results)
    best = best_by_profit(results)
    comparison = {
        "table": df,
        "best_profit_model": best.model_key if best else None,
        "notes": [],
    }
    for r in results.values():
        if r.profit == NOT_CALCULABLE:
            comparison["notes"].append(f"{r.label}: beneficio no calculable con los datos actuales.")
        elif isinstance(r.profit, (int, float)) and r.profit < 0:
            comparison["notes"].append(f"{r.label}: beneficio estimado negativo con el escenario actual.")
    return comparison
