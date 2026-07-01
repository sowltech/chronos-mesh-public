from __future__ import annotations

from pathlib import Path

from chronos_mesh.connectors.filesystem import FilesystemConnector
from chronos_mesh.core.config import ChronosConfig
from chronos_mesh.core.models import ProposedAction
from chronos_mesh.core.policy_engine import compile_policy
from chronos_mesh.core.tenancy import tenant_namespace
from chronos_mesh.immune_cells import discover_plugins
from chronos_mesh.security import generate_sbom


def test_typed_config_preserves_data_dir_override(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    config = ChronosConfig.default()
    assert config.witness_path == tmp_path / "witness" / "decisions.jsonl"
    assert config.approvals_path == tmp_path / "approvals" / "approvals.jsonl"
    assert config.sqlite_path == tmp_path / "chronos_mesh.db"


def test_policy_compiler_generates_checksum() -> None:
    policy = compile_policy(Path("chronos_mesh/policies/default_constitution.yaml"))
    assert policy.checksum
    assert len(policy.genes) >= 5


def test_immune_plugin_discovery() -> None:
    plugins = discover_plugins()
    names = {plugin.name for plugin in plugins}
    assert {"IntegrityCell", "PrivacyCell", "FinanceCell"}.issubset(names)


def test_connector_generates_proposed_action_without_execution() -> None:
    action = FilesystemConnector.propose_action(
        action_id="act_file",
        agent_id="agent",
        intent="Review local file proposal",
        payload={"target": "README.md"},
    )
    assert isinstance(action, ProposedAction)
    assert action.payload["dry_run"] is True
    assert action.target == "filesystem:README.md"


def test_tenant_namespace_paths_are_isolated(tmp_path) -> None:
    namespace = tenant_namespace("tenant_a", tmp_path)
    assert namespace.witness_path == tmp_path / "tenant_a" / "witness" / "decisions.jsonl"
    assert namespace.approvals_path == tmp_path / "tenant_a" / "approvals" / "approvals.jsonl"
    assert namespace.sqlite_path == tmp_path / "tenant_a" / "chronos_mesh.db"


def test_sbom_generation_is_local() -> None:
    sbom = generate_sbom()
    assert sbom["format"] == "chronos-mesh-local-sbom"
    assert int(sbom["package_count"]) > 0
