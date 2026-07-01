from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class StorageConfig:
    witness_path: Path
    approvals_path: Path
    sqlite_path: Path


@dataclass(frozen=True)
class PolicyConfig:
    constitution_path: Path
    version: str


@dataclass(frozen=True)
class ChronosConfig:
    root: Path
    data_dir: Path
    witness_path: Path
    approvals_path: Path
    sqlite_path: Path
    dry_run: bool = True
    environment: str = "development"
    tenant_id: str = "default"
    log_level: str = "INFO"
    policy_version: str = "0.1.0"
    constitution_path: Path | None = None
    json_logs: bool = True
    metrics_enabled: bool = True
    tracing_enabled: bool = True
    agents_enabled: bool = False

    @classmethod
    def default(cls) -> ChronosConfig:
        config_name = os.getenv("CHRONOS_MESH_CONFIG", "development")
        config_path = Path("config") / f"{config_name}.yaml"
        if config_path.exists():
            return cls.from_yaml(config_path)

        data_dir = Path(os.getenv("CHRONOS_MESH_DATA_DIR", "data"))
        return cls.from_values(
            environment=os.getenv("CHRONOS_MESH_ENVIRONMENT", config_name),
            data_dir=data_dir,
            witness_path=data_dir / "witness" / "decisions.jsonl",
            approvals_path=data_dir / "approvals" / "approvals.jsonl",
            sqlite_path=data_dir / "chronos_mesh.db",
            tenant_id=os.getenv("CHRONOS_MESH_TENANT_ID", "default"),
            dry_run=os.getenv("CHRONOS_MESH_DRY_RUN", "true").lower() != "false",
        )

    @classmethod
    def from_yaml(cls, path: Path) -> ChronosConfig:
        root = Path.cwd()
        loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(loaded, dict):
            loaded = {}
        storage = _dict_value(loaded, "storage")
        policy = _dict_value(loaded, "policy")
        observability = _dict_value(loaded, "observability")
        data_dir = Path(os.getenv("CHRONOS_MESH_DATA_DIR", "data"))
        env_data_dir_set = "CHRONOS_MESH_DATA_DIR" in os.environ
        default_witness_path = (
            data_dir / "witness" / "decisions.jsonl"
            if env_data_dir_set
            else storage.get("witness_path", data_dir / "witness" / "decisions.jsonl")
        )
        default_approval_path = (
            data_dir / "approvals" / "approvals.jsonl"
            if env_data_dir_set
            else storage.get("approval_path", data_dir / "approvals" / "approvals.jsonl")
        )
        default_sqlite_path = (
            data_dir / "chronos_mesh.db"
            if env_data_dir_set
            else storage.get("sqlite_path", data_dir / "chronos_mesh.db")
        )
        return cls.from_values(
            environment=str(
                os.getenv("CHRONOS_MESH_ENVIRONMENT", loaded.get("environment", "development"))
            ),
            data_dir=data_dir,
            witness_path=Path(
                os.getenv(
                    "CHRONOS_MESH_WITNESS_PATH",
                    str(default_witness_path),
                )
            ),
            approvals_path=Path(
                os.getenv(
                    "CHRONOS_MESH_APPROVAL_PATH",
                    str(default_approval_path),
                )
            ),
            sqlite_path=Path(
                os.getenv(
                    "CHRONOS_MESH_SQLITE_PATH",
                    str(default_sqlite_path),
                )
            ),
            tenant_id=str(os.getenv("CHRONOS_MESH_TENANT_ID", loaded.get("tenant_id", "default"))),
            dry_run=os.getenv("CHRONOS_MESH_DRY_RUN", str(loaded.get("dry_run", True))).lower()
            != "false",
            log_level=str(os.getenv("CHRONOS_MESH_LOG_LEVEL", loaded.get("log_level", "INFO"))),
            policy_version=str(policy.get("version", "0.1.0")),
            constitution_path=Path(str(policy["constitution_path"]))
            if "constitution_path" in policy
            else None,
            json_logs=bool(observability.get("json_logs", True)),
            metrics_enabled=bool(observability.get("metrics_enabled", True)),
            tracing_enabled=bool(observability.get("tracing_enabled", True)),
            agents_enabled=os.getenv("CHRONOS_AGENTS_ENABLED", "false").lower() == "true",
            root=root,
        )

    @classmethod
    def from_values(
        cls,
        *,
        environment: str,
        data_dir: Path,
        witness_path: Path,
        approvals_path: Path,
        sqlite_path: Path,
        tenant_id: str,
        dry_run: bool,
        log_level: str = "INFO",
        policy_version: str = "0.1.0",
        constitution_path: Path | None = None,
        json_logs: bool = True,
        metrics_enabled: bool = True,
        tracing_enabled: bool = True,
        agents_enabled: bool = False,
        root: Path | None = None,
    ) -> ChronosConfig:
        root = root or Path.cwd()
        if not data_dir.is_absolute():
            data_dir = root / data_dir
        if not witness_path.is_absolute():
            witness_path = root / witness_path
        if not approvals_path.is_absolute():
            approvals_path = root / approvals_path
        if not sqlite_path.is_absolute():
            sqlite_path = root / sqlite_path
        if constitution_path is not None and not constitution_path.is_absolute():
            constitution_path = root / constitution_path
        return cls(
            root=root,
            data_dir=data_dir,
            witness_path=witness_path,
            approvals_path=approvals_path,
            sqlite_path=sqlite_path,
            dry_run=dry_run,
            environment=environment,
            tenant_id=tenant_id,
            log_level=log_level,
            policy_version=policy_version,
            constitution_path=constitution_path,
            json_logs=json_logs,
            metrics_enabled=metrics_enabled,
            tracing_enabled=tracing_enabled,
            agents_enabled=agents_enabled,
        )

    def ensure_dirs(self) -> None:
        self.witness_path.parent.mkdir(parents=True, exist_ok=True)
        self.approvals_path.parent.mkdir(parents=True, exist_ok=True)
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)


def _dict_value(data: dict[str, Any], key: str) -> dict[str, Any]:
    value = data.get(key, {})
    return value if isinstance(value, dict) else {}
