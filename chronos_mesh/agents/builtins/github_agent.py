from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.models import ProposedAction


class GitHubAgent(BaseGovernedAgent):
    def agent_id(self) -> str:
        return "github"

    def name(self) -> str:
        return "GitHub Agent"

    def version(self) -> str:
        return "0.3.0"

    def capabilities(self) -> list[str]:
        return ["create_issue", "open_pr", "comment", "tag_release", "modify_branch_protection"]

    def propose_action(self, request: AgentActionRequest) -> ProposedAction:
        high_risk = request.operation in {"tag_release", "modify_branch_protection"}
        return ProposedAction(
            action_id=f"agent_{self.agent_id()}_{request.operation}",
            agent_id=self.agent_id(),
            action_type=f"github_{request.operation}",
            target=f"github:{request.target}",
            intent=request.intent,
            payload={"dry_run": True, "operation": request.operation, **request.payload},
            risk_hint="high" if high_risk else None,
        )
