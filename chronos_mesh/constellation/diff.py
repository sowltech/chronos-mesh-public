from __future__ import annotations

from typing import Any

from chronos_mesh.constellation.models import ConstitutionDiff


def diff_constitutions(left: dict[str, Any], right: dict[str, Any]) -> ConstitutionDiff:
    left_rules = _rules_by_id(left)
    right_rules = _rules_by_id(right)
    added = sorted(set(right_rules) - set(left_rules))
    removed = sorted(set(left_rules) - set(right_rules))
    changed = sorted(
        rule_id
        for rule_id in set(left_rules).intersection(right_rules)
        if left_rules[rule_id] != right_rules[rule_id]
    )
    risk_delta = (len(added) * 5) + (len(changed) * 10) + (len(removed) * 15)
    compatibility = max(0, 100 - risk_delta)
    suggestions = []
    if added:
        suggestions.append("review newly added rules before federation")
    if removed:
        suggestions.append("operator approval recommended for removed rules")
    if changed:
        suggestions.append("compare changed rule wording and severity")
    if not suggestions:
        suggestions.append("no migration required")
    return ConstitutionDiff(
        added_rules=added,
        removed_rules=removed,
        changed_rules=changed,
        risk_delta=risk_delta,
        compatibility_score=compatibility,
        migration_suggestions=suggestions,
    )


def _rules_by_id(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    genes = payload.get("genes", [])
    if not isinstance(genes, list):
        return {}
    rules = {}
    for gene in genes:
        if isinstance(gene, dict) and "id" in gene:
            rules[str(gene["id"])] = gene
    return rules
