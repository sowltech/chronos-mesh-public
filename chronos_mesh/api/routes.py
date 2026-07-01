from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.examples import builtin_registry
from chronos_mesh.agents.governor import govern_agent_action
from chronos_mesh.certification.engine import certify_agent
from chronos_mesh.certification.models import CertificationReport, CertificationRequest
from chronos_mesh.constellation.consensus import run_consensus
from chronos_mesh.constellation.models import ConsensusVote, ConstellationNode
from chronos_mesh.constellation.registry import constellation_registry
from chronos_mesh.constellation.witness import CrossNodeWitnessLedger
from chronos_mesh.core.config import ChronosConfig
from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.genome import load_constitution
from chronos_mesh.core.metrics import metrics_registry
from chronos_mesh.core.models import EvaluateRequest, GovernanceDecision
from chronos_mesh.core.observatory import observatory_summary
from chronos_mesh.core.policy_engine import compile_policy
from chronos_mesh.core.witness import WitnessChain
from chronos_mesh.language.compiler import compile_dsl_policy, explain_dsl_policy
from chronos_mesh.language.errors import ChronosLanguageError
from chronos_mesh.language.parser import parse_dsl_policy
from chronos_mesh.language.validator import validate_constitution

router = APIRouter()
_agents = builtin_registry()
_cross_node_ledger = CrossNodeWitnessLedger()


class LanguageRequest(BaseModel):
    source: str
    provenance: str = "api"


@router.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "dry_run": True, "engine": "chronos_mesh"}


@router.get("/health/live")
def health_live() -> dict[str, str | bool]:
    return {"status": "live", "engine": "chronos_mesh"}


@router.get("/health/ready")
def health_ready() -> dict[str, str | bool]:
    config = ChronosConfig.default()
    config.ensure_dirs()
    return {
        "status": "ready",
        "witness_valid": WitnessChain(config.witness_path).verify(),
    }


@router.get("/health/startup")
def health_startup() -> dict[str, str | bool]:
    return {"status": "started", "dry_run": True}


@router.post("/v1/evaluate", response_model=GovernanceDecision)
def evaluate(request: EvaluateRequest) -> GovernanceDecision:
    return evaluate_action(request.action, request.agent)


@router.post("/v1/certification/score", response_model=CertificationReport)
def certification_score(request: CertificationRequest) -> CertificationReport:
    return certify_agent(request)


@router.post("/v1/language/validate")
def language_validate(request: LanguageRequest) -> dict[str, object]:
    try:
        constitution = parse_dsl_policy(request.source)
        validate_constitution(constitution)
    except ChronosLanguageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "valid": True,
        "constitution": constitution.name,
        "rule_count": len(constitution.rules),
    }


@router.post("/v1/language/compile")
def language_compile(request: LanguageRequest) -> dict[str, object]:
    try:
        compiled = compile_dsl_policy(request.source, provenance=request.provenance)
    except ChronosLanguageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "version": compiled.version,
        "effective_date": compiled.effective_date,
        "checksum": compiled.checksum,
        "signature": compiled.signature,
        "provenance": compiled.provenance,
        "genes": compiled.genes,
    }


@router.post("/v1/language/explain")
def language_explain(request: LanguageRequest) -> dict[str, object]:
    try:
        explanation = explain_dsl_policy(request.source, provenance=request.provenance)
    except ChronosLanguageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return explanation


@router.get("/v1/witness/verify")
def witness_verify() -> dict[str, bool]:
    config = ChronosConfig.default()
    config.ensure_dirs()
    return {"valid": WitnessChain(config.witness_path).verify()}


@router.get("/v1/policies/constitution")
def constitution() -> dict[str, object]:
    return load_constitution()


@router.get("/v1/policies/compiled")
def compiled_policy() -> dict[str, object]:
    config = ChronosConfig.default()
    policy_path = (
        config.constitution_path
        or config.root / "chronos_mesh/policies/default_constitution.yaml"
    )
    policy = compile_policy(policy_path)
    return {
        "version": policy.version,
        "effective_date": policy.effective_date,
        "checksum": policy.checksum,
        "signature": policy.signature,
        "provenance": policy.provenance,
        "gene_count": len(policy.genes),
    }


@router.get("/v1/observatory/summary")
def observatory() -> dict[str, object]:
    return observatory_summary()


@router.get("/metrics", response_class=PlainTextResponse)
def metrics() -> str:
    return metrics_registry.render_prometheus()


def _require_agents_enabled() -> None:
    if not ChronosConfig.default().agents_enabled:
        raise HTTPException(status_code=404, detail="agent routes disabled")


@router.post("/v1/agents/register")
def agents_register() -> dict[str, object]:
    _require_agents_enabled()
    return {"registered": False, "reason": "built-in dry-run registry is static in v0.3"}


@router.get("/v1/agents")
def agents_list() -> dict[str, object]:
    _require_agents_enabled()
    return {
        "agents": [
            {
                "agent_id": agent.agent_id(),
                "name": agent.name(),
                "version": agent.version(),
                "capabilities": agent.capabilities(),
            }
            for agent in _agents.list()
        ]
    }


@router.get("/v1/agents/{agent_id}/health")
def agent_health(agent_id: str) -> dict[str, object]:
    _require_agents_enabled()
    agent = _agents.get(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="agent not found")
    return agent.health().model_dump()


@router.post("/v1/agents/{agent_id}/propose")
def agent_propose(agent_id: str, request: AgentActionRequest) -> dict[str, object]:
    _require_agents_enabled()
    agent = _agents.get(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="agent not found")
    return {"dry_run": True, "proposed_action": agent.propose_action(request).model_dump()}


@router.post("/v1/agents/{agent_id}/govern")
def agent_govern(agent_id: str, request: AgentActionRequest) -> GovernanceDecision:
    _require_agents_enabled()
    agent = _agents.get(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="agent not found")
    return govern_agent_action(agent, request)


@router.post("/v1/federation/register")
def federation_register(node: ConstellationNode) -> dict[str, object]:
    registered = constellation_registry.register(node)
    return {"registered": True, "node": registered.model_dump()}


@router.get("/v1/federation/discover")
def federation_discover(node_id: str | None = None) -> dict[str, object]:
    if node_id:
        node = constellation_registry.discover(node_id)
        return {"node": node.model_dump() if node else None}
    return {"nodes": [node.model_dump() for node in constellation_registry.list()]}


@router.post("/v1/federation/heartbeat")
def federation_heartbeat(node_id: str) -> dict[str, object]:
    try:
        node = constellation_registry.heartbeat(node_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="node not found") from exc
    return {"node": node.model_dump()}


@router.post("/v1/federation/consensus")
def federation_consensus(votes: list[ConsensusVote]) -> dict[str, object]:
    return run_consensus(votes).model_dump()


@router.get("/v1/federation/witness")
def federation_witness() -> dict[str, object]:
    return {
        "valid": _cross_node_ledger.verify_cross_node_chain(),
        "records": [record.model_dump() for record in _cross_node_ledger.list()],
    }


@router.get("/v1/federation/status")
def federation_status() -> dict[str, object]:
    nodes = constellation_registry.list()
    return {
        "node_count": len(nodes),
        "trusted_count": sum(1 for node in nodes if node.status == "trusted"),
        "read_only_observatory": True,
    }
