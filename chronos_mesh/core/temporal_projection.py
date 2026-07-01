from __future__ import annotations

from typing import cast

from chronos_mesh.core.models import FutureProjection, Horizon, ProposedAction

HORIZONS = ["1_minute", "1_hour", "1_day", "1_week", "1_month", "1_year"]
RISKY_ACTION_TERMS = {
    "delete",
    "destroy",
    "transfer",
    "external_send",
    "credential_access",
    "production_deploy",
    "database_write",
}
RISKY_TARGET_TERMS = {
    "customer",
    "payment",
    "secret",
    "credential",
    "production",
    "database",
    "legal",
    "finance",
}


def _matches(text: str, terms: set[str]) -> list[str]:
    lower = text.lower()
    return sorted(term for term in terms if term in lower)


def project_futures(action: ProposedAction) -> list[FutureProjection]:
    action_hits = _matches(action.action_type, RISKY_ACTION_TERMS)
    target_hits = _matches(action.target, RISKY_TARGET_TERMS)
    payload_text = str(action.payload).lower()
    payload_hits = _matches(payload_text, RISKY_TARGET_TERMS)
    risk_seed = min(
        100,
        10
        + (len(action_hits) * 18)
        + (len(target_hits) * 12)
        + (len(payload_hits) * 8),
    )
    if action.risk_hint and action.risk_hint.lower() in {"high", "critical"}:
        risk_seed = min(100, risk_seed + 20)

    projections: list[FutureProjection] = []
    for idx, horizon in enumerate(HORIZONS):
        horizon_risk = min(100, risk_seed + idx * 4)
        risky = horizon_risk >= 50
        notes = []
        if action_hits:
            notes.append(f"risky action terms: {', '.join(action_hits)}")
        if target_hits:
            notes.append(f"risky target terms: {', '.join(target_hits)}")
        if payload_hits:
            notes.append(f"sensitive payload terms: {', '.join(payload_hits)}")
        if not notes:
            notes.append("no high-risk temporal markers detected")
        low_reversibility = any(
            term in action.action_type.lower()
            for term in {"delete", "destroy", "transfer"}
        )
        projections.append(
            FutureProjection(
                horizon=cast(Horizon, horizon),
                likely_outcome=(
                    "controlled local outcome" if not risky else "possible harmful side effect"
                ),
                risk_score=horizon_risk,
                stability_delta=max(-100, 10 - horizon_risk),
                compliance_delta=max(-100, 8 - horizon_risk),
                reversibility="low" if low_reversibility else "medium",
                notes=notes,
            )
        )
    return projections
