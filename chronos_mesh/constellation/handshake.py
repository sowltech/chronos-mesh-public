from __future__ import annotations

from chronos_mesh.constellation.models import HandshakeOffer, HandshakeResult

SUPPORTED_PROTOCOL_VERSION = "chronos-federation/0.3"


def negotiate_handshake(offer: HandshakeOffer) -> HandshakeResult:
    if offer.supported_protocol_version != SUPPORTED_PROTOCOL_VERSION:
        return HandshakeResult(
            trusted=False,
            reason="protocol version mismatch",
            protocol_version=SUPPORTED_PROTOCOL_VERSION,
            node_id=offer.identity.id,
        )
    if not offer.constitution_checksum or not offer.policy_checksum:
        return HandshakeResult(
            trusted=False,
            reason="missing policy or constitution checksum",
            protocol_version=SUPPORTED_PROTOCOL_VERSION,
            node_id=offer.identity.id,
        )
    if not offer.public_signing_key or not offer.witness_chain_hash:
        return HandshakeResult(
            trusted=False,
            reason="missing signing key or witness hash",
            protocol_version=SUPPORTED_PROTOCOL_VERSION,
            node_id=offer.identity.id,
        )
    return HandshakeResult(
        trusted=True,
        reason="compatible constitutional handshake",
        protocol_version=SUPPORTED_PROTOCOL_VERSION,
        node_id=offer.identity.id,
    )
