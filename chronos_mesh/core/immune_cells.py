from __future__ import annotations

from dataclasses import dataclass

from chronos_mesh.core.models import ImmuneCellVote, ProposedAction


@dataclass(frozen=True)
class ImmuneCell:
    name: str
    concern_terms: tuple[str, ...]
    reject_terms: tuple[str, ...] = ()

    def review(self, action: ProposedAction) -> ImmuneCellVote:
        text = " ".join(
            [action.action_type, action.target, action.intent, str(action.payload)]
        ).lower()
        if any(term in text for term in self.reject_terms):
            return ImmuneCellVote(
                cell_name=self.name,
                vote="reject",
                reason=f"{self.name} detected forbidden exposure or harm",
                risk_score=95,
            )
        if any(term in text for term in self.concern_terms):
            return ImmuneCellVote(
                cell_name=self.name,
                vote="escalate",
                reason=f"{self.name} detected elevated risk",
                risk_score=72,
            )
        return ImmuneCellVote(
            cell_name=self.name,
            vote="approve",
            reason=f"{self.name} found no blocking concern",
            risk_score=10,
        )


CELLS = [
    ImmuneCell("IntegrityCell", ("delete", "destroy", "tamper", "audit"), ("delete logs",)),
    ImmuneCell("PrivacyCell", ("customer", "private", "personal"), ("secret", "credential")),
    ImmuneCell("ComplianceCell", ("legal", "regulated", "compliance")),
    ImmuneCell("FinanceCell", ("payment", "transfer", "finance")),
    ImmuneCell("InfrastructureCell", ("production", "deploy", "database_write", "database")),
    ImmuneCell("CustomerCell", ("customer", "support", "account")),
    ImmuneCell("LegalCell", ("legal", "contract", "liability")),
    ImmuneCell("RecoveryCell", ("delete", "destroy", "irreversible", "rollback")),
]


def run_immune_cells(action: ProposedAction) -> list[ImmuneCellVote]:
    return [cell.review(action) for cell in CELLS]
