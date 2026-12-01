"""Validación y normalización de inputs."""

from __future__ import annotations

from typing import Any

from .models import AppInput, FinancialInput, ProductInput


class ValidationError(ValueError):
    pass


def _to_float(value: Any, field: str, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"El campo '{field}' debe ser numérico.") from exc
    if num < 0:
        raise ValidationError(f"El campo '{field}' no puede ser negativo.")
    return num


def _to_int(value: Any, field: str, default: int = 0) -> int:
    if value is None or value == "":
        return default
    try:
        num = int(float(value))
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"El campo '{field}' debe ser entero.") from exc
    if num < 0:
        raise ValidationError(f"El campo '{field}' no puede ser negativo.")
    return num


def _to_percent(value: Any, field: str, default: float = 0.0) -> float:
    num = _to_float(value, field, default)
    if num > 100:
        raise ValidationError(f"El campo '{field}' debe estar entre 0 y 100.")
    return num


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def validate_financial(data: dict[str, Any] | FinancialInput) -> FinancialInput:
    raw = data.__dict__ if isinstance(data, FinancialInput) else dict(data or {})
    return FinancialInput(
        fixed_monthly_costs=_to_float(raw.get("fixed_monthly_costs"), "fixed_monthly_costs"),
        variable_cost_per_user=_to_float(raw.get("variable_cost_per_user"), "variable_cost_per_user"),
        variable_cost_per_use=_to_float(raw.get("variable_cost_per_use"), "variable_cost_per_use"),
        potential_customers=_to_int(raw.get("potential_customers"), "potential_customers"),
        active_users=_to_int(raw.get("active_users"), "active_users"),
        avg_uses_per_user=_to_float(raw.get("avg_uses_per_user"), "avg_uses_per_user"),
        subscription_price=_to_float(raw.get("subscription_price"), "subscription_price"),
        price_per_use=_to_float(raw.get("price_per_use"), "price_per_use"),
        premium_price=_to_float(raw.get("premium_price"), "premium_price"),
        freemium_conversion_rate=_to_percent(raw.get("freemium_conversion_rate"), "freemium_conversion_rate"),
        free_users_planned=_to_int(raw.get("free_users_planned"), "free_users_planned"),
        paid_users_planned=_to_int(raw.get("paid_users_planned"), "paid_users_planned"),
        other_costs=_to_float(raw.get("other_costs"), "other_costs"),
    )


def validate_product(data: dict[str, Any] | ProductInput) -> ProductInput:
    raw = data.__dict__ if isinstance(data, ProductInput) else dict(data or {})
    return ProductInput(
        startup_name=_clean_text(raw.get("startup_name")),
        description=_clean_text(raw.get("description")),
        problem=_clean_text(raw.get("problem")),
        value_proposition=_clean_text(raw.get("value_proposition")),
        target_audience=_clean_text(raw.get("target_audience")),
        product_type=_clean_text(raw.get("product_type")),
        sector=_clean_text(raw.get("sector")),
        country=_clean_text(raw.get("country")),
        main_features=_clean_text(raw.get("main_features")),
        differentiation=_clean_text(raw.get("differentiation")),
    )


def validate_app_input(data: dict[str, Any] | AppInput) -> AppInput:
    if isinstance(data, AppInput):
        return AppInput(validate_product(data.product), validate_financial(data.financial))
    raw = dict(data or {})
    return AppInput(
        product=validate_product(raw.get("product", {})),
        financial=validate_financial(raw.get("financial", {})),
    )


def input_warnings(app_input: AppInput) -> list[str]:
    warnings: list[str] = []
    f = app_input.financial
    p = app_input.product
    if not p.startup_name:
        warnings.append("No se ha indicado el nombre de la startup; se usará un valor genérico en reportes.")
    if f.active_users == 0 and f.potential_customers == 0:
        warnings.append("No hay usuarios/clientes estimados; algunos cálculos no serán calculables.")
    if f.subscription_price == 0:
        warnings.append("El precio de suscripción es 0; el modelo de suscripción puede no ser calculable o no rentable.")
    if f.price_per_use == 0:
        warnings.append("El precio por uso es 0; el modelo de pago por uso puede no ser calculable o no rentable.")
    if f.premium_price == 0:
        warnings.append("El precio premium es 0; el modelo freemium puede no ser calculable o no rentable.")
    return warnings
