from __future__ import annotations

import pytest

from chronos_mesh.agents.builtins.filesystem_agent import FilesystemAgent
from chronos_mesh.agents.registry import AgentRegistry


def test_agent_registry_rejects_duplicate_ids() -> None:
    registry = AgentRegistry()
    agent = FilesystemAgent()
    registry.register(agent)
    with pytest.raises(ValueError):
        registry.register(agent)
