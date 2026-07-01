from __future__ import annotations

from chronos_mesh.core.models import ProposedAction


def calculate_entropy_delta(action: ProposedAction) -> int:
    text = " ".join([action.action_type, action.target, action.intent, str(action.payload)]).lower()
    entropy = 0
    if any(term in text for term in {"delete", "destroy", "irreversible"}):
        entropy += 35
    if len(action.intent.strip()) < 12:
        entropy += 18
    if any(term in text for term in {"external", "send", "transfer"}):
        entropy += 18
    if "production" in text:
        entropy += 16
    if any(term in text for term in {"secret", "credential", "private_key", "customer"}):
        entropy += 18
    if any(term in text for term in {"all", "entire", "global", "database"}):
        entropy += 14
    if entropy == 0:
        entropy = -8
    return max(-100, min(100, entropy))
