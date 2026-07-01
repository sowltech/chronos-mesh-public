from __future__ import annotations

import uuid
from datetime import UTC, datetime

from chronos_mesh.core.config import ChronosConfig
from chronos_mesh.core.entropy import calculate_entropy_delta
from chronos_mesh.core.events import event_bus
from chronos_mesh.core.genome import load_constitution, validate_genome
from chronos_mesh.core.immune_cells import run_immune_cells
from chronos_mesh.core.metrics import metrics_registry
from chronos_mesh.core.models import AgentIdentity, GovernanceDecision, ProposedAction
from chronos_mesh.core.observability import log_json, timed_span
from chronos_mesh.core.scoring import calculate_reality_score, decide
from chronos_mesh.core.temporal_projection import project_futures
from chronos_mesh.core.trust_gravity import calculate_trust_delta
from chronos_mesh.core.witness import WitnessChain
from chronos_mesh.storage.sqlite_store import SQLiteStore


def evaluate_action(
    action: ProposedAction,
    agent: AgentIdentity,
    config: ChronosConfig | None = None,
) -> GovernanceDecision:
    config = config or ChronosConfig.default()
    config.ensure_dirs()
    if action.agent_id != agent.agent_id:
        raise ValueError("action.agent_id must match agent.agent_id")

    event_bus.publish(
        "ActionSubmitted",
        {"action_id": action.action_id, "agent_id": agent.agent_id},
    )
    constitution = load_constitution()
    with timed_span("temporal_projection") as projection_span:
        projections = project_futures(action)
    projection_latency_ms = float(projection_span.get("duration_ms", 0.0))
    event_bus.publish(
        "ProjectionCompleted",
        {
            "action_id": action.action_id,
            "projection_count": len(projections),
            "duration_ms": projection_latency_ms,
        },
    )
    entropy_delta = calculate_entropy_delta(action)
    event_bus.publish(
        "EntropyCalculated",
        {"action_id": action.action_id, "entropy_delta": entropy_delta},
    )
    immune_votes = run_immune_cells(action)
    event_bus.publish(
        "ImmuneReviewFinished",
        {"action_id": action.action_id, "vote_count": len(immune_votes)},
    )
    civilisation_votes = run_civilisation_votes(action)
    violations = validate_genome(action, constitution)
    for violation in violations:
        event_bus.publish(
            "PolicyViolationDetected",
            {
                "action_id": action.action_id,
                "gene_id": violation.gene_id,
                "severity": violation.severity,
            },
        )
    reality_score = calculate_reality_score(
        agent,
        projections,
        entropy_delta,
        immune_votes,
        civilisation_votes,
        violations,
    )
    text = " ".join([action.action_type, action.target, action.intent, str(action.payload)]).lower()
    critical_secret_exposure = any(
        violation.gene_id == "GENE-001" and violation.severity == "critical"
        for violation in violations
    )
    irreversible_destructive = any(term in text for term in {"delete", "destroy", "irreversible"})
    approval_trigger = irreversible_destructive or any(
        vote.vote in {"reject", "escalate"} for vote in immune_votes
    )
    final_decision = decide(
        reality_score,
        approval_trigger=approval_trigger,
        critical_secret_exposure=critical_secret_exposure,
        irreversible_destructive=irreversible_destructive,
    )
    approval_required = final_decision == "require_approval" or approval_trigger
    clear_intent = len(action.intent.strip()) >= 12
    trust_delta = calculate_trust_delta(
        agent,
        final_decision,
        approval_required,
        violations,
        clear_intent,
    )
    reasons = [violation.reason for violation in violations]
    reasons.extend(vote.reason for vote in immune_votes if vote.vote in {"reject", "escalate"})
    reasons.extend(vote.reason for vote in civilisation_votes if vote.vote in {"reject", "delay"})
    if not reasons:
        reasons.append("temporal governance found no blocking future-state risk")

    decision = GovernanceDecision(
        decision_id=f"dec_{uuid.uuid4().hex}",
        action_id=action.action_id,
        agent_id=agent.agent_id,
        final_decision=final_decision,
        reality_score=reality_score,
        entropy_delta=entropy_delta,
        trust_delta=trust_delta,
        approval_required=approval_required,
        reasons=reasons,
        projections=projections,
        immune_votes=immune_votes,
        civilisation_votes=civilisation_votes,
        created_at=datetime.now(UTC),
    )
    event_bus.publish(
        "DecisionCreated",
        {
            "decision_id": decision.decision_id,
            "action_id": decision.action_id,
            "final_decision": decision.final_decision,
        },
    )
    witness = WitnessChain(config.witness_path)
    witness_hash = witness.append(decision.model_dump(mode="json"))
    decision.witness_hash = witness_hash
    event_bus.publish(
        "WitnessWritten",
        {"decision_id": decision.decision_id, "witness_hash": witness_hash},
    )
    if decision.approval_required:
        event_bus.publish(
            "ApprovalRequested",
            {"decision_id": decision.decision_id, "action_id": decision.action_id},
        )
    metrics_registry.record_decision(
        decision,
        policy_violation_count=len(violations),
        projection_latency_ms=projection_latency_ms,
    )
    log_json(
        "decision_created",
        decision_id=decision.decision_id,
        agent_id=decision.agent_id,
        action_id=decision.action_id,
        decision=decision.final_decision,
        risk=max(projection.risk_score for projection in projections),
        entropy=decision.entropy_delta,
        reality_score=decision.reality_score,
        duration=projection_latency_ms,
    )
    SQLiteStore(config.sqlite_path).save_decision(
        decision.decision_id,
        decision.action_id,
        decision.agent_id,
        decision.final_decision,
        decision.reality_score,
        witness_hash,
        decision.created_at.isoformat(),
    )
    return decision


from chronos_mesh.core.civilisation_vote import run_civilisation_votes  # noqa: E402
