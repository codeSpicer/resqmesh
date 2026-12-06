"""Classifier tests, including the known false-positive regressions."""
from app.classifier import classify


def test_critical():
    assert classify("Two people are trapped in a building")["priority"] == "CRITICAL"


def test_urgent():
    assert classify("There is flooding in the street")["priority"] == "URGENT"


def test_routine():
    assert classify("Please check the area when possible")["priority"] == "ROUTINE"


def test_sunburn_is_not_bleeding():
    # "sunburn" must not match the "burn" keyword (word-boundary match).
    assert classify("my sunburn is peeling")["priority"] == "ROUTINE"


def test_flooding_of_emails_is_not_urgent():
    assert classify("flooding of emails in my inbox")["priority"] == "ROUTINE"


def test_negation_no_fire():
    result = classify("there is no fire spreading, we are safe")
    assert result["priority"] == "ROUTINE"


def test_negation_not_injured():
    assert classify("I am not injured, just checking in")["priority"] == "ROUTINE"


def test_keywords_are_returned():
    result = classify("two people are trapped, severe bleeding")
    assert result["priority"] == "CRITICAL"
    assert "trapped" in result["keywords"]


def test_empty_text_is_routine():
    assert classify("")["priority"] == "ROUTINE"
