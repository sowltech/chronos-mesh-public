from __future__ import annotations

from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.models import AgentIdentity, ProposedAction


def test_safe_action_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    agent = AgentIdentity(
        agent_id="agent",
        name="StatusBot",
        purpose="Reads local status",
        trust_level=90,
        allowed_domains=["status"],
    )
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="read_status",
        target="local_status",
        intent="Read local status for operator visibility",
        payload={},
    )
    decision = evaluate_action(action, agent)
    assert decision.final_decision == "allow"
    assert decision.reality_score >= 70


def test_low_trust_agent_receives_stricter_score(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="database_write",
        target="internal_database",
        intent="Write local internal database record",
        payload={},
    )
    high = AgentIdentity(
        agent_id="agent",
        name="HighTrust",
        purpose="Ops",
        trust_level=90,
        allowed_domains=["ops"],
    )
    low = high.model_copy(update={"name": "LowTrust", "trust_level": 10})
    assert evaluate_action(action, low).reality_score < evaluate_action(action, high).reality_score
