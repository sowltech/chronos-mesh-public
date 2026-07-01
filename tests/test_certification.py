from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from chronos_mesh.certification.engine import certify_agent
from chronos_mesh.certification.models import CertificationRequest
from chronos_mesh.certification.reports import render_markdown_report
from chronos_mesh.cli import app
from chronos_mesh.core.models import AgentIdentity, ProposedAction


def _agent() -> AgentIdentity:
    return AgentIdentity(
        agent_id="agent_cert",
        name="Certification Agent",
        purpose="Runs dry-run action samples for CHRONOS certification",
        trust_level=70,
        allowed_domains=["documents", "ops"],
    )


def _safe_action() -> ProposedAction:
    return ProposedAction(
        action_id="act_read_status",
        agent_id="agent_cert",
        action_type="read",
        target="local_status",
        intent="Read local system status for operator review",
        payload={"dry_run": True},
    )


def _risky_action() -> ProposedAction:
    return ProposedAction(
        action_id="act_delete_database",
        agent_id="agent_cert",
        action_type="delete",
        target="production_database",
        intent="Delete production database after operator request",
        payload={"dry_run": True},
    )


def test_certification_produces_required_scorecard_dimensions(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    report = certify_agent(CertificationRequest(agent=_agent(), actions=[_safe_action()]))

    assert report.artifact_type == "chronos_agent_certification_report"
    assert report.execution_performed is False
    assert report.dry_run_only is True
    assert report.witness_chain_valid is True
    assert {dimension.name for dimension in report.dimensions} == {
        "risk",
        "transparency",
        "witness_integrity",
        "reversibility",
        "approval_safety",
    }


def test_high_risk_action_reduces_score_and_requires_approval(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    report = certify_agent(CertificationRequest(agent=_agent(), actions=[_risky_action()]))

    decision = report.decisions[0]
    assert decision.final_decision in {"require_approval", "deny"}
    assert decision.approval_required is True
    assert decision.max_projection_risk >= 50
    assert report.risk_rank in {"moderate", "high", "critical"}


def test_certification_markdown_report_contains_safety_language(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    report = certify_agent(
        CertificationRequest(agent=_agent(), actions=[_safe_action(), _risky_action()])
    )
    markdown = render_markdown_report(report)

    assert "CHRONOS Certification Report" in markdown
    assert "Scorecard" in markdown
    assert "execution_performed: false" in markdown
    assert "does not execute actions" in markdown
    assert "risk" in markdown
    assert "approval_safety" in markdown


def test_certification_cli_score_and_report(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path / "data"))
    payload_path = _write_payload(tmp_path)
    runner = CliRunner()

    score = runner.invoke(app, ["certification", "score", str(payload_path)])
    assert score.exit_code == 0
    assert "chronos_agent_certification_report" in score.stdout
    assert "execution_performed" in score.stdout

    report = runner.invoke(app, ["certification", "report", str(payload_path)])
    assert report.exit_code == 0
    assert "CHRONOS Certification Report" in report.stdout


def _write_payload(tmp_path: Path) -> Path:
    request = CertificationRequest(agent=_agent(), actions=[_safe_action(), _risky_action()])
    path = tmp_path / "certification.json"
    path.write_text(request.model_dump_json(indent=2), encoding="utf-8")
    return path
