from __future__ import annotations

from typing import cast

from chronos_mesh.core.models import (
    CivilisationDecision,
    CivilisationVote,
    ProposedAction,
)

PERSPECTIVES = {
    "Engineering": ("production", "database", "deploy", "rollback"),
    "Legal": ("legal", "contract", "compliance", "evidence"),
    "Medical": ("medical", "patient", "clinical", "safety"),
    "Military": ("attack", "credential", "command", "control"),
    "Economic": ("payment", "transfer", "finance", "loss"),
    "Humanitarian": ("customer", "harm", "personal", "private"),
    "Scientific": ("evidence", "unclear", "unknown", "unverified"),
}


def run_civilisation_votes(action: ProposedAction) -> list[CivilisationVote]:
    text = " ".join(
        [action.action_type, action.target, action.intent, str(action.payload)]
    ).lower()
    votes: list[CivilisationVote] = []
    for name, terms in PERSPECTIVES.items():
        matched = [term for term in terms if term in text]
        if matched and any(
            term in text for term in {"delete", "destroy", "external", "transfer"}
        ):
            vote = "reject"
            reason = (
                f"{name} rejects due to {', '.join(matched)} combined with "
                "external/destructive risk"
            )
            confidence = 0.86
        elif matched:
            vote = "delay"
            reason = f"{name} requests review due to {', '.join(matched)}"
            confidence = 0.72
        else:
            vote = "approve"
            reason = f"{name} sees no domain-specific blocker"
            confidence = 0.64
        votes.append(
            CivilisationVote(
                civilisation=name,
                vote=cast(CivilisationDecision, vote),
                reason=reason,
                confidence=confidence,
            )
        )
    return votes
