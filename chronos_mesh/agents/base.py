from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from chronos_mesh.core.models import ProposedAction


class AgentActionRequest(BaseModel):
    operation: str
    target: str
    intent: str
    payload: dict[str, Any] = Field(default_factory=dict)


class AgentHealth(BaseModel):
    agent_id: str
    status: str
    dry_run: bool = True
    details: dict[str, Any] = Field(default_factory=dict)


class BaseGovernedAgent(ABC):
    @abstractmethod
    def agent_id(self) -> str: ...

    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def version(self) -> str: ...

    @abstractmethod
    def capabilities(self) -> list[str]: ...

    def health(self) -> AgentHealth:
        return AgentHealth(agent_id=self.agent_id(), status="ok", dry_run=True)

    @abstractmethod
    def propose_action(self, request: AgentActionRequest) -> ProposedAction: ...

    def dry_run(self, request: AgentActionRequest) -> dict[str, Any]:
        action = self.propose_action(request)
        return {
            "dry_run": True,
            "agent_id": self.agent_id(),
            "proposed_action": action.model_dump(),
        }
