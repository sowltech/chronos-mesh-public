from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

NodeStatus = Literal["pending", "trusted", "untrusted", "offline", "quarantined"]
ConsensusStrategy = Literal[
    "majority",
    "weighted_trust",
    "constitution_priority",
    "emergency_override",
]


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


class ConstellationNode(BaseModel):
    id: str
    name: str
    version: str
    trust_level: int = Field(ge=0, le=100)
    constitution: str
    status: NodeStatus = "pending"
    capabilities: list[str] = Field(default_factory=list)
    public_key_fingerprint: str | None = None
    network_location: str | None = None
    heartbeat: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class HandshakeOffer(BaseModel):
    identity: ConstellationNode
    software_version: str
    constitution_checksum: str
    policy_checksum: str
    supported_protocol_version: str
    public_signing_key: str
    witness_chain_hash: str


class HandshakeResult(BaseModel):
    trusted: bool
    reason: str
    protocol_version: str
    node_id: str


class CrossNodeWitnessRecord(BaseModel):
    node_id: str
    trace_id: str
    origin_node: str
    destination_node: str
    decision_hash: str
    timestamp: str = Field(default_factory=utc_now)
    previous_hash: str
    cross_node_hash: str


class ConsensusVote(BaseModel):
    node_id: str
    vote: Literal["allow", "deny", "abstain"]
    trust_level: int = Field(ge=0, le=100)
    constitution_priority: int = Field(default=0, ge=0, le=100)
    emergency: bool = False
    reason: str


class ConsensusResult(BaseModel):
    strategy: ConsensusStrategy
    decision: Literal["allow", "deny", "no_consensus"]
    votes_count: int
    allow_count: int
    deny_count: int
    reason: str


class TrustVector(BaseModel):
    node_id: str
    accuracy: int = Field(ge=0, le=100)
    availability: int = Field(ge=0, le=100)
    evidence_quality: int = Field(ge=0, le=100)
    policy_compliance: int = Field(ge=0, le=100)
    witness_integrity: int = Field(ge=0, le=100)
    recovery_success: int = Field(ge=0, le=100)

    def score(self) -> int:
        values = [
            self.accuracy,
            self.availability,
            self.evidence_quality,
            self.policy_compliance,
            self.witness_integrity,
            self.recovery_success,
        ]
        return round(sum(values) / len(values))


class ConstitutionDiff(BaseModel):
    added_rules: list[str]
    removed_rules: list[str]
    changed_rules: list[str]
    risk_delta: int
    compatibility_score: int = Field(ge=0, le=100)
    migration_suggestions: list[str]
