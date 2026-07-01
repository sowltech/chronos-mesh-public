from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TenantNamespace:
    tenant_id: str
    root: Path

    @property
    def witness_path(self) -> Path:
        return self.root / self.tenant_id / "witness" / "decisions.jsonl"

    @property
    def approvals_path(self) -> Path:
        return self.root / self.tenant_id / "approvals" / "approvals.jsonl"

    @property
    def sqlite_path(self) -> Path:
        return self.root / self.tenant_id / "chronos_mesh.db"


def tenant_namespace(tenant_id: str, root: Path = Path("data/tenants")) -> TenantNamespace:
    return TenantNamespace(tenant_id=tenant_id, root=root)
