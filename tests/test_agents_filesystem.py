from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.filesystem_agent import FilesystemAgent


def test_filesystem_delete_becomes_high_risk() -> None:
    action = FilesystemAgent().propose_action(
        AgentActionRequest(
            operation="delete_file",
            target="./example.txt",
            intent="Delete file in dry-run proposal",
        )
    )
    assert action.risk_hint == "high"
    assert action.action_type == "delete_file"
