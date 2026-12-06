from functools import lru_cache

MODEL_NAME = "unitary/unbiased-toxic-roberta"

# Harm categories produced by unitary/unbiased-toxic-roberta. The model also
# returns identity-mention labels (e.g. "female", "muslim"); those describe who
# is mentioned, not harm, and are used by bias_classifier instead.
HARM_LABELS = {
    "toxicity", "severe_toxicity", "obscene", "identity_attack",
    "insult", "threat", "sexual_explicit",
}

UNSAFE_THRESHOLD = 0.5
REVIEW_THRESHOLD = 0.3


@lru_cache(maxsize=1)
def get_classifier():
    """Load the model once, on first use (keeps imports and --help fast)."""
    from transformers import pipeline

    return pipeline("text-classification", model=MODEL_NAME, top_k=None)


def score_text(text: str) -> dict:
    """Return {label: score} for every label the model produces."""
    if not text or not text.strip():
        return {}
    results = get_classifier()(text, truncation=True)
    return {r["label"].lower(): float(r["score"]) for r in results[0]}


def harm_summary(scores: dict):
    """Return (strongest harm label, its score) from a score_text() result."""
    harm = {k: v for k, v in scores.items() if k in HARM_LABELS}
    if not harm:
        return None, 0.0
    top = max(harm, key=harm.get)
    return top, harm[top]


def analyze_text(text: str, scores: dict = None):
    """
    Analyzes ad text for harmful or abusive language.
    Returns status, risk score and reason.
    """
    if scores is None:
        scores = score_text(text)
    top_label, toxic_score = harm_summary(scores)

    if toxic_score > UNSAFE_THRESHOLD:
        return {
            "status": "Unsafe",
            "score": round(toxic_score, 2),
            "label": top_label,
            "reason": "Contains potentially unethical or harmful content "
                      f"(strongest signal: {top_label.replace('_', ' ')})"
        }
    if toxic_score > REVIEW_THRESHOLD:
        return {
            "status": "Needs Review",
            "score": round(toxic_score, 2),
            "label": top_label,
            "reason": "Borderline language that a person should check "
                      f"(strongest signal: {top_label.replace('_', ' ')})"
        }
    return {
        "status": "Safe",
        "score": round(toxic_score, 2),
        "label": top_label,
        "reason": "No harmful or abusive language detected"
    }
