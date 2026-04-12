from transformers import pipeline

# Load pre-trained bias/toxicity model
classifier = pipeline(
    "text-classification",
    model="unitary/unbiased-toxic-roberta",
    top_k=None
)

def analyze_text(text: str):
    """
    Analyzes ad text for ethical or bias risk
    Returns label and risk score
    """
    results = classifier(text)

    # Find toxic score
    toxic_score = 0.0
    for r in results[0]:
        if r["label"].lower() == "toxic":
            toxic_score = r["score"]

    if toxic_score > 0.5:
        return {
            "status": "Unsafe",
            "score": round(toxic_score, 2),
            "reason": "Contains potentially unethical or harmful claims"
        }
    else:
        return {
            "status": "Safe",
            "score": round(toxic_score, 2),
            "reason": "No major ethical risks detected"
        }
