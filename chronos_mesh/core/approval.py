from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ApprovalRecord:
    approval_id: str
    action_id: str
    approved_by: str
    expires_at: str
    used: bool
    approval_hash: str


def _hash_record(record: dict[str, Any]) -> str:
    material = json.dumps(
        {key: value for key, value in record.items() if key != "approval_hash"},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


class ApprovalStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    def create(
        self,
        action_id: str,
        approved_by: str = "operator",
        hours: int = 1,
    ) -> ApprovalRecord:
        record: dict[str, Any] = {
            "approval_id": f"appr_{uuid.uuid4().hex}",
            "action_id": action_id,
            "approved_by": approved_by,
            "expires_at": (datetime.now(UTC) + timedelta(hours=hours)).isoformat(),
            "used": False,
        }
        record["approval_hash"] = _hash_record(record)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
        return ApprovalRecord(
            approval_id=str(record["approval_id"]),
            action_id=str(record["action_id"]),
            approved_by=str(record["approved_by"]),
            expires_at=str(record["expires_at"]),
            used=bool(record["used"]),
            approval_hash=str(record["approval_hash"]),
        )

    def list(self) -> list[ApprovalRecord]:
        records: list[ApprovalRecord] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(ApprovalRecord(**json.loads(line)))
        return records

    def validate(self, approval_id: str, action_id: str) -> bool:
        for record in self.list():
            if record.approval_id != approval_id:
                continue
            if record.action_id != action_id or record.used:
                return False
            if datetime.fromisoformat(record.expires_at) <= datetime.now(UTC):
                return False
            return record.approval_hash == _hash_record(record.__dict__)
        return False

    def mark_used(self, approval_id: str) -> None:
        records = [record.__dict__ for record in self.list()]
        for record in records:
            if record["approval_id"] == approval_id:
                record["used"] = True
                record["approval_hash"] = _hash_record(record)
        self.path.write_text(
            "".join(json.dumps(record, sort_keys=True) + "\n" for record in records),
            encoding="utf-8",
        )
