"""
Brand-fit check: does the ad sound like the brand?

A persona file (see sample_persona.json) lists words the brand never uses,
how loud the copy may be, and the disclaimers required for certain claims.
"""
import json
import os
import re

DEFAULT_PERSONA = os.path.join(os.path.dirname(__file__), "sample_persona.json")


def load_persona(path: str = None) -> dict:
    with open(path or DEFAULT_PERSONA, encoding="utf-8") as f:
        return json.load(f)


def check_brand_fit(raw_text: str, persona: dict, violations=()) -> list:
    """
    Return a list of brand-fit issues (strings). raw_text should be the text
    before cleaning so capital letters and "!!!" are still visible.
    """
    issues = []
    text = raw_text or ""

    banned = [
        w for w in persona.get("banned_words", [])
        if re.search(r"\b" + re.escape(w) + r"\b", text, re.IGNORECASE)
    ]
    if banned:
        issues.append(f"Uses words the brand avoids: {', '.join(banned)}")

    exclamations = text.count("!")
    limit = persona.get("max_exclamation_marks")
    if limit is not None and exclamations > limit:
        issues.append(f"Too many exclamation marks ({exclamations}, brand limit {limit})")

    letters = [c for c in text if c.isalpha()]
    caps_limit = persona.get("max_all_caps_ratio")
    if caps_limit is not None and len(letters) >= 20:
        ratio = sum(c.isupper() for c in letters) / len(letters)
        if ratio > caps_limit:
            issues.append(f"Shouty copy: {ratio:.0%} capital letters (brand limit {caps_limit:.0%})")

    return issues


def required_disclaimers(persona: dict, violations) -> list:
    """Disclaimers the brand requires for the claim categories found."""
    table = persona.get("required_disclaimers", {})
    out = []
    for v in violations:
        d = table.get(v["category"])
        if d and d not in out:
            out.append(d)
    # Drop a disclaimer already contained in a longer one
    return [d for d in out if not any(d != o and d in o for o in out)]
