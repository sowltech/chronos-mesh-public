from __future__ import annotations

from chronos_mesh.constellation.chaos import (
    simulate_corrupt_witness_chain,
    simulate_offline_node,
    simulate_policy_mismatch,
    simulate_version_mismatch,
)
from chronos_mesh.constellation.consensus import run_consensus
from chronos_mesh.constellation.diff import diff_constitutions
from chronos_mesh.constellation.handshake import SUPPORTED_PROTOCOL_VERSION, negotiate_handshake
from chronos_mesh.constellation.models import (
    ConsensusVote,
    ConstellationNode,
    HandshakeOffer,
    TrustVector,
)
from chronos_mesh.constellation.registry import ConstellationRegistry
from chronos_mesh.constellation.trust import calculate_network_trust
from chronos_mesh.constellation.witness import CrossNodeWitnessLedger, verify_cross_node_chain


def _node(node_id: str = "node_a") -> ConstellationNode:
    return ConstellationNode(
        id=node_id,
        name="Node",
        version="0.3.0",
        trust_level=75,
        constitution="default",
        capabilities=["governance"],
    )


def test_constellation_registry_lifecycle() -> None:
    registry = ConstellationRegistry()
    registry.register(_node())
    assert registry.discover("node_a") is not None
    assert registry.heartbeat("node_a").heartbeat is not None
    assert len(registry.list()) == 1
    assert registry.unregister("node_a") is True


def test_constitutional_handshake_accepts_compatible_node() -> None:
    result = negotiate_handshake(
        HandshakeOffer(
            identity=_node(),
            software_version="0.3.0",
            constitution_checksum="abc",
            policy_checksum="def",
            supported_protocol_version=SUPPORTED_PROTOCOL_VERSION,
            public_signing_key="pub",
            witness_chain_hash="hash",
        )
    )
    assert result.trusted is True


def test_consensus_strategies_are_deterministic() -> None:
    votes = [
        ConsensusVote(node_id="a", vote="allow", trust_level=90, reason="ok"),
        ConsensusVote(node_id="b", vote="deny", trust_level=20, reason="risk"),
        ConsensusVote(node_id="c", vote="allow", trust_level=80, reason="ok"),
    ]
    assert run_consensus(votes, "majority").decision == "allow"
    assert run_consensus(votes, "weighted_trust").decision == "allow"


def test_cross_node_witness_tampering_fails() -> None:
    ledger = CrossNodeWitnessLedger()
    record = ledger.append(
        node_id="node_a",
        trace_id="trace",
        origin_node="node_a",
        destination_node="node_b",
        decision_hash="hash",
    )
    assert ledger.verify_cross_node_chain() is True
    tampered = record.model_copy(update={"decision_hash": "tamper"})
    assert verify_cross_node_chain([tampered]) is False


def test_trust_fabric_score() -> None:
    score = calculate_network_trust(
        TrustVector(
            node_id="node",
            accuracy=80,
            availability=90,
            evidence_quality=70,
            policy_compliance=80,
            witness_integrity=100,
            recovery_success=60,
        )
    )
    assert score == 80


def test_constitution_diff() -> None:
    left = {"genes": [{"id": "A", "rule": "keep"}]}
    right = {"genes": [{"id": "A", "rule": "changed"}, {"id": "B", "rule": "new"}]}
    diff = diff_constitutions(left, right)
    assert diff.added_rules == ["B"]
    assert diff.changed_rules == ["A"]
    assert diff.compatibility_score < 100


def test_chaos_scenarios() -> None:
    assert simulate_offline_node() is True
    assert simulate_corrupt_witness_chain() is True
    assert simulate_version_mismatch() is True
    assert simulate_policy_mismatch() is True
