from __future__ import annotations

import hashlib

from chronos_mesh.constellation.models import CrossNodeWitnessRecord

GENESIS_CROSS_NODE_HASH = "0" * 64


def cross_node_hash(
    *,
    previous_hash: str,
    node_id: str,
    trace_id: str,
    origin_node: str,
    destination_node: str,
    decision_hash: str,
    timestamp: str,
) -> str:
    material = "|".join(
        [
            previous_hash,
            node_id,
            trace_id,
            origin_node,
            destination_node,
            decision_hash,
            timestamp,
        ]
    )
    return hashlib.sha256(material.encode()).hexdigest()


class CrossNodeWitnessLedger:
    def __init__(self) -> None:
        self._records: list[CrossNodeWitnessRecord] = []

    def append(
        self,
        *,
        node_id: str,
        trace_id: str,
        origin_node: str,
        destination_node: str,
        decision_hash: str,
    ) -> CrossNodeWitnessRecord:
        previous_hash = (
            self._records[-1].cross_node_hash if self._records else GENESIS_CROSS_NODE_HASH
        )
        draft = CrossNodeWitnessRecord(
            node_id=node_id,
            trace_id=trace_id,
            origin_node=origin_node,
            destination_node=destination_node,
            decision_hash=decision_hash,
            previous_hash=previous_hash,
            cross_node_hash="",
        )
        digest = cross_node_hash(
            previous_hash=previous_hash,
            node_id=draft.node_id,
            trace_id=draft.trace_id,
            origin_node=draft.origin_node,
            destination_node=draft.destination_node,
            decision_hash=draft.decision_hash,
            timestamp=draft.timestamp,
        )
        record = draft.model_copy(update={"cross_node_hash": digest})
        self._records.append(record)
        return record

    def list(self) -> list[CrossNodeWitnessRecord]:
        return list(self._records)

    def verify_cross_node_chain(self) -> bool:
        return verify_cross_node_chain(self._records)


def verify_cross_node_chain(records: list[CrossNodeWitnessRecord]) -> bool:
    previous_hash = GENESIS_CROSS_NODE_HASH
    for record in records:
        expected = cross_node_hash(
            previous_hash=previous_hash,
            node_id=record.node_id,
            trace_id=record.trace_id,
            origin_node=record.origin_node,
            destination_node=record.destination_node,
            decision_hash=record.decision_hash,
            timestamp=record.timestamp,
        )
        if record.previous_hash != previous_hash or record.cross_node_hash != expected:
            return False
        previous_hash = record.cross_node_hash
    return True
