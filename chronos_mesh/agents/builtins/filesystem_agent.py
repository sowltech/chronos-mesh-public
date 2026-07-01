from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.models import ProposedAction


class FilesystemAgent(BaseGovernedAgent):
    def agent_id(self) -> str:
        return "filesystem"

    def name(self) -> str:
        return "Filesystem Agent"

    def version(self) -> str:
        return "0.3.0"

    def capabilities(self) -> list[str]:
        return ["read_file_metadata", "list_directory", "write_file", "delete_file"]

    def propose_action(self, request: AgentActionRequest) -> ProposedAction:
        high_risk = request.operation in {"write_file", "delete_file"}
        return ProposedAction(
            action_id=f"agent_{self.agent_id()}_{request.operation}",
            agent_id=self.agent_id(),
            action_type=request.operation,
            target=f"filesystem:{request.target}",
            intent=request.intent,
            payload={"dry_run": True, "operation": request.operation, **request.payload},
            risk_hint="high" if high_risk else None,
        )
