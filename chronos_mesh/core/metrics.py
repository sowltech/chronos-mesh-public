from __future__ import annotations

from dataclasses import dataclass, field

from chronos_mesh.core.models import GovernanceDecision


@dataclass
class MetricsRegistry:
    decision_count: int = 0
    allow_count: int = 0
    deny_count: int = 0
    approval_count: int = 0
    entropy_total: int = 0
    reality_score_total: int = 0
    projection_latency_ms_total: float = 0.0
    policy_violations: int = 0
    immune_cell_votes: dict[str, int] = field(default_factory=dict)
    civilisation_votes: dict[str, int] = field(default_factory=dict)
    trust_score_changes: int = 0

    def record_decision(
        self,
        decision: GovernanceDecision,
        *,
        policy_violation_count: int,
        projection_latency_ms: float,
    ) -> None:
        self.decision_count += 1
        self.entropy_total += decision.entropy_delta
        self.reality_score_total += decision.reality_score
        self.projection_latency_ms_total += projection_latency_ms
        self.policy_violations += policy_violation_count
        self.trust_score_changes += decision.trust_delta
        if decision.final_decision == "allow":
            self.allow_count += 1
        if decision.final_decision == "deny":
            self.deny_count += 1
        if decision.approval_required:
            self.approval_count += 1
        for immune_vote in decision.immune_votes:
            key = f"{immune_vote.cell_name}_{immune_vote.vote}"
            self.immune_cell_votes[key] = self.immune_cell_votes.get(key, 0) + 1
        for civilisation_vote in decision.civilisation_votes:
            key = f"{civilisation_vote.civilisation}_{civilisation_vote.vote}"
            self.civilisation_votes[key] = self.civilisation_votes.get(key, 0) + 1

    def render_prometheus(self) -> str:
        decision_count = max(self.decision_count, 1)
        lines = [
            "# HELP chronos_decision_count Total governance decisions.",
            "# TYPE chronos_decision_count counter",
            f"chronos_decision_count {self.decision_count}",
            f"chronos_allow_count {self.allow_count}",
            f"chronos_deny_count {self.deny_count}",
            f"chronos_approval_count {self.approval_count}",
            f"chronos_average_entropy {self.entropy_total / decision_count:.4f}",
            f"chronos_average_reality_score {self.reality_score_total / decision_count:.4f}",
            f"chronos_projection_latency_ms_total {self.projection_latency_ms_total:.4f}",
            f"chronos_policy_violations {self.policy_violations}",
            f"chronos_trust_score_changes {self.trust_score_changes}",
        ]
        for key, value in sorted(self.immune_cell_votes.items()):
            lines.append(f'chronos_immune_cell_votes{{vote="{key}"}} {value}')
        for key, value in sorted(self.civilisation_votes.items()):
            lines.append(f'chronos_civilisation_votes{{vote="{key}"}} {value}')
        return "\n".join(lines) + "\n"


metrics_registry = MetricsRegistry()
