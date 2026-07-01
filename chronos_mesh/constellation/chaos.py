from __future__ import annotations

from chronos_mesh.constellation.handshake import SUPPORTED_PROTOCOL_VERSION, negotiate_handshake
from chronos_mesh.constellation.models import ConstellationNode, HandshakeOffer
from chronos_mesh.constellation.witness import CrossNodeWitnessLedger, verify_cross_node_chain


def simulate_version_mismatch() -> bool:
    offer = _offer(protocol="chronos-federation/0.0")
    return not negotiate_handshake(offer).trusted


def simulate_policy_mismatch() -> bool:
    offer = _offer(policy_checksum="")
    return not negotiate_handshake(offer).trusted


def simulate_corrupt_witness_chain() -> bool:
    ledger = CrossNodeWitnessLedger()
    record = ledger.append(
        node_id="node_a",
        trace_id="trace",
        origin_node="node_a",
        destination_node="node_b",
        decision_hash="decision_hash",
    )
    corrupt = record.model_copy(update={"decision_hash": "tampered"})
    return not verify_cross_node_chain([corrupt])


def simulate_offline_node() -> bool:
    node = ConstellationNode(
        id="offline",
        name="Offline Node",
        version="0.3.0",
        trust_level=0,
        constitution="default",
        status="offline",
    )
    return node.status == "offline"


def _offer(
    protocol: str = SUPPORTED_PROTOCOL_VERSION,
    policy_checksum: str = "policy",
) -> HandshakeOffer:
    return HandshakeOffer(
        identity=ConstellationNode(
            id="node",
            name="Node",
            version="0.3.0",
            trust_level=50,
            constitution="default",
        ),
        software_version="0.3.0",
        constitution_checksum="constitution",
        policy_checksum=policy_checksum,
        supported_protocol_version=protocol,
        public_signing_key="public-key",
        witness_chain_hash="witness",
    )
