from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from chronos_mesh.core.models import ProposedAction


class ConnectorAdapter(Protocol):
    name: str

    def propose_action(
        self,
        *,
        action_id: str,
        agent_id: str,
        intent: str,
        payload: dict[str, Any],
    ) -> ProposedAction: ...


@dataclass(frozen=True)
class ReadOnlyConnector:
    name: str
    action_type: str
    target_prefix: str

    def propose_action(
        self,
        *,
        action_id: str,
        agent_id: str,
        intent: str,
        payload: dict[str, Any],
    ) -> ProposedAction:
        return ProposedAction(
            action_id=action_id,
            agent_id=agent_id,
            action_type=self.action_type,
            target=f"{self.target_prefix}:{payload.get('target', 'unknown')}",
            intent=intent,
            payload={"connector": self.name, "dry_run": True, **payload},
        )
