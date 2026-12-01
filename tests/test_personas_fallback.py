from src.calculations import calculate_all
from src.config import PERSONA_DISCLAIMER
from src.models import AppInput, FinancialInput, ProductInput
from src.personas import simulate_personas


def test_personas_fallback_structure(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    app = AppInput(
        product=ProductInput(
            startup_name="StudyFlow AI",
            description="App para estudiantes con IA",
            target_audience="Estudiantes",
            main_features="resumen IA, planificación",
        ),
        financial=FinancialInput(
            fixed_monthly_costs=1000,
            variable_cost_per_user=1,
            variable_cost_per_use=0.1,
            active_users=100,
            avg_uses_per_user=10,
            subscription_price=9,
            price_per_use=0.5,
            premium_price=7,
            freemium_conversion_rate=5,
            free_users_planned=100,
            paid_users_planned=10,
        ),
    )
    results = calculate_all(app)
    sim = simulate_personas(app, results)
    assert sim["disclaimer"] == PERSONA_DISCLAIMER
    assert len(sim["personas"]) == 3
    for p in sim["personas"].values():
        assert p["disclaimer"] == PERSONA_DISCLAIMER
        assert "preferred_model" in p
        assert "objections" in p
        assert "pay_features" in p
