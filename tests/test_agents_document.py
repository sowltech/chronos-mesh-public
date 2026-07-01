from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.document_agent import DocumentAgent


def test_document_publish_requires_approval() -> None:
    action = DocumentAgent().propose_action(
        AgentActionRequest(
            operation="publish_document",
            target="report.md",
            intent="Publish document in dry-run proposal",
        )
    )
    assert action.risk_hint == "high"
