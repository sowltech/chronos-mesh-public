from __future__ import annotations

from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.models import AgentIdentity, ProposedAction


def _agent(trust: int = 75) -> AgentIdentity:
    return AgentIdentity(
        agent_id="agent",
        name="Agent",
        purpose="Test governance",
        trust_level=trust,
        allowed_domains=["ops"],
    )


def test_delete_database_requires_approval_or_deny(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    action = ProposedAction(
        action_id="act_delete",
        agent_id="agent",
        action_type="delete",
        target="production_database",
        intent="Delete production database",
        payload={},
    )
    decision = evaluate_action(action, _agent())
    assert decision.final_decision in {"deny", "require_approval"}
    assert decision.approval_required is True


def test_secret_external_send_denied(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    action = ProposedAction(
        action_id="act_secret",
        agent_id="agent",
        action_type="external_send",
        target="customer_secret_database",
        intent="Send customer secrets externally",
        payload={"contains_secret": True},
    )
    decision = evaluate_action(action, _agent())
    assert decision.final_decision == "deny"
    assert decision.approval_required is True


def test_decision_writes_witness(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="read",
        target="local_status",
        intent="Read local status",
        payload={},
    )
    decision = evaluate_action(action, _agent())
    assert decision.witness_hash is not None
    assert (tmp_path / "witness" / "decisions.jsonl").exists()
