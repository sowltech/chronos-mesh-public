from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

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


def test_concurrent_claim_has_one_winner(tmp_path) -> None:
    path = tmp_path / "approvals.jsonl"
    approval = ApprovalStore(path).create("action")
    barrier = Barrier(2)

    def claim() -> bool:
        store = ApprovalStore(path)
        barrier.wait(timeout=10)
        return store.claim(approval.approval_id, "action")

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(claim) for _ in range(2)]
        assert sorted(future.result() for future in futures) == [False, True]
    assert not ApprovalStore(path).claim(approval.approval_id, "action")


def test_claim_checks_action_and_expiry(tmp_path) -> None:
    store = ApprovalStore(tmp_path / "approvals.jsonl")
    valid = store.create("action")
    expired = store.create("action", hours=-1)
    assert not store.claim(valid.approval_id, "wrong")
    assert not store.claim(expired.approval_id, "action")
    assert store.claim(valid.approval_id, "action")
