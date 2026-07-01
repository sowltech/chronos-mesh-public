from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.models import AgentIdentity, GovernanceDecision


def govern_agent_action(
    agent: BaseGovernedAgent,
    action_request: AgentActionRequest,
) -> GovernanceDecision:
    proposed = agent.propose_action(action_request)
    identity = AgentIdentity(
        agent_id=agent.agent_id(),
        name=agent.name(),
        purpose="Dry-run governed agent adapter",
        trust_level=60,
        allowed_domains=agent.capabilities(),
    )
    return evaluate_action(proposed, identity)
