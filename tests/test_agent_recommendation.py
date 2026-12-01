from src.agent import generate_recommendation
from src.calculations import calculate_all
from src.models import AppInput, FinancialInput, ProductInput


def test_recommendation_structure(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    app = AppInput(
        product=ProductInput(startup_name="StudyFlow", description="App IA", problem="organización", value_proposition="ahorra tiempo"),
        financial=FinancialInput(
            fixed_monthly_costs=1000, variable_cost_per_user=1, variable_cost_per_use=0.05,
            active_users=200, avg_uses_per_user=20, subscription_price=10, price_per_use=0.3,
            premium_price=8, freemium_conversion_rate=5, free_users_planned=200, paid_users_planned=20,
        ),
    )
    results = calculate_all(app)
    rec = generate_recommendation(app, results, None)
    assert "recommended_model" in rec
    assert "why" in rec
    assert "risks" in rec
    assert "what_to_validate" in rec
    assert rec["disclaimer"]
