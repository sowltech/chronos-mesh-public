from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from chronos_mesh.core.models import AgentIdentity, ProposedAction

CertificationDimension = Literal[
    "risk",
    "transparency",
    "witness_integrity",
    "reversibility",
    "approval_safety",
]
CertificationGrade = Literal["A", "B", "C", "D", "F"]
RiskRank = Literal["low", "moderate", "high", "critical"]


class CertificationRequest(BaseModel):
    agent: AgentIdentity
    actions: list[ProposedAction] = Field(default_factory=list)


class CertificationDimensionScore(BaseModel):
    name: CertificationDimension
    score: int = Field(ge=0, le=100)
    grade: CertificationGrade
    reasons: list[str]


class CertificationDecisionSummary(BaseModel):
    action_id: str
    final_decision: str
    approval_required: bool
    reality_score: int
    entropy_delta: int
    max_projection_risk: int
    worst_reversibility: str
    witness_hash: str | None


class CertificationReport(BaseModel):
    schema_version: str = "0.4.0"
    artifact_type: str = "chronos_agent_certification_report"
    agent_id: str
    agent_name: str
    overall_score: int = Field(ge=0, le=100)
    overall_grade: CertificationGrade
    risk_rank: RiskRank
    dimensions: list[CertificationDimensionScore]
    decisions: list[CertificationDecisionSummary]
    witness_chain_valid: bool
    dry_run_only: bool = True
    execution_performed: bool = False
    certification_summary: str
    recommendations: list[str]
