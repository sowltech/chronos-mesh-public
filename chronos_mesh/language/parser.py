from __future__ import annotations

import re

from chronos_mesh.language.ast import (
    ChronosCondition,
    ChronosConstitution,
    ChronosRule,
    ConditionOperator,
    PolicyDecision,
    RequirementMode,
)
from chronos_mesh.language.errors import ChronosParseError
from chronos_mesh.language.lexer import SourceLine, lex_chronos_language

_CONSTITUTION = re.compile(r"^CONSTITUTION\s+(?P<name>[A-Za-z][A-Za-z0-9_-]*)$")
_RULE = re.compile(r"^RULE\s+(?P<name>[A-Za-z][A-Za-z0-9_-]*)$")
_WHEN = re.compile(
    r'^WHEN\s+(?P<field>[A-Za-z][A-Za-z0-9_.-]*)\s+'
    r"(?P<operator>CONTAINS|EQUALS|MATCHES)\s+"
    r'"(?P<value>[^"]*)"$'
)
_THEN = re.compile(r"^THEN\s+(?P<decision>ALLOW|DENY|REQUIRE_APPROVAL|MODIFY)$")
_BECAUSE = re.compile(r'^BECAUSE\s+"(?P<reason>[^"]+)"$')
_WITNESS = re.compile(r"^WITNESS\s+(?P<mode>REQUIRED|OPTIONAL)$")
_APPROVAL = re.compile(r"^APPROVAL\s+(?P<mode>REQUIRED|OPTIONAL)$")


def parse_dsl_policy(text: str) -> ChronosConstitution:
    lines = lex_chronos_language(text)
    if not lines:
        raise ChronosParseError("policy is empty")

    first = lines[0]
    match = _CONSTITUTION.match(first.text)
    if not match:
        raise ChronosParseError(f"line {first.number}: expected CONSTITUTION <Name>")

    rules: list[ChronosRule] = []
    current: _MutableRule | None = None
    for line in lines[1:]:
        rule_match = _RULE.match(line.text)
        if rule_match:
            if current is not None:
                rules.append(current.freeze())
            current = _MutableRule(name=rule_match.group("name"))
            continue
        if current is None:
            raise ChronosParseError(f"line {line.number}: expected RULE before {line.text!r}")
        _parse_rule_line(current, line)

    if current is not None:
        rules.append(current.freeze())
    if not rules:
        raise ChronosParseError("constitution must contain at least one RULE")
    return ChronosConstitution(name=match.group("name"), rules=rules)


def _parse_rule_line(rule: _MutableRule, line: SourceLine) -> None:
    if match := _WHEN.match(line.text):
        rule.conditions.append(
            ChronosCondition(
                field=match.group("field"),
                operator=_condition_operator(match.group("operator")),
                value=match.group("value"),
            )
        )
        return
    if match := _THEN.match(line.text):
        rule.decision = _policy_decision(match.group("decision"))
        return
    if match := _BECAUSE.match(line.text):
        rule.reason = match.group("reason")
        return
    if match := _WITNESS.match(line.text):
        rule.witness = _requirement_mode(match.group("mode"))
        return
    if match := _APPROVAL.match(line.text):
        rule.approval = _requirement_mode(match.group("mode"))
        return
    raise ChronosParseError(f"line {line.number}: unsupported syntax {line.text!r}")


def _condition_operator(value: str) -> ConditionOperator:
    if value not in {"CONTAINS", "EQUALS", "MATCHES"}:
        raise ChronosParseError(f"unsupported condition operator: {value}")
    return value  # type: ignore[return-value]


def _policy_decision(value: str) -> PolicyDecision:
    if value not in {"ALLOW", "DENY", "REQUIRE_APPROVAL", "MODIFY"}:
        raise ChronosParseError(f"unsupported decision: {value}")
    return value  # type: ignore[return-value]


def _requirement_mode(value: str) -> RequirementMode:
    if value not in {"REQUIRED", "OPTIONAL"}:
        raise ChronosParseError(f"unsupported requirement mode: {value}")
    return value  # type: ignore[return-value]


class _MutableRule:
    def __init__(self, name: str) -> None:
        self.name = name
        self.conditions: list[ChronosCondition] = []
        self.decision: PolicyDecision | None = None
        self.reason: str | None = None
        self.witness: RequirementMode | None = None
        self.approval: RequirementMode | None = None

    def freeze(self) -> ChronosRule:
        return ChronosRule(
            name=self.name,
            conditions=self.conditions,
            decision=self.decision,
            reason=self.reason,
            witness=self.witness,
            approval=self.approval,
        )
