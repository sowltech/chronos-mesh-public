from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.filesystem_agent import FilesystemAgent
from chronos_mesh.core.models import ProposedAction


def test_agent_manifest_shape_and_dry_run() -> None:
    agent = FilesystemAgent()
    request = AgentActionRequest(
        operation="list_directory",
        target=".",
        intent="List directory metadata in dry-run mode",
    )
    action = agent.propose_action(request)
    assert isinstance(action, ProposedAction)
    assert action.payload["dry_run"] is True
    assert agent.health().dry_run is True
