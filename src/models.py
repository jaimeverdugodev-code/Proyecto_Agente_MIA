"""Modelos de datos para inputs, resultados y trazas."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ProductInput:
    startup_name: str = ""
    description: str = ""
    problem: str = ""
    value_proposition: str = ""
    target_audience: str = ""
    product_type: str = ""
    sector: str = ""
    country: str = ""
    main_features: str = ""
    differentiation: str = ""


@dataclass
class FinancialInput:
    fixed_monthly_costs: float = 0.0
    variable_cost_per_user: float = 0.0
    variable_cost_per_use: float = 0.0
    potential_customers: int = 0
    active_users: int = 0
    avg_uses_per_user: float = 0.0
    subscription_price: float = 0.0
    price_per_use: float = 0.0
    premium_price: float = 0.0
    freemium_conversion_rate: float = 0.0  # porcentaje 0-100
    free_users_planned: int = 0
    paid_users_planned: int = 0
    other_costs: float = 0.0


@dataclass
class AppInput:
    product: ProductInput = field(default_factory=ProductInput)
    financial: FinancialInput = field(default_factory=FinancialInput)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ModelResult:
    model_key: str
    label: str
    revenue: Any
    variable_costs: Any
    fixed_costs: Any
    total_costs: Any
    profit: Any
    margin_pct: Any
    break_even: Any
    break_even_unit: str
    assumptions: list[str] = field(default_factory=list)
    advantages: list[str] = field(default_factory=list)
    disadvantages: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)
    sensitivity: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
