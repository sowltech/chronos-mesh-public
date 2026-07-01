from __future__ import annotations

from chronos_mesh.core.approval import ApprovalStore


def test_expired_approval_invalid(tmp_path) -> None:
    store = ApprovalStore(tmp_path / "approvals.jsonl")
    approval = store.create("act_1", hours=-1)
    assert store.validate(approval.approval_id, "act_1") is False


def test_used_approval_invalid(tmp_path) -> None:
    store = ApprovalStore(tmp_path / "approvals.jsonl")
    approval = store.create("act_1", hours=1)
    assert store.validate(approval.approval_id, "act_1") is True
    store.mark_used(approval.approval_id)
    assert store.validate(approval.approval_id, "act_1") is False


def test_approval_must_bind_to_action_id(tmp_path) -> None:
    store = ApprovalStore(tmp_path / "approvals.jsonl")
    approval = store.create("act_1", hours=1)
    assert store.validate(approval.approval_id, "act_2") is False
