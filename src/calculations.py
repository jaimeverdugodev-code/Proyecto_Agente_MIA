"""Cálculos deterministas de pricing.

IMPORTANTE: la IA no debe inventar estos resultados. Todas las métricas
financieras se calculan aquí con reglas explícitas y comprobables.
"""

from __future__ import annotations

import math
from typing import Any

from .config import MODEL_LABELS, NOT_CALCULABLE
from .models import AppInput, FinancialInput, ModelResult


def _round(value: float, digits: int = 2) -> float:
    return round(float(value) + 1e-12, digits)


def _margin_pct(profit: float, revenue: float) -> Any:
    if revenue <= 0:
        return NOT_CALCULABLE
    return _round((profit / revenue) * 100)


def _break_even_units(fixed_costs: float, unit_contribution: float) -> Any:
    if unit_contribution <= 0:
        return NOT_CALCULABLE
    return int(math.ceil(fixed_costs / unit_contribution - 1e-12))


def _result_base(model_key: str, **kwargs: Any) -> ModelResult:
    return ModelResult(model_key=model_key, label=MODEL_LABELS[model_key], **kwargs)


def calculate_subscription(fin: FinancialInput) -> ModelResult:
    assumptions: list[str] = []
    warnings: list[str] = []
    subscribers = fin.active_users or fin.potential_customers
    if fin.active_users:
        assumptions.append("Se usan usuarios activos estimados como suscriptores base.")
    elif fin.potential_customers:
        assumptions.append("No hay usuarios activos; se usan clientes potenciales como aproximación.")
    else:
        warnings.append("Faltan usuarios activos/clientes potenciales para estimar suscriptores.")
        return _result_base(
            "suscripcion",
            revenue=NOT_CALCULABLE,
            variable_costs=NOT_CALCULABLE,
            fixed_costs=_round(fin.fixed_monthly_costs + fin.other_costs),
            total_costs=NOT_CALCULABLE,
            profit=NOT_CALCULABLE,
            margin_pct=NOT_CALCULABLE,
            break_even=NOT_CALCULABLE,
            break_even_unit="clientes/mes",
            assumptions=assumptions,
            advantages=[
                "Ingresos predecibles y recurrentes.",
                "Facilita planificación financiera.",
                "Sencillo de comunicar al cliente.",
            ],
            disadvantages=[
                "Puede generar barrera de entrada inicial.",
                "Riesgo de cancelación si no se percibe valor continuo.",
                "Puede ser caro para usuarios sensibles al precio.",
            ],
            risks=[
                "Alta tasa de cancelación (churn).",
                "Precio mal calibrado reduce adopción o margen.",
            ],
            details={"subscribers": subscribers},
            warnings=warnings,
        )

    revenue = subscribers * fin.subscription_price
    variable_costs = subscribers * fin.variable_cost_per_user
    fixed_costs = fin.fixed_monthly_costs + fin.other_costs
    total_costs = fixed_costs + variable_costs
    profit = revenue - total_costs
    margin = _margin_pct(profit, revenue)
    contribution = fin.subscription_price - fin.variable_cost_per_user
    break_even = _break_even_units(fixed_costs, contribution)

    sensitivity = []
    for delta in [-0.2, -0.1, 0.0, 0.1, 0.2]:
        price = _round(fin.subscription_price * (1 + delta))
        rev = subscribers * price
        contr = price - fin.variable_cost_per_user
        prof = rev - (fixed_costs + variable_costs)
        sensitivity.append(
            {
                "escenario": f"Precio {int(delta*100):+d}%",
                "precio": price,
                "ingresos": _round(rev),
                "beneficio": _round(prof),
                "margen_pct": _margin_pct(prof, rev),
                "punto_equilibrio": _break_even_units(fixed_costs, contr),
            }
        )

    if contribution <= 0:
        warnings.append("El margen de contribución por suscriptor es <= 0; no hay punto de equilibrio viable.")

    return _result_base(
        "suscripcion",
        revenue=_round(revenue),
        variable_costs=_round(variable_costs),
        fixed_costs=_round(fixed_costs),
        total_costs=_round(total_costs),
        profit=_round(profit),
        margin_pct=margin,
        break_even=break_even,
        break_even_unit="clientes/mes",
        assumptions=assumptions,
        advantages=[
            "Ingresos predecibles y recurrentes.",
            "Favorece retención y relación a largo plazo.",
            "Simplifica la previsión financiera.",
        ],
        disadvantages=[
            "Puede ser una barrera para usuarios sensibles al precio.",
            "Exige entrega de valor constante para evitar cancelaciones.",
            "Difícil captar usuarios que solo necesitan uso ocasional.",
        ],
        risks=[
            "Churn elevado si el valor percibido baja.",
            "Precio alto reduce adopción; precio bajo compromete margen.",
        ],
        details={
            "subscribers": subscribers,
            "price": fin.subscription_price,
            "contribution_per_user": _round(contribution),
        },
        sensitivity=sensitivity,
        warnings=warnings,
    )


def calculate_pay_per_use(fin: FinancialInput) -> ModelResult:
    assumptions: list[str] = []
    warnings: list[str] = []
    active_users = fin.active_users or fin.potential_customers
    if not active_users:
        warnings.append("Faltan usuarios activos/clientes potenciales para estimar usos.")
    if fin.avg_uses_per_user <= 0:
        warnings.append("Faltan usos medios por usuario; el cálculo de pago por uso es incompleto.")

    if not active_users or fin.avg_uses_per_user <= 0:
        fixed_costs = fin.fixed_monthly_costs + fin.other_costs
        return _result_base(
            "pago_por_uso",
            revenue=NOT_CALCULABLE,
            variable_costs=NOT_CALCULABLE,
            fixed_costs=_round(fixed_costs),
            total_costs=NOT_CALCULABLE,
            profit=NOT_CALCULABLE,
            margin_pct=NOT_CALCULABLE,
            break_even=NOT_CALCULABLE,
            break_even_unit="usos/mes",
            assumptions=assumptions,
            advantages=[
                "Barrera de entrada baja: se paga solo por uso.",
                "Alinea precio con valor percibido por uso.",
            ],
            disadvantages=[
                "Ingresos menos predecibles.",
                "Puede penalizar usuarios intensivos.",
            ],
            risks=["Variabilidad de demanda.", "Subestimación de costes por uso."],
            details={"active_users": active_users, "avg_uses_per_user": fin.avg_uses_per_user},
            warnings=warnings,
        )

    uses = active_users * fin.avg_uses_per_user
    revenue = uses * fin.price_per_use
    variable_costs = uses * fin.variable_cost_per_use
    # opcionalmente coste por usuario activo (infraestructura base por usuario)
    user_variable_costs = active_users * fin.variable_cost_per_user
    fixed_costs = fin.fixed_monthly_costs + fin.other_costs
    total_costs = fixed_costs + variable_costs + user_variable_costs
    profit = revenue - total_costs
    margin = _margin_pct(profit, revenue)
    contribution_per_use = fin.price_per_use - fin.variable_cost_per_use
    # Break-even uses considerando costes fijos + costes variables por usuario activo
    break_even = _break_even_units(fixed_costs + user_variable_costs, contribution_per_use)
    assumptions.append("Usos estimados = usuarios activos × usos medios por usuario.")
    if fin.variable_cost_per_user > 0:
        assumptions.append("Se incluye coste variable por usuario activo además del coste por uso.")

    sensitivity = []
    for factor in [0.5, 0.75, 1.0, 1.25, 1.5]:
        scenario_uses = uses * factor
        rev = scenario_uses * fin.price_per_use
        vc = scenario_uses * fin.variable_cost_per_use
        tc = fixed_costs + vc + user_variable_costs
        prof = rev - tc
        sensitivity.append(
            {
                "escenario": f"Uso {int(factor*100)}%",
                "usos": _round(scenario_uses),
                "ingresos": _round(rev),
                "beneficio": _round(prof),
                "margen_pct": _margin_pct(prof, rev),
            }
        )

    if contribution_per_use <= 0:
        warnings.append("El margen de contribución por uso es <= 0; no hay punto de equilibrio viable.")

    return _result_base(
        "pago_por_uso",
        revenue=_round(revenue),
        variable_costs=_round(variable_costs + user_variable_costs),
        fixed_costs=_round(fixed_costs),
        total_costs=_round(total_costs),
        profit=_round(profit),
        margin_pct=margin,
        break_even=break_even,
        break_even_unit="usos/mes",
        assumptions=assumptions,
        advantages=[
            "Baja barrera de entrada para nuevos usuarios.",
            "El precio se alinea con el uso real.",
            "Puede atraer clientes ocasionales.",
        ],
        disadvantages=[
            "Ingresos difíciles de predecir.",
            "Usuarios intensivos pueden percibir coste elevado.",
            "Requiere medir el uso con precisión.",
        ],
        risks=[
            "Caídas de uso afectan ingresos rápidamente.",
            "Costes por uso mal estimados erosionan margen.",
        ],
        details={
            "active_users": active_users,
            "avg_uses_per_user": fin.avg_uses_per_user,
            "estimated_uses": _round(uses),
            "contribution_per_use": _round(contribution_per_use),
            "user_variable_costs": _round(user_variable_costs),
        },
        sensitivity=sensitivity,
        warnings=warnings,
    )


def calculate_freemium(fin: FinancialInput) -> ModelResult:
    assumptions: list[str] = []
    warnings: list[str] = []
    total_users = fin.free_users_planned + fin.paid_users_planned
    if total_users <= 0:
        base_users = fin.active_users or fin.potential_customers
        if base_users > 0:
            paid = int(round(base_users * (fin.freemium_conversion_rate / 100.0)))
            free = max(base_users - paid, 0)
            assumptions.append("Usuarios gratuitos/pago estimados desde base de usuarios y tasa de conversión.")
        else:
            paid, free = 0, 0
            warnings.append("Faltan usuarios para estimar el modelo freemium.")
    else:
        free = fin.free_users_planned
        paid = fin.paid_users_planned
        if fin.freemium_conversion_rate > 0:
            assumptions.append("Se usan usuarios gratuitos/pago planificados; la tasa de conversión se usa en sensibilidad.")
        else:
            assumptions.append("Se usan usuarios gratuitos/pago planificados.")

    if (free + paid) <= 0:
        fixed_costs = fin.fixed_monthly_costs + fin.other_costs
        return _result_base(
            "freemium",
            revenue=NOT_CALCULABLE,
            variable_costs=NOT_CALCULABLE,
            fixed_costs=_round(fixed_costs),
            total_costs=NOT_CALCULABLE,
            profit=NOT_CALCULABLE,
            margin_pct=NOT_CALCULABLE,
            break_even=NOT_CALCULABLE,
            break_even_unit="usuarios de pago/mes",
            assumptions=assumptions,
            advantages=["Reduce fricción de adopción.", "Permite captar base amplia."],
            disadvantages=["Coste de soportar usuarios gratuitos.", "Conversión incierta."],
            risks=["Baja conversión.", "Costes de usuarios gratis insostenibles."],
            details={"free_users": free, "paid_users": paid},
            warnings=warnings,
        )

    revenue = paid * fin.premium_price
    variable_costs = (free + paid) * fin.variable_cost_per_user
    fixed_costs = fin.fixed_monthly_costs + fin.other_costs
    total_costs = fixed_costs + variable_costs
    profit = revenue - total_costs
    margin = _margin_pct(profit, revenue)
    contribution_paid = fin.premium_price - fin.variable_cost_per_user
    break_even = _break_even_units(fixed_costs + (free * fin.variable_cost_per_user), contribution_paid)
    assumptions.append("Los usuarios gratuitos generan coste variable pero no ingresos directos.")

    sensitivity = []
    base_total = free + paid
    for conv in [0, 2, 5, 10, 15, 25]:
        paid_s = int(round(base_total * (conv / 100.0)))
        free_s = max(base_total - paid_s, 0)
        rev = paid_s * fin.premium_price
        vc = (paid_s + free_s) * fin.variable_cost_per_user
        tc = fixed_costs + vc
        prof = rev - tc
        sensitivity.append(
            {
                "escenario": f"Conversión {conv}%",
                "usuarios_pago": paid_s,
                "usuarios_gratis": free_s,
                "ingresos": _round(rev),
                "beneficio": _round(prof),
                "margen_pct": _margin_pct(prof, rev),
            }
        )

    if contribution_paid <= 0:
        warnings.append("La contribución por usuario premium es <= 0; freemium no alcanza equilibrio con estos datos.")
    if paid == 0:
        warnings.append("No hay usuarios de pago estimados; el beneficio será negativo si existen costes.")

    return _result_base(
        "freemium",
        revenue=_round(revenue),
        variable_costs=_round(variable_costs),
        fixed_costs=_round(fixed_costs),
        total_costs=_round(total_costs),
        profit=_round(profit),
        margin_pct=margin,
        break_even=break_even,
        break_even_unit="usuarios de pago/mes",
        assumptions=assumptions,
        advantages=[
            "Facilita adquisición y prueba del producto.",
            "Permite crear base de usuarios y boca a boca.",
            "Segmenta valor entre gratis y premium.",
        ],
        disadvantages=[
            "Los usuarios gratuitos generan coste.",
            "La conversión a pago puede ser baja.",
            "Requiere diseñar bien el límite gratis/premium.",
        ],
        risks=[
            "Conversión insuficiente para cubrir costes.",
            "Demasiado valor gratis reduce incentivo a pagar.",
        ],
        details={
            "free_users": free,
            "paid_users": paid,
            "conversion_rate_pct": fin.freemium_conversion_rate,
            "contribution_per_paid_user": _round(contribution_paid),
            "total_users": free + paid,
        },
        sensitivity=sensitivity,
        warnings=warnings,
    )


def calculate_all(app_input: AppInput) -> dict[str, ModelResult]:
    fin = app_input.financial
    return {
        "suscripcion": calculate_subscription(fin),
        "pago_por_uso": calculate_pay_per_use(fin),
        "freemium": calculate_freemium(fin),
    }
