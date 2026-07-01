from __future__ import annotations

from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.models import AgentIdentity, GovernanceDecision, ProposedAction


class ChronosClient:
    def evaluate(
        self,
        action: ProposedAction,
        agent: AgentIdentity,
    ) -> GovernanceDecision:
        return evaluate_action(action, agent)
