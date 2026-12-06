import re

from compliance_engine.checker import rule_rewrites
from preprocessing.text_cleaning import split_sentences

# General risky words -> compliant phrasing, applied after the rule-specific
# rewrites. Whole words only. Longer phrases first so they win.
REPLACEMENTS = {
    "lose weight": "support your fitness journey",
    "guaranteed": "designed to support",
    "instant": "gradual",
    "fast": "sustainable",
    "cure": "help manage",
    "perfect": "healthier-looking",
}

TOXIC_SENTENCE_THRESHOLD = 0.5


def _match_case(original: str, replacement: str) -> str:
    if not replacement:
        return replacement
    if original.isupper() and len(original) > 1:
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def _apply(pattern, replacement, text):
    return pattern.sub(lambda m: _match_case(m.group(0), replacement), text)


def _tidy(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([,.!?;:])", r"\1", text)
    text = re.sub(r"^[\s,.!?;:]+", "", text)
    text = re.sub(r"([.!?])[\s.!?]*(?=[.!?])", "", text)
    text = re.sub(r"\b(\w+) \1\b", r"\1", text, flags=re.IGNORECASE)  # "support support"
    text = text.strip()

    # Drop sentences repeated by the rewrites ("No diet. No exercise." both
    # become "Alongside a balanced diet and exercise.")
    seen, kept = set(), []
    for sentence in split_sentences(text):
        key = re.sub(r"\W+", " ", sentence).strip().lower()
        if key and key not in seen:
            seen.add(key)
            kept.append(sentence[:1].upper() + sentence[1:])
    return " ".join(kept)


def rewrite_ad(text: str, violations=(), sentence_scorer=None, disclaimers=()):
    """
    Rule-based rewrite for unsafe ad text.

    - violations: compliance violations; each rule's own rewrites are applied.
    - sentence_scorer: optional function(sentence) -> harm score 0..1. Sentences
      scoring above 0.5 (insults, threats, ...) are removed.
    - disclaimers: lines appended at the end (e.g. "Individual results may vary.").

    Replaces whole words only and keeps the original capitalisation.
    Returns the rewritten text, or "" if nothing usable remains.
    """
    rewritten = text or ""

    # 1. Remove abusive sentences
    if sentence_scorer is not None:
        kept = [s for s in split_sentences(rewritten)
                if sentence_scorer(s) <= TOXIC_SENTENCE_THRESHOLD]
        rewritten = " ".join(kept)

    # 2. Rule-specific fixes from asci_rules.json
    for pattern, replacement in rule_rewrites([v["id"] for v in violations]):
        rewritten = _apply(pattern, replacement, rewritten)

    # 3. General word swaps
    for word, safe_word in REPLACEMENTS.items():
        pattern = re.compile(r"\b" + re.escape(word) + r"\b", re.IGNORECASE)
        rewritten = _apply(pattern, safe_word, rewritten)

    rewritten = _tidy(rewritten)
    if not re.search(r"[A-Za-z]{3,}", rewritten):
        return ""

    if disclaimers:
        if rewritten[-1] not in ".!?":
            rewritten += "."
        rewritten += " *" + " ".join(disclaimers)

    return rewritten
