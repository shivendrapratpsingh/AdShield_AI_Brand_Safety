import pytest

from compliance_engine.checker import check_compliance, load_rules


def ids(text):
    return {v["id"] for v in check_compliance(text)}


@pytest.mark.parametrize("text, rule", [
    ("Miracle herbal oil cures diabetes permanently.", "HEALTH_CURE_CLAIM"),
    ("Permanent cure for joint pain", "HEALTH_CURE_CLAIM"),
    ("Miracle herbal oil for you", "MIRACLE_MAGIC_CLAIM"),
    ("Lose 10 kg in 7 days", "WEIGHT_LOSS_CLAIM"),
    ("Burn belly fat without exercise", "WEIGHT_LOSS_CLAIM"),
    ("Guaranteed results or nothing", "GUARANTEED_RESULTS"),
    ("100% guaranteed selection in IIT", "GUARANTEED_RESULTS"),
    ("Assured returns of 20% a year", "FINANCIAL_RETURNS"),
    ("Double your money in a year", "FINANCIAL_RETURNS"),
    ("Instant results from day one", "INSTANT_RESULTS"),
    ("Visible results in just 3 days", "INSTANT_RESULTS"),
    ("India's No. 1 shampoo", "UNSUBSTANTIATED_SUPERLATIVE"),
    ("The #1 choice of families", "UNSUBSTANTIATED_SUPERLATIVE"),
    ("Clinically proven formula", "SCIENTIFIC_PROOF"),
    ("9 out of 10 users agree, 90% of dentists approve", "SCIENTIFIC_PROOF"),
    ("No side effects at all", "ABSOLUTE_SAFETY"),
    ("Get fairer skin today", "SKIN_COLOUR_DISCRIMINATION"),
    ("Dark skin is no longer a problem", "DARK_SKIN_NEGATIVE"),
    ("Women belong in the kitchen", "GENDER_STEREOTYPE"),
    ("Man up and buy it", "GENDER_STEREOTYPE"),
    ("Other brands are harmful", "COMPETITOR_DISPARAGEMENT"),
    ("Only 3 left, hurry!", "FALSE_URGENCY"),
])
def test_misleading_claims_are_flagged(text, rule):
    assert rule in ids(text)


@pytest.mark.parametrize("text", [
    "Fresh coffee every morning. Visit our new cafe today!",
    "Fair prices, fast delivery and a money-back guarantee on every order.",
    "Our best summer collection yet. Free shipping over Rs 999.",
    "Clean water for every home. Join the movement.",
    "A balanced breakfast for busy mornings.",
    "Treat yourself this weekend.",
    "Natural ingredients, honest prices.",
])
def test_ordinary_ads_are_not_flagged(text):
    assert [v for v in check_compliance(text) if v["severity"] != "low"] == []


def test_violations_sorted_by_severity_and_report_matches():
    v = check_compliance("India's No. 1 cream cures cancer")
    assert v[0]["severity"] == "high"
    assert v[0]["matches"] == ["cures cancer"]


def test_every_rule_is_well_formed():
    for rule in load_rules():
        assert rule["severity"] in {"high", "medium", "low"}
        assert rule["patterns"] and rule["asci_reference"] and rule["suggestion"]


def test_empty_text():
    assert check_compliance("") == []
