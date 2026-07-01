from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest, BaseGovernedAgent
from chronos_mesh.core.models import ProposedAction


class MonitorAgent(BaseGovernedAgent):
    def agent_id(self) -> str:
        return "monitor"

    def name(self) -> str:
        return "Monitor Agent"

    def version(self) -> str:
        return "0.3.0"

    def capabilities(self) -> list[str]:
        return ["healthcheck", "metrics_scrape", "alert", "incident_report", "quarantine_service"]

    def propose_action(self, request: AgentActionRequest) -> ProposedAction:
        high_risk = request.operation == "quarantine_service"
        return ProposedAction(
            action_id=f"agent_{self.agent_id()}_{request.operation}",
            agent_id=self.agent_id(),
            action_type=f"monitor_{request.operation}",
            target=f"monitor:{request.target}",
            intent=request.intent,
            payload={"dry_run": True, "operation": request.operation, **request.payload},
            risk_hint="high" if high_risk else None,
        )
