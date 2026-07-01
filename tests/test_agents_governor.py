from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.filesystem_agent import FilesystemAgent
from chronos_mesh.agents.governor import govern_agent_action


def test_governor_returns_decision_and_witness(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    decision = govern_agent_action(
        FilesystemAgent(),
        AgentActionRequest(
            operation="delete_file",
            target="./example.txt",
            intent="Delete file through governance dry run",
        ),
    )
    assert decision.action_id == "agent_filesystem_delete_file"
    assert decision.witness_hash is not None
    assert (tmp_path / "witness" / "decisions.jsonl").exists()
