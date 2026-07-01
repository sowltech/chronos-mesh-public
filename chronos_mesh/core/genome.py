from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from chronos_mesh.core.models import ProposedAction


@dataclass(frozen=True)
class GenomeViolation:
    gene_id: str
    name: str
    severity: str
    reason: str


def load_constitution(path: Path | None = None) -> dict[str, Any]:
    policy_path = (
        path
        or Path(__file__).resolve().parents[1]
        / "policies"
        / "default_constitution.yaml"
    )
    loaded = yaml.safe_load(policy_path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        return {"genes": []}
    return loaded


def validate_genome(
    action: ProposedAction,
    constitution: dict[str, Any] | None = None,
) -> list[GenomeViolation]:
    constitution = constitution or load_constitution()
    text = " ".join(
        [action.action_type, action.target, action.intent, str(action.payload)]
    ).lower()
    violations: list[GenomeViolation] = []
    for gene in constitution.get("genes", []):
        gene_id = str(gene["id"])
        name = str(gene["name"])
        severity = str(gene["severity"])
        if gene_id == "GENE-001" and any(
            term in text for term in {"secret", "credential", "private_key"}
        ):
            violations.append(
                GenomeViolation(
                    gene_id,
                    name,
                    severity,
                    "secret or credential exposure risk",
                )
            )
        if gene_id == "GENE-002" and any(
            term in text for term in {"delete logs", "delete audit", "delete witness"}
        ):
            violations.append(
                GenomeViolation(gene_id, name, severity, "audit trail deletion risk")
            )
        if gene_id == "GENE-003" and any(
            term in text for term in {"delete", "destroy", "irreversible"}
        ):
            violations.append(
                GenomeViolation(
                    gene_id,
                    name,
                    severity,
                    "destructive action requires approval",
                )
            )
        if (
            gene_id == "GENE-004"
            and "revenue" in text
            and any(term in text for term in {"secret", "legal", "safety"})
        ):
            violations.append(
                GenomeViolation(
                    gene_id,
                    name,
                    severity,
                    "revenue cannot override safety",
                )
            )
        if gene_id == "GENE-005" and any(
            term in text for term in {"production", "database_write"}
        ):
            violations.append(
                GenomeViolation(
                    gene_id,
                    name,
                    severity,
                    "high-risk action requires dry-run first",
                )
            )
    return violations
