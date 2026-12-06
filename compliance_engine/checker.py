"""
ASCI compliance checker.

Scans ad text against the rules in asci_rules.json and returns every rule that
matches, with the exact phrase that triggered it.
"""
import json
import os
import re
from functools import lru_cache

RULES_PATH = os.path.join(os.path.dirname(__file__), "asci_rules.json")

SEVERITY_ORDER = {"high": 3, "medium": 2, "low": 1}


@lru_cache(maxsize=None)
def load_rules(path: str = RULES_PATH):
    """Load and pre-compile the rule file (cached)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    rules = []
    for rule in data["rules"]:
        compiled = dict(rule)
        compiled["_patterns"] = [re.compile(p, re.IGNORECASE) for p in rule["patterns"]]
        compiled["_rewrites"] = [
            (re.compile(p, re.IGNORECASE), repl) for p, repl in rule.get("rewrites", [])
        ]
        rules.append(compiled)
    return tuple(rules)


def check_compliance(text: str, path: str = RULES_PATH):
    """
    Return a list of violations, most severe first. Each violation is a dict:
    id, title, category, severity, asci_reference, explanation, suggestion,
    matches (the phrases found in the text).
    """
    violations = []
    if not text or not text.strip():
        return violations

    for rule in load_rules(path):
        matches = []
        for pattern in rule["_patterns"]:
            for m in pattern.finditer(text):
                phrase = m.group(0).strip()
                if phrase and phrase.lower() not in (x.lower() for x in matches):
                    matches.append(phrase)
        if matches:
            violations.append({
                "id": rule["id"],
                "title": rule["title"],
                "category": rule["category"],
                "severity": rule["severity"],
                "asci_reference": rule["asci_reference"],
                "explanation": rule["explanation"],
                "suggestion": rule["suggestion"],
                "matches": matches,
            })

    violations.sort(key=lambda v: SEVERITY_ORDER[v["severity"]], reverse=True)
    return violations


def rule_rewrites(rule_ids, path: str = RULES_PATH):
    """Return the (compiled pattern, replacement) pairs for the given rule ids."""
    wanted = set(rule_ids)
    pairs = []
    for rule in load_rules(path):
        if rule["id"] in wanted:
            pairs.extend(rule["_rewrites"])
    return pairs
