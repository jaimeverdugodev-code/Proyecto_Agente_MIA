import math

from src.calculations import calculate_all, calculate_freemium, calculate_pay_per_use, calculate_subscription
from src.config import NOT_CALCULABLE
from src.models import AppInput, FinancialInput, ProductInput


def base_financial(**kwargs):
    data = dict(
        fixed_monthly_costs=2000,
        variable_cost_per_user=1,
        variable_cost_per_use=0.1,
        potential_customers=1000,
        active_users=500,
        avg_uses_per_user=20,
        subscription_price=10,
        price_per_use=0.5,
        premium_price=8,
        freemium_conversion_rate=5,
        free_users_planned=900,
        paid_users_planned=100,
        other_costs=200,
    )
    data.update(kwargs)
    return FinancialInput(**data)


def test_subscription_basic():
    r = calculate_subscription(base_financial())
    assert r.revenue == 5000
    assert r.variable_costs == 500
    assert r.fixed_costs == 2200
    assert r.total_costs == 2700
    assert r.profit == 2300
    assert isinstance(r.margin_pct, float)
    assert r.break_even == math.ceil(2200 / (10 - 1))


def test_pay_per_use_basic():
    r = calculate_pay_per_use(base_financial())
    assert r.details["estimated_uses"] == 10000
    assert r.revenue == 5000
    assert r.profit == 1300
    assert r.break_even is not None


def test_freemium_basic():
    r = calculate_freemium(base_financial())
    assert r.revenue == 800
    assert r.total_costs == 3200
    assert r.profit == -2400
    assert r.details["free_users"] == 900
    assert r.details["paid_users"] == 100


def test_zero_users_not_calculable():
    fin = base_financial(active_users=0, potential_customers=0)
    r = calculate_subscription(fin)
    assert r.revenue == NOT_CALCULABLE
    assert r.profit == NOT_CALCULABLE


def test_negative_prevented_by_validation_not_here():
    # calculation should still handle zero contribution safely
    fin = base_financial(subscription_price=1, variable_cost_per_user=2)
    r = calculate_subscription(fin)
    assert r.break_even == NOT_CALCULABLE


def test_freemium_conversion_bounds():
    fin = base_financial(freemium_conversion_rate=0, free_users_planned=0, paid_users_planned=0, active_users=100)
    r = calculate_freemium(fin)
    assert r.details["paid_users"] == 0


def test_freemium_100_conversion():
    fin = base_financial(freemium_conversion_rate=100, free_users_planned=0, paid_users_planned=0, active_users=100)
    r = calculate_freemium(fin)
    assert r.details["paid_users"] == 100
    assert r.details["free_users"] == 0


def test_calculate_all():
    app = AppInput(product=ProductInput(startup_name="X"), financial=base_financial())
    res = calculate_all(app)
    assert set(res.keys()) == {"suscripcion", "pago_por_uso", "freemium"}


def test_pay_per_use_missing_uses():
    fin = base_financial(avg_uses_per_user=0)
    r = calculate_pay_per_use(fin)
    assert r.revenue == NOT_CALCULABLE
