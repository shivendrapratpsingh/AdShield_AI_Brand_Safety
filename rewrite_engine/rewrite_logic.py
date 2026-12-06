import re

# Risky claim -> compliant phrasing. Longer phrases first so they win.
REPLACEMENTS = {
    "lose weight": "support your fitness journey",
    "guaranteed": "designed to support",
    "instant": "gradual",
    "fast": "sustainable",
    "cure": "help manage",
    "perfect": "healthier-looking",
}


def _match_case(original: str, replacement: str) -> str:
    if original.isupper():
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def rewrite_ad(text: str):
    """
    Simple rule-based rewrite for unsafe ad text.
    Replaces whole words only (so "breakfast" is untouched) and keeps the
    original capitalisation of the rest of the text.
    """
    rewritten = text
    for word, safe_word in REPLACEMENTS.items():
        pattern = re.compile(r"\b" + re.escape(word) + r"\b", re.IGNORECASE)
        rewritten = pattern.sub(lambda m: _match_case(m.group(0), safe_word), rewritten)

    return rewritten
