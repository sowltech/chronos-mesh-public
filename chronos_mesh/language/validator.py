from __future__ import annotations

from chronos_mesh.language.ast import ChronosConstitution, ChronosRule
from chronos_mesh.language.errors import ChronosValidationError


def validate_constitution(constitution: ChronosConstitution) -> list[str]:
    errors: list[str] = []
    seen_names: set[str] = set()
    if not constitution.name:
        errors.append("constitution name is required")
    for rule in constitution.rules:
        errors.extend(_validate_rule(rule, seen_names))
    if errors:
        raise ChronosValidationError("; ".join(errors))
    return []


def _validate_rule(rule: ChronosRule, seen_names: set[str]) -> list[str]:
    errors: list[str] = []
    if rule.name in seen_names:
        errors.append(f"duplicate rule name: {rule.name}")
    seen_names.add(rule.name)
    if not rule.conditions:
        errors.append(f"rule {rule.name} missing WHEN")
    if rule.decision is None:
        errors.append(f"rule {rule.name} missing THEN")
    if rule.reason is None:
        errors.append(f"rule {rule.name} missing BECAUSE")
    if rule.witness is None:
        errors.append(f"rule {rule.name} missing WITNESS")
    if rule.approval is None:
        errors.append(f"rule {rule.name} missing APPROVAL")
    return errors
