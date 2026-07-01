from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from chronos_mesh.core.policy_engine import CompiledPolicy, policy_checksum
from chronos_mesh.language.ast import ChronosConstitution, ChronosRule
from chronos_mesh.language.parser import parse_dsl_policy
from chronos_mesh.language.validator import validate_constitution


def compile_dsl_policy(text: str, *, provenance: str = "inline") -> CompiledPolicy:
    constitution = parse_dsl_policy(text)
    validate_constitution(constitution)
    payload = _policy_payload(constitution, provenance)
    return CompiledPolicy(
        version=constitution.version,
        effective_date=payload["effective_date"],
        checksum=policy_checksum(payload),
        signature=None,
        provenance=provenance,
        genes=payload["genes"],
    )


def compile_dsl_policy_file(path: Path) -> CompiledPolicy:
    return compile_dsl_policy(path.read_text(encoding="utf-8"), provenance=path.as_posix())


def explain_dsl_policy(text: str, *, provenance: str = "inline") -> dict[str, Any]:
    constitution = parse_dsl_policy(text)
    validate_constitution(constitution)
    compiled = compile_dsl_policy(text, provenance=provenance)
    return {
        "constitution": constitution.name,
        "version": constitution.version,
        "provenance": provenance,
        "rule_count": len(constitution.rules),
        "checksum": compiled.checksum,
        "rules": [
            {
                "name": rule.name,
                "decision": rule.decision,
                "conditions": [
                    {
                        "field": condition.field,
                        "operator": condition.operator,
                        "value": condition.value,
                    }
                    for condition in rule.conditions
                ],
                "because": rule.reason,
                "witness": rule.witness,
                "approval": rule.approval,
                "compiled_severity": _severity_for_rule(rule),
            }
            for rule in constitution.rules
        ],
        "safety": {
            "activated": False,
            "changes_governance_runtime": False,
            "executes_actions": False,
            "bypasses_approvals": False,
        },
    }


def _policy_payload(constitution: ChronosConstitution, provenance: str) -> dict[str, Any]:
    return {
        "version": constitution.version,
        "effective_date": str(datetime.now(UTC).date()),
        "provenance": provenance,
        "genes": [
            _rule_to_gene(constitution.name, index, rule)
            for index, rule in enumerate(constitution.rules, start=1)
        ],
    }


def _rule_to_gene(constitution_name: str, index: int, rule: ChronosRule) -> dict[str, Any]:
    conditions = [
        {
            "field": condition.field,
            "operator": condition.operator,
            "value": condition.value,
        }
        for condition in rule.conditions
    ]
    condition_text = "; ".join(
        f"{condition.field} {condition.operator} {condition.value}" for condition in rule.conditions
    )
    return {
        "id": f"DSL-{index:03d}-{rule.name}",
        "name": rule.name,
        "rule": f"WHEN {condition_text} THEN {rule.decision}: {rule.reason}",
        "severity": _severity_for_rule(rule),
        "dsl": {
            "constitution": constitution_name,
            "conditions": conditions,
            "decision": rule.decision,
            "because": rule.reason,
            "witness": rule.witness,
            "approval": rule.approval,
        },
    }


def _severity_for_rule(rule: ChronosRule) -> str:
    if rule.decision == "DENY":
        return "critical"
    if rule.decision == "REQUIRE_APPROVAL" or rule.approval == "REQUIRED":
        return "high"
    if rule.decision == "MODIFY":
        return "medium"
    return "low"
