from __future__ import annotations

import json
from pathlib import Path

import typer
from rich import print_json

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.examples import builtin_registry
from chronos_mesh.agents.governor import govern_agent_action
from chronos_mesh.certification.engine import certify_agent
from chronos_mesh.certification.models import CertificationRequest
from chronos_mesh.certification.reports import render_markdown_report
from chronos_mesh.core.approval import ApprovalStore
from chronos_mesh.core.config import ChronosConfig
from chronos_mesh.core.engine import evaluate_action
from chronos_mesh.core.models import AgentIdentity, ProposedAction
from chronos_mesh.core.witness import WitnessChain
from chronos_mesh.language.compiler import compile_dsl_policy_file, explain_dsl_policy
from chronos_mesh.language.parser import parse_dsl_policy
from chronos_mesh.language.validator import validate_constitution

app = typer.Typer(help="CHRONOS MESH temporal governance CLI.")
witness_app = typer.Typer(help="Witness chain commands.")
approval_app = typer.Typer(help="Approval commands.")
agents_app = typer.Typer(help="Dry-run governed agent commands.")
certification_app = typer.Typer(help="Agent certification scorecard commands.")
language_app = typer.Typer(help="CHRONOS governance language commands.")


@app.command()
def health() -> None:
    print_json(data={"status": "ok", "dry_run": True, "engine": "chronos_mesh"})


@app.command()
def evaluate(path: Path) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    decision = evaluate_action(
        ProposedAction(**payload["action"]),
        AgentIdentity(**payload["agent"]),
    )
    print_json(data=decision.model_dump(mode="json"))


@witness_app.command("verify")
def witness_verify() -> None:
    config = ChronosConfig.default()
    config.ensure_dirs()
    print_json(data={"valid": WitnessChain(config.witness_path).verify()})


@approval_app.command("create")
def approval_create(action_id: str, hours: int = 1) -> None:
    config = ChronosConfig.default()
    config.ensure_dirs()
    approval = ApprovalStore(config.approvals_path).create(action_id, hours=hours)
    print_json(data=approval.__dict__)


@approval_app.command("claim")
def approval_claim(approval_id: str, action_id: str) -> None:
    config = ChronosConfig.default()
    claimed = ApprovalStore(config.approvals_path).claim(approval_id, action_id)
    print_json(data={"claimed": claimed})
    if not claimed:
        raise typer.Exit(code=1)


@agents_app.command("list")
def agents_list() -> None:
    registry = builtin_registry()
    print_json(
        data={
            "agents": [
                {
                    "agent_id": agent.agent_id(),
                    "name": agent.name(),
                    "version": agent.version(),
                    "capabilities": agent.capabilities(),
                }
                for agent in registry.list()
            ]
        }
    )


@agents_app.command("health")
def agents_health() -> None:
    registry = builtin_registry()
    print_json(data={"agents": [agent.health().model_dump() for agent in registry.list()]})


@agents_app.command("propose")
def agents_propose(agent_id: str, operation: str, target: str) -> None:
    registry = builtin_registry()
    agent = registry.get(agent_id)
    if agent is None:
        raise typer.BadParameter(f"unknown agent: {agent_id}")
    request = AgentActionRequest(
        operation=operation,
        target=target,
        intent=f"Dry-run proposal for {operation} on {target}",
    )
    print_json(data=agent.propose_action(request).model_dump())


@agents_app.command("govern")
def agents_govern(agent_id: str, operation: str, target: str) -> None:
    registry = builtin_registry()
    agent = registry.get(agent_id)
    if agent is None:
        raise typer.BadParameter(f"unknown agent: {agent_id}")
    request = AgentActionRequest(
        operation=operation,
        target=target,
        intent=f"Dry-run governed proposal for {operation} on {target}",
    )
    print_json(data=govern_agent_action(agent, request).model_dump(mode="json"))


@certification_app.command("score")
def certification_score(path: Path) -> None:
    request = CertificationRequest(**json.loads(path.read_text(encoding="utf-8")))
    report = certify_agent(request)
    print_json(data=report.model_dump(mode="json"))


@certification_app.command("report")
def certification_report(path: Path) -> None:
    request = CertificationRequest(**json.loads(path.read_text(encoding="utf-8")))
    report = certify_agent(request)
    typer.echo(render_markdown_report(report))


@language_app.command("compile")
def language_compile(path: Path) -> None:
    compiled = compile_dsl_policy_file(path)
    print_json(data=compiled.__dict__)


@language_app.command("validate")
def language_validate(path: Path) -> None:
    constitution = parse_dsl_policy(path.read_text(encoding="utf-8"))
    validate_constitution(constitution)
    print_json(
        data={
            "valid": True,
            "constitution": constitution.name,
            "rule_count": len(constitution.rules),
        }
    )


@language_app.command("explain")
def language_explain(path: Path) -> None:
    explanation = explain_dsl_policy(path.read_text(encoding="utf-8"), provenance=path.as_posix())
    print_json(data=explanation)


app.add_typer(witness_app, name="witness")
app.add_typer(approval_app, name="approval")
app.add_typer(agents_app, name="agents")
app.add_typer(certification_app, name="certification")
app.add_typer(language_app, name="language")


if __name__ == "__main__":
    app()
