from transformers import pipeline

# Load pre-trained bias/toxicity model
classifier = pipeline(
    "text-classification",
    model="unitary/unbiased-toxic-roberta",
    top_k=None
)

# Harm categories produced by unitary/unbiased-toxic-roberta
HARM_LABELS = {
    "toxicity", "severe_toxicity", "obscene", "identity_attack",
    "insult", "threat", "sexual_explicit",
}

def analyze_text(text: str):
    """
    Analyzes ad text for ethical or bias risk
    Returns label and risk score
    """
    results = classifier(text)

    # The model also returns identity-mention labels (e.g. "female",
    # "muslim"); those are not harms, so only the harm labels count.
    harm_scores = {
        r["label"]: r["score"]
        for r in results[0]
        if r["label"].lower() in HARM_LABELS
    }
    top_label = max(harm_scores, key=harm_scores.get) if harm_scores else None
    toxic_score = harm_scores.get(top_label, 0.0)

    if toxic_score > 0.5:
        return {
            "status": "Unsafe",
            "score": round(toxic_score, 2),
            "reason": "Contains potentially unethical or harmful content "
                      f"(strongest signal: {top_label.replace('_', ' ')})"
        }
    else:
        return {
            "status": "Safe",
            "score": round(toxic_score, 2),
            "reason": "No major ethical risks detected"
        }
