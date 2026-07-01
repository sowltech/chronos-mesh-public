from __future__ import annotations

from chronos_mesh.constellation.models import ConsensusResult, ConsensusStrategy, ConsensusVote


def run_consensus(
    votes: list[ConsensusVote],
    strategy: ConsensusStrategy = "majority",
) -> ConsensusResult:
    if not votes:
        return _result(strategy, "no_consensus", votes, "no votes submitted")
    if strategy == "majority":
        return _majority(votes, strategy)
    if strategy == "weighted_trust":
        return _weighted_trust(votes, strategy)
    if strategy == "constitution_priority":
        return _constitution_priority(votes, strategy)
    if strategy == "emergency_override":
        return _emergency_override(votes, strategy)
    raise ValueError(f"unknown consensus strategy: {strategy}")


def _majority(votes: list[ConsensusVote], strategy: ConsensusStrategy) -> ConsensusResult:
    allow = sum(1 for vote in votes if vote.vote == "allow")
    deny = sum(1 for vote in votes if vote.vote == "deny")
    decision = "no_consensus" if allow == deny else "allow" if allow > deny else "deny"
    return _result(strategy, decision, votes, "majority vote")


def _weighted_trust(votes: list[ConsensusVote], strategy: ConsensusStrategy) -> ConsensusResult:
    allow = sum(vote.trust_level for vote in votes if vote.vote == "allow")
    deny = sum(vote.trust_level for vote in votes if vote.vote == "deny")
    decision = "no_consensus" if allow == deny else "allow" if allow > deny else "deny"
    return _result(strategy, decision, votes, "weighted trust vote")


def _constitution_priority(
    votes: list[ConsensusVote],
    strategy: ConsensusStrategy,
) -> ConsensusResult:
    allow = sum(vote.constitution_priority for vote in votes if vote.vote == "allow")
    deny = sum(vote.constitution_priority for vote in votes if vote.vote == "deny")
    decision = "no_consensus" if allow == deny else "allow" if allow > deny else "deny"
    return _result(strategy, decision, votes, "constitution priority vote")


def _emergency_override(
    votes: list[ConsensusVote],
    strategy: ConsensusStrategy,
) -> ConsensusResult:
    emergency_denies = [vote for vote in votes if vote.emergency and vote.vote == "deny"]
    if emergency_denies:
        return _result(strategy, "deny", votes, "emergency deny override")
    return _majority(votes, strategy)


def _result(
    strategy: ConsensusStrategy,
    decision: str,
    votes: list[ConsensusVote],
    reason: str,
) -> ConsensusResult:
    return ConsensusResult(
        strategy=strategy,
        decision=decision,  # type: ignore[arg-type]
        votes_count=len(votes),
        allow_count=sum(1 for vote in votes if vote.vote == "allow"),
        deny_count=sum(1 for vote in votes if vote.vote == "deny"),
        reason=reason,
    )
