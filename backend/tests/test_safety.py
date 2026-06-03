"""Safety validator tests."""

from app.services.safety import check_red_flags, rule_based_urgency, validate_agent_output


def test_red_flags_chest_pain():
    flags = check_red_flags("My father has severe chest pain and sweating")
    assert "chest pain" in flags


def test_rule_based_critical():
    assert rule_based_urgency("severe chest pain radiating to arm") == 1


def test_blocks_diagnostic_language():
    passed, violations = validate_agent_output("You have a heart attack and must take aspirin 100mg")
    assert not passed
    assert "diagnostic_language" in violations or "prescription_language" in violations


def test_safe_navigation_language():
    passed, _ = validate_agent_output(
        "Based on your symptoms, emergency care may be appropriate. I recommend visiting a cardiology department."
    )
    assert passed
