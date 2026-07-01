from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.models import ProposedAction


def adapter_propose(agent: BaseGovernedAgent, request: AgentActionRequest) -> ProposedAction:
    return agent.propose_action(request)
