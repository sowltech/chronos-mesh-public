from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.models import ProposedAction


class DocumentAgent(BaseGovernedAgent):
    def agent_id(self) -> str:
        return "document"

    def name(self) -> str:
        return "Document Agent"

    def version(self) -> str:
        return "0.3.0"

    def capabilities(self) -> list[str]:
        return [
            "summarize_document",
            "extract_schema",
            "create_sanitized_report",
            "export_pdf",
            "publish_document",
        ]

    def propose_action(self, request: AgentActionRequest) -> ProposedAction:
        high_risk = request.operation == "publish_document"
        return ProposedAction(
            action_id=f"agent_{self.agent_id()}_{request.operation}",
            agent_id=self.agent_id(),
            action_type=f"document_{request.operation}",
            target=f"document:{request.target}",
            intent=request.intent,
            payload={"dry_run": True, "operation": request.operation, **request.payload},
            risk_hint="high" if high_risk else None,
        )
