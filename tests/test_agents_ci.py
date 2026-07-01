from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.ci_agent import CIAgent


def test_ci_deploy_requires_approval() -> None:
    action = CIAgent().propose_action(
        AgentActionRequest(operation="deploy", target="production", intent="Deploy in dry run")
    )
    assert action.risk_hint == "high"
