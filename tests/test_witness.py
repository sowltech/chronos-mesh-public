from __future__ import annotations

from chronos_mesh.core.witness import WitnessChain


def test_witness_chain_verifies(tmp_path) -> None:
    chain = WitnessChain(tmp_path / "decisions.jsonl")
    chain.append({"decision_id": "dec_1", "final_decision": "allow"})
    chain.append({"decision_id": "dec_2", "final_decision": "deny"})
    assert chain.verify() is True


def test_witness_tampering_fails(tmp_path) -> None:
    path = tmp_path / "decisions.jsonl"
    chain = WitnessChain(path)
    chain.append({"decision_id": "dec_1", "final_decision": "allow"})
    path.write_text(path.read_text(encoding="utf-8").replace("allow", "deny"), encoding="utf-8")
    assert chain.verify() is False
