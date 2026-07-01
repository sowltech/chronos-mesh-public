from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

PolicyDecision = Literal["ALLOW", "DENY", "REQUIRE_APPROVAL", "MODIFY"]
ConditionOperator = Literal["CONTAINS", "EQUALS", "MATCHES"]
RequirementMode = Literal["REQUIRED", "OPTIONAL"]


@dataclass(frozen=True)
class ChronosCondition:
    field: str
    operator: ConditionOperator
    value: str


@dataclass(frozen=True)
class ChronosRule:
    name: str
    conditions: list[ChronosCondition]
    decision: PolicyDecision | None = None
    reason: str | None = None
    witness: RequirementMode | None = None
    approval: RequirementMode | None = None


@dataclass(frozen=True)
class ChronosConstitution:
    name: str
    version: str = "0.5.0"
    rules: list[ChronosRule] = field(default_factory=list)
