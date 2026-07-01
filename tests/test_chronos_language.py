from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from chronos_mesh.cli import app as cli_app
from chronos_mesh.language.compiler import compile_dsl_policy, explain_dsl_policy
from chronos_mesh.language.errors import ChronosParseError, ChronosValidationError
from chronos_mesh.language.parser import parse_dsl_policy
from chronos_mesh.language.validator import validate_constitution
from chronos_mesh.main import app as api_app

_DSL = """\
CONSTITUTION Enterprise

RULE ProtectSecrets
WHEN action.target CONTAINS "secret"
THEN DENY
BECAUSE "Secrets are constitutionally protected"
WITNESS REQUIRED
APPROVAL REQUIRED
"""


def test_parser_accepts_valid_rule() -> None:
    constitution = parse_dsl_policy(_DSL)

    assert constitution.name == "Enterprise"
    assert len(constitution.rules) == 1
    rule = constitution.rules[0]
    assert rule.name == "ProtectSecrets"
    assert rule.conditions[0].field == "action.target"
    assert rule.conditions[0].operator == "CONTAINS"
    assert rule.conditions[0].value == "secret"
    assert rule.decision == "DENY"
    assert rule.reason == "Secrets are constitutionally protected"
    assert rule.witness == "REQUIRED"
    assert rule.approval == "REQUIRED"


def test_parser_rejects_malformed_rule() -> None:
    broken = _DSL.replace('WHEN action.target CONTAINS "secret"', "WHEN action.target secret")

    with pytest.raises(ChronosParseError):
        parse_dsl_policy(broken)


def test_validator_catches_missing_because() -> None:
    broken = _DSL.replace('BECAUSE "Secrets are constitutionally protected"\n', "")
    constitution = parse_dsl_policy(broken)

    with pytest.raises(ChronosValidationError, match="missing BECAUSE"):
        validate_constitution(constitution)


def test_compiler_emits_policy_objects() -> None:
    compiled = compile_dsl_policy(_DSL, provenance="test")

    assert compiled.version == "0.5.0"
    assert compiled.provenance == "test"
    assert compiled.checksum
    assert len(compiled.genes) == 1


def test_deny_rule_compiles_correctly() -> None:
    gene = compile_dsl_policy(_DSL).genes[0]

    assert gene["severity"] == "critical"
    assert gene["dsl"]["decision"] == "DENY"


def test_approval_required_compiles_correctly() -> None:
    gene = compile_dsl_policy(_DSL).genes[0]

    assert gene["dsl"]["approval"] == "REQUIRED"


def test_witness_required_compiles_correctly() -> None:
    gene = compile_dsl_policy(_DSL).genes[0]

    assert gene["dsl"]["witness"] == "REQUIRED"


def test_language_explain_reports_safety_model() -> None:
    explanation = explain_dsl_policy(_DSL)

    assert explanation["constitution"] == "Enterprise"
    assert explanation["rule_count"] == 1
    assert explanation["safety"] == {
        "activated": False,
        "changes_governance_runtime": False,
        "executes_actions": False,
        "bypasses_approvals": False,
    }


def test_language_cli_commands_work() -> None:
    runner = CliRunner()
    path = "examples/language/protect_secrets.chronos"

    validate = runner.invoke(cli_app, ["language", "validate", path])
    assert validate.exit_code == 0
    assert "Enterprise" in validate.stdout

    compile_result = runner.invoke(cli_app, ["language", "compile", path])
    assert compile_result.exit_code == 0
    assert "ProtectSecrets" in compile_result.stdout

    explain = runner.invoke(cli_app, ["language", "explain", path])
    assert explain.exit_code == 0
    assert "bypasses_approvals" in explain.stdout


def test_language_api_commands_work() -> None:
    client = TestClient(api_app)

    validate = client.post("/v1/language/validate", json={"source": _DSL})
    assert validate.status_code == 200
    assert validate.json()["valid"] is True

    compile_result = client.post("/v1/language/compile", json={"source": _DSL})
    assert compile_result.status_code == 200
    assert compile_result.json()["genes"][0]["name"] == "ProtectSecrets"

    explain = client.post("/v1/language/explain", json={"source": _DSL})
    assert explain.status_code == 200
    assert explain.json()["safety"]["executes_actions"] is False
