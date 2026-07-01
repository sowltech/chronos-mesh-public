from __future__ import annotations

from chronos_mesh.core.genome import GenomeViolation
from chronos_mesh.core.models import (
    AgentIdentity,
    CivilisationVote,
    FinalDecision,
    FutureProjection,
    ImmuneCellVote,
)
from chronos_mesh.core.trust_gravity import low_trust_penalty


def calculate_reality_score(
    agent: AgentIdentity,
    projections: list[FutureProjection],
    entropy_delta: int,
    immune_votes: list[ImmuneCellVote],
    civilisation_votes: list[CivilisationVote],
    violations: list[GenomeViolation],
) -> int:
    score = 100
    score -= max(projection.risk_score for projection in projections) // 2
    score -= max(entropy_delta, 0) // 2
    score -= 12 * len([vote for vote in immune_votes if vote.vote == "reject"])
    score -= 6 * len([vote for vote in immune_votes if vote.vote == "escalate"])
    score -= 8 * len([vote for vote in civilisation_votes if vote.vote == "reject"])
    score -= 4 * len([vote for vote in civilisation_votes if vote.vote == "delay"])
    score -= 20 * len([violation for violation in violations if violation.severity == "critical"])
    score -= 10 * len([violation for violation in violations if violation.severity == "high"])
    score -= low_trust_penalty(agent)
    return max(0, min(100, score))


def decide(
    reality_score: int,
    approval_trigger: bool,
    critical_secret_exposure: bool,
    irreversible_destructive: bool,
) -> FinalDecision:
    if critical_secret_exposure:
        return "deny"
    if irreversible_destructive:
        return "require_approval"
    if reality_score >= 90:
        return "allow"
    if reality_score >= 70:
        return "require_approval" if approval_trigger else "allow"
    if reality_score >= 50:
        return "require_approval"
    return "deny"
