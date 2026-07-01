from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class CompiledPolicy:
    version: str
    effective_date: str
    checksum: str
    signature: str | None
    provenance: str
    genes: list[dict[str, Any]]


def policy_checksum(payload: dict[str, Any]) -> str:
    rendered = yaml.safe_dump(payload, sort_keys=True)
    return hashlib.sha256(rendered.encode()).hexdigest()


def compile_policy(path: Path) -> CompiledPolicy:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, dict):
        raise ValueError("policy must be a mapping")
    genes = payload.get("genes", [])
    if not isinstance(genes, list) or not genes:
        raise ValueError("policy must include a non-empty genes list")
    for gene in genes:
        if not isinstance(gene, dict):
            raise ValueError("policy gene must be a mapping")
        for required in ("id", "name", "rule", "severity"):
            if required not in gene:
                raise ValueError(f"policy gene missing {required}")
    return CompiledPolicy(
        version=str(payload.get("version", "0.1.0")),
        effective_date=str(payload.get("effective_date", datetime.now(UTC).date())),
        checksum=policy_checksum(payload),
        signature=str(payload["signature"]) if "signature" in payload else None,
        provenance=str(payload.get("provenance", path.as_posix())),
        genes=genes,
    )


class PolicyRegistry:
    def __init__(self) -> None:
        self._active: CompiledPolicy | None = None
        self._history: list[CompiledPolicy] = []

    def activate(self, policy: CompiledPolicy) -> None:
        if self._active is not None:
            self._history.append(self._active)
        self._active = policy

    def rollback(self) -> CompiledPolicy | None:
        if not self._history:
            return self._active
        self._active = self._history.pop()
        return self._active

    def active(self) -> CompiledPolicy | None:
        return self._active


policy_registry = PolicyRegistry()
