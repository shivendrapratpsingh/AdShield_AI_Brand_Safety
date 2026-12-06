from brand_persona.persona_check import check_brand_fit, load_persona, required_disclaimers
from compliance_engine.checker import check_compliance
from pipeline import REVIEW, SAFE, UNSAFE, analyze_ad_text
from preprocessing.text_cleaning import clean_text
from rewrite_engine.rewrite_logic import rewrite_ad


def test_clean_text_fixes_ocr_artifacts():
    raw = "GUARAN-\nTEED  1OO%  results!!!\n“Wow”"
    assert clean_text(raw) == 'GUARANTEED 100% results! "Wow"'


def test_clean_text_keeps_wrapped_headline_together():
    assert clean_text("Lose 10 kg\nin 7 days") == "Lose 10 kg in 7 days"


def test_clean_text_leaves_words_with_o_alone():
    assert clean_text("ISO 9001 certified, 2O24") == "ISO 9001 certified, 2024"


def test_rewrite_whole_words_and_case():
    out = rewrite_ad("Breakfast shake: FAST results")
    assert "Breakfast" in out and "SUSTAINABLE" in out


def test_rewrite_fixes_rule_violations():
    text = "Assured returns of 20%. Double your money with zero risk!"
    out = rewrite_ad(text, check_compliance(text))
    assert check_compliance(out) == []


def test_rewrite_removes_dark_skin_sentence():
    text = "Get fairer skin with our cream. Dark skin is no longer a problem."
    out = rewrite_ad(text, check_compliance(text))
    assert "dark" not in out.lower()


def test_rewrite_drops_toxic_sentences_via_scorer():
    scorer = lambda s: 0.9 if "idiot" in s else 0.0
    assert rewrite_ad("Buy our soap. Only an idiot would not.", sentence_scorer=scorer) == "Buy our soap."
    assert rewrite_ad("You idiot.", sentence_scorer=scorer) == ""


def test_brand_fit_and_disclaimers():
    persona = load_persona()
    issues = check_brand_fit("CHEAP MIRACLE CREAM!!! BUY NOW!!!", persona)
    assert any("avoids" in i for i in issues)
    assert any("exclamation" in i for i in issues)
    assert any("capital" in i for i in issues)
    v = check_compliance("cures diabetes, guaranteed results")
    d = required_disclaimers(persona, v)
    assert len(d) == 1 and "Consult your doctor" in d[0]


def test_pipeline_rules_only_verdicts():
    assert analyze_ad_text("Fresh coffee every morning.", use_model=False)["status"] == SAFE
    assert analyze_ad_text("Clinically proven formula.", use_model=False)["status"] == REVIEW
    r = analyze_ad_text("Lose 10 kg in 7 days guaranteed!", use_model=False)
    assert r["status"] == UNSAFE
    assert r["rewrite"] and r["rewrite_violations"] == []


def test_rewrite_removes_repeated_sentences():
    text = "Lose 10 kg in 7 days! No diet. No exercise."
    out = rewrite_ad(text, check_compliance(text))
    assert out.lower().count("balanced diet") == 1


def test_gender_stereotype_is_unsafe_and_removed():
    r = analyze_ad_text("Real men drink PowerMax. Women belong in the kitchen, not the gym.", use_model=False)
    assert r["status"] == UNSAFE
    assert "kitchen" not in r["rewrite"] and r["rewrite_violations"] == []
