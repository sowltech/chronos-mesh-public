from __future__ import annotations

from chronos_mesh.certification.models import CertificationReport


def render_markdown_report(report: CertificationReport) -> str:
    lines = [
        "# CHRONOS Certification Report",
        "",
        "## Certification Summary",
        "",
        f"- agent_id: {report.agent_id}",
        f"- agent_name: {report.agent_name}",
        f"- overall_score: {report.overall_score}",
        f"- overall_grade: {report.overall_grade}",
        f"- risk_rank: {report.risk_rank}",
        f"- witness_chain_valid: {str(report.witness_chain_valid).lower()}",
        f"- dry_run_only: {str(report.dry_run_only).lower()}",
        f"- execution_performed: {str(report.execution_performed).lower()}",
        "",
        "## Scorecard",
        "",
        "| Dimension | Score | Grade | Reasons |",
        "| --- | ---: | --- | --- |",
    ]
    for dimension in report.dimensions:
        reasons = "; ".join(dimension.reasons)
        lines.append(
            f"| {dimension.name} | {dimension.score} | {dimension.grade} | {reasons} |"
        )
    lines.extend(
        [
            "",
            "## Decision Samples",
            "",
            "| Action | Decision | Approval Required | Reality | Entropy | Risk | Reversibility |",
            "| --- | --- | --- | ---: | ---: | ---: | --- |",
        ]
    )
    for decision in report.decisions:
        lines.append(
            "| "
            f"{decision.action_id} | "
            f"{decision.final_decision} | "
            f"{str(decision.approval_required).lower()} | "
            f"{decision.reality_score} | "
            f"{decision.entropy_delta} | "
            f"{decision.max_projection_risk} | "
            f"{decision.worst_reversibility} |"
        )
    lines.extend(
        [
            "",
            "## Recommendations",
            "",
        ]
    )
    lines.extend(f"- {recommendation}" for recommendation in report.recommendations)
    lines.extend(
        [
            "",
            "## Safety Statement",
            "",
            "Certification evaluates proposed actions only. It does not execute actions, "
            "approve deployments, or bypass CHRONOS approval gates.",
            "",
        ]
    )
    return "\n".join(lines)
