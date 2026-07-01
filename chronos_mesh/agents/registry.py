from __future__ import annotations

from chronos_mesh.agents.base import BaseGovernedAgent


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, BaseGovernedAgent] = {}

    def register(self, agent: BaseGovernedAgent) -> BaseGovernedAgent:
        agent_id = agent.agent_id()
        if agent_id in self._agents:
            raise ValueError(f"agent already registered: {agent_id}")
        self._agents[agent_id] = agent
        return agent

    def get(self, agent_id: str) -> BaseGovernedAgent | None:
        return self._agents.get(agent_id)

    def list(self) -> list[BaseGovernedAgent]:
        return sorted(self._agents.values(), key=lambda agent: agent.agent_id())

    def clear(self) -> None:
        self._agents.clear()


agent_registry = AgentRegistry()
