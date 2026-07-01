from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent


def dry_run_agent(agent: BaseGovernedAgent, request: AgentActionRequest) -> dict[str, object]:
    return agent.dry_run(request)
