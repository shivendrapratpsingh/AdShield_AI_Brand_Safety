def rewrite_ad(text: str):
    """
    Simple rule-based rewrite for unsafe ad text
    """
    replacements = {
        "guaranteed": "designed to support",
        "instant": "gradual",
        "fast": "sustainable",
        "lose weight": "support your fitness journey",
        "cure": "help manage",
        "perfect": "healthier-looking"
    }

    rewritten = text.lower()
    for word, safe_word in replacements.items():
        rewritten = rewritten.replace(word, safe_word)

    return rewritten.capitalize()
