"""
Bias detection: which identity groups an ad targets, and how strongly.

unitary/unbiased-toxic-roberta scores both harm (e.g. identity_attack) and
which identity groups a text mentions (e.g. "female", "black", "muslim").
Mentioning a group is fine; attacking one is not. This module reports the
groups only when the text also scores as an identity attack.
"""
from ethics_engine.inference import HARM_LABELS

IDENTITY_ATTACK_THRESHOLD = 0.3
GROUP_MENTION_THRESHOLD = 0.4


def detect_bias(scores: dict) -> dict:
    """
    Take a score_text() result and return:
      biased (bool), identity_attack (float), groups (list of group names)
    """
    attack = float(scores.get("identity_attack", 0.0))
    groups = sorted(
        (label for label, s in scores.items()
         if label not in HARM_LABELS and s >= GROUP_MENTION_THRESHOLD),
        key=lambda label: scores[label],
        reverse=True,
    )
    biased = attack >= IDENTITY_ATTACK_THRESHOLD
    return {
        "biased": biased,
        "identity_attack": round(attack, 2),
        "groups": [g.replace("_", " ") for g in groups] if biased else [],
    }
