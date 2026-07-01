from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.monitor_agent import MonitorAgent


def test_monitor_quarantine_requires_approval() -> None:
    action = MonitorAgent().propose_action(
        AgentActionRequest(
            operation="quarantine_service",
            target="service-a",
            intent="Quarantine service in dry-run proposal",
        )
    )
    assert action.risk_hint == "high"
