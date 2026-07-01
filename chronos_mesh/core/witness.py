from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def _canonical(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def _record_hash(previous_hash: str, timestamp: str, decision: dict[str, Any]) -> str:
    return hashlib.sha256(
        f"{previous_hash}|{timestamp}|{_canonical(decision)}".encode()
    ).hexdigest()


class WitnessChain:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    def latest_hash(self) -> str:
        rows = [
            line
            for line in self.path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if not rows:
            return GENESIS_HASH
        return str(json.loads(rows[-1])["record_hash"])

    def append(self, decision: dict[str, Any]) -> str:
        timestamp = datetime.now(UTC).isoformat()
        previous_hash = self.latest_hash()
        digest = _record_hash(previous_hash, timestamp, decision)
        row = {
            "decision_id": decision["decision_id"],
            "previous_hash": previous_hash,
            "record_hash": digest,
            "timestamp": timestamp,
            "decision": decision,
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, sort_keys=True, default=str) + "\n")
        return digest

    def verify(self) -> bool:
        previous_hash = GENESIS_HASH
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            expected = _record_hash(
                previous_hash,
                str(row["timestamp"]),
                dict(row["decision"]),
            )
            if row["previous_hash"] != previous_hash or row["record_hash"] != expected:
                return False
            previous_hash = str(row["record_hash"])
        return True


def verify_witness_chain(path: Path | None = None) -> bool:
    target = path or Path("data/witness/decisions.jsonl")
    return WitnessChain(target).verify()
