from __future__ import annotations

import hashlib
import json
import os
import tempfile
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from filelock import FileLock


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
        self.lock = FileLock(str(path) + ".lock")
        with self.lock:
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
        with self.lock, self.path.open("a", encoding="utf-8") as handle:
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
        with self.lock:
            return self._read_records()

    def _read_records(self) -> list[ApprovalRecord]:
        records: list[ApprovalRecord] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(ApprovalRecord(**json.loads(line)))
        return records

    def validate(self, approval_id: str, action_id: str) -> bool:
        return any(
            record.approval_id == approval_id and self._valid(record, action_id)
            for record in self.list()
        )

    @staticmethod
    def _valid(record: ApprovalRecord, action_id: str) -> bool:
        return (
            record.action_id == action_id
            and not record.used
            and datetime.fromisoformat(record.expires_at) > datetime.now(UTC)
            and record.approval_hash == _hash_record(record.__dict__)
        )

    def claim(self, approval_id: str, action_id: str) -> bool:
        """Consume a valid approval once. Only True authorizes the caller to proceed."""
        with self.lock:
            records = self._read_records()
            for record in records:
                if record.approval_id == approval_id:
                    if not self._valid(record, action_id):
                        return False
                    self._write_used(records, approval_id)
                    return True
            return False

    def mark_used(self, approval_id: str) -> None:
        """Retire an approval unconditionally. Use claim() for authorization."""
        with self.lock:
            self._write_used(self._read_records(), approval_id)

    def _write_used(self, records: list[ApprovalRecord], approval_id: str) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=self.path.parent, delete=False
        ) as handle:
            temporary = Path(handle.name)
            try:
                for record in records:
                    data = vars(record).copy()
                    if record.approval_id == approval_id:
                        data["used"] = True
                        data["approval_hash"] = _hash_record(data)
                    handle.write(json.dumps(data, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            except BaseException:
                handle.close()
                temporary.unlink(missing_ok=True)
                raise
        try:
            os.replace(temporary, self.path)
        finally:
            temporary.unlink(missing_ok=True)
