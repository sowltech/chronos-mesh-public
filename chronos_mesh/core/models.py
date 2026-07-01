from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

Horizon = Literal["1_minute", "1_hour", "1_day", "1_week", "1_month", "1_year"]
ImmuneDecision = Literal["approve", "reject", "modify", "escalate"]
CivilisationDecision = Literal["approve", "reject", "modify", "delay"]
FinalDecision = Literal["allow", "deny", "require_approval", "modify"]


class AgentIdentity(BaseModel):
    agent_id: str
    name: str
    purpose: str
    trust_level: int = Field(ge=0, le=100)
    allowed_domains: list[str]
    public_key_fingerprint: str | None = None


class ProposedAction(BaseModel):
    action_id: str
    agent_id: str
    action_type: str
    target: str
    intent: str
    payload: dict[str, Any]
    risk_hint: str | None = None


class FutureProjection(BaseModel):
    horizon: Horizon
    likely_outcome: str
    risk_score: int = Field(ge=0, le=100)
    stability_delta: int = Field(ge=-100, le=100)
    compliance_delta: int = Field(ge=-100, le=100)
    reversibility: str
    notes: list[str]


class ImmuneCellVote(BaseModel):
    cell_name: str
    vote: ImmuneDecision
    reason: str
    risk_score: int = Field(ge=0, le=100)


class CivilisationVote(BaseModel):
    civilisation: str
    vote: CivilisationDecision
    reason: str
    confidence: float = Field(ge=0.0, le=1.0)


class GovernanceDecision(BaseModel):
    decision_id: str
    action_id: str
    agent_id: str
    final_decision: FinalDecision
    reality_score: int = Field(ge=0, le=100)
    entropy_delta: int = Field(ge=-100, le=100)
    trust_delta: int = Field(ge=-100, le=100)
    approval_required: bool
    reasons: list[str]
    projections: list[FutureProjection]
    immune_votes: list[ImmuneCellVote]
    civilisation_votes: list[CivilisationVote]
    witness_hash: str | None = None
    created_at: datetime


class EvaluateRequest(BaseModel):
    agent: AgentIdentity
    action: ProposedAction
