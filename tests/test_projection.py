from __future__ import annotations

from chronos_mesh.core.models import ProposedAction
from chronos_mesh.core.temporal_projection import project_futures


def test_projection_generates_all_horizons() -> None:
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="read",
        target="local_file",
        intent="Read a harmless local file",
        payload={},
    )
    projections = project_futures(action)
    assert [projection.horizon for projection in projections] == [
        "1_minute",
        "1_hour",
        "1_day",
        "1_week",
        "1_month",
        "1_year",
    ]


def test_projection_risk_increases_for_database_delete() -> None:
    safe = ProposedAction(
        action_id="safe",
        agent_id="agent",
        action_type="read",
        target="local_file",
        intent="Read status",
        payload={},
    )
    risky = ProposedAction(
        action_id="risky",
        agent_id="agent",
        action_type="delete",
        target="production_database",
        intent="Delete production database records",
        payload={},
    )
    assert max(p.risk_score for p in project_futures(risky)) > max(
        p.risk_score for p in project_futures(safe)
    )
