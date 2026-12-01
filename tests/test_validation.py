import pytest

from src.models import AppInput
from src.validation import ValidationError, validate_app_input, validate_financial


def test_validate_financial_valid():
    f = validate_financial({"fixed_monthly_costs": "100", "active_users": 10, "freemium_conversion_rate": 5})
    assert f.fixed_monthly_costs == 100.0
    assert f.active_users == 10
    assert f.freemium_conversion_rate == 5.0


def test_negative_rejected():
    with pytest.raises(ValidationError):
        validate_financial({"fixed_monthly_costs": -1})


def test_percent_over_100_rejected():
    with pytest.raises(ValidationError):
        validate_financial({"freemium_conversion_rate": 101})


def test_non_numeric_rejected():
    with pytest.raises(ValidationError):
        validate_financial({"subscription_price": "abc"})


def test_app_input_defaults():
    app = validate_app_input({"product": {"startup_name": "Test"}, "financial": {}})
    assert isinstance(app, AppInput)
    assert app.product.startup_name == "Test"
    assert app.financial.fixed_monthly_costs == 0.0
