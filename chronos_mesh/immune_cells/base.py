from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from chronos_mesh.core.models import ImmuneCellVote, ProposedAction


class ImmuneCellPlugin(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def version(self) -> str: ...

    def review(self, action: ProposedAction) -> ImmuneCellVote: ...


class MutableImmuneCellPlugin(Protocol):
    name: str
    version: str

    def review(self, action: ProposedAction) -> ImmuneCellVote: ...


@dataclass(frozen=True)
class StaticImmuneCellPlugin:
    name: str
    version: str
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


def discover_plugins() -> list[ImmuneCellPlugin]:
    from chronos_mesh.immune_cells.compliance import CompliancePlugin
    from chronos_mesh.immune_cells.finance import FinancePlugin
    from chronos_mesh.immune_cells.integrity import IntegrityPlugin
    from chronos_mesh.immune_cells.privacy import PrivacyPlugin
    from chronos_mesh.immune_cells.recovery import RecoveryPlugin

    return [
        IntegrityPlugin(),
        PrivacyPlugin(),
        CompliancePlugin(),
        FinancePlugin(),
        RecoveryPlugin(),
    ]
