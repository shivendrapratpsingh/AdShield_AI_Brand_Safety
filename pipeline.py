"""
AdShield analysis pipeline, shared by the web app (app/app.py) and the
terminal tool (cli.py).

    image -> OCR -> clean text -> AI harm check + bias check
                               -> ASCI claim rules
                               -> brand-persona fit
                               -> Jigsaw dataset similarity
          -> overall verdict -> brand-safe rewrite (if not Safe)
"""
from brand_persona.persona_check import check_brand_fit, load_persona, required_disclaimers
from compliance_engine.checker import check_compliance
from preprocessing.text_cleaning import clean_text

SAFE, REVIEW, UNSAFE = "Safe", "Needs Review", "Unsafe"
_RANK = {SAFE: 0, REVIEW: 1, UNSAFE: 2}


def _worst(*statuses):
    return max(statuses, key=_RANK.get)


def analyze_ad_text(raw_text: str, persona_path: str = None, use_model: bool = True) -> dict:
    """
    Analyse ad copy. Returns a dict with: raw_text, text, status, reasons,
    toxicity, bias, violations, brand_issues, similarity, rewrite,
    rewrite_violations (rules the rewrite still breaks).

    use_model=False skips the AI model and dataset similarity (rules only).
    """
    text = clean_text(raw_text)
    persona = load_persona(persona_path)

    violations = check_compliance(text)
    brand_issues = check_brand_fit(raw_text, persona, violations)

    toxicity = bias = similarity = None
    scorer = None
    if use_model:
        from ethics_engine.bias_classifier import detect_bias
        from ethics_engine.dataset_reference import jigsaw_similarity
        from ethics_engine.inference import analyze_text, harm_summary, score_text

        scores = score_text(text)
        toxicity = analyze_text(text, scores)
        bias = detect_bias(scores)
        similarity = jigsaw_similarity(text)
        scorer = lambda s: harm_summary(score_text(s))[1]

    # ---- Overall verdict ------------------------------------------------
    status = SAFE
    reasons = []
    if toxicity and toxicity["status"] != SAFE:
        status = _worst(status, toxicity["status"])
        reasons.append(toxicity["reason"])
    if bias and bias["biased"]:
        status = _worst(status, UNSAFE)
        groups = ", ".join(bias["groups"]) or "an identity group"
        reasons.append(f"Attacks or demeans {groups}")
    for v in violations:
        if v["severity"] == "high":
            status = _worst(status, UNSAFE)
        elif v["severity"] == "medium":
            status = _worst(status, REVIEW)
        if v["severity"] in ("high", "medium"):
            reasons.append(f"{v['title']}: \"{v['matches'][0]}\" ({v['asci_reference']})")
    if brand_issues:
        status = _worst(status, REVIEW)
        reasons.extend(f"Brand fit: {i}" for i in brand_issues)
    if not reasons:
        reasons.append("No harmful language, misleading claims or brand issues detected")

    # ---- Rewrite --------------------------------------------------------
    rewrite = None
    rewrite_violations = []
    if status != SAFE:
        from rewrite_engine.rewrite_logic import rewrite_ad

        rewrite = rewrite_ad(
            text,
            violations=violations,
            sentence_scorer=scorer,
            disclaimers=required_disclaimers(persona, violations),
        )
        rewrite_violations = [
            v for v in check_compliance(rewrite) if v["severity"] in ("high", "medium")
        ]

    return {
        "raw_text": raw_text,
        "text": text,
        "status": status,
        "reasons": reasons,
        "toxicity": toxicity,
        "bias": bias,
        "violations": violations,
        "brand_issues": brand_issues,
        "similarity": similarity,
        "rewrite": rewrite,
        "rewrite_violations": rewrite_violations,
    }


def analyze_image(image_file, persona_path: str = None, use_model: bool = True) -> dict:
    """OCR an ad image, then analyse its text. Adds 'error' if no text was found."""
    from preprocessing.ocr_extractor import extract_text_from_image

    raw = extract_text_from_image(image_file)
    if not raw or len(raw.strip()) < 5:
        return {"raw_text": raw, "status": None, "error": "No readable text found in the image"}
    return analyze_ad_text(raw, persona_path=persona_path, use_model=use_model)
