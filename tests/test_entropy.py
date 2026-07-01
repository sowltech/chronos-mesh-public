from __future__ import annotations

from chronos_mesh.core.entropy import calculate_entropy_delta
from chronos_mesh.core.models import ProposedAction


def test_entropy_increases_for_irreversible_action() -> None:
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="delete",
        target="production_database",
        intent="Delete entire production database",
        payload={},
    )
    assert calculate_entropy_delta(action) > 0
