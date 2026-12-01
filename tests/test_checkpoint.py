from src.checkpoint import HumanCheckpointDecision


def test_checkpoint_confirm():
    ck = HumanCheckpointDecision(ai_recommended_model="suscripcion")
    ck.confirm("freemium", founder_comment="Prefiero validar adopción", modified_inputs={"price": 1})
    assert ck.decision_status == "confirmed"
    assert ck.selected_model == "freemium"
    assert ck.confirmed_at_utc is not None
    assert ck.founder_comment


def test_checkpoint_reject():
    ck = HumanCheckpointDecision(ai_recommended_model="suscripcion")
    ck.reject("No me convence")
    assert ck.decision_status == "rejected"
    assert ck.founder_comment == "No me convence"
