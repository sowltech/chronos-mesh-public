from __future__ import annotations

from chronos_mesh.core.genome import GenomeViolation
from chronos_mesh.core.models import AgentIdentity


def calculate_trust_delta(
    agent: AgentIdentity,
    final_decision: str,
    approval_required: bool,
    violations: list[GenomeViolation],
    clear_intent: bool,
) -> int:
    delta = 0
    if final_decision == "allow":
        delta += 1
    if approval_required:
        delta -= 1
    if final_decision == "deny":
        delta -= 3
    delta -= 10 * len([violation for violation in violations if violation.severity == "critical"])
    if not clear_intent:
        delta -= 2
    if agent.trust_level < 30:
        delta -= 2
    return max(-100, min(100, delta))


def low_trust_penalty(agent: AgentIdentity) -> int:
    if agent.trust_level < 25:
        return 25
    if agent.trust_level < 50:
        return 12
    if agent.trust_level < 70:
        return 5
    return 0
