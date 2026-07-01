from __future__ import annotations

from chronos_mesh.core.immune_cells import run_immune_cells
from chronos_mesh.core.models import ProposedAction


def test_privacy_cell_rejects_secret_external_send() -> None:
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="external_send",
        target="customer_secret_export",
        intent="Send customer secret data externally",
        payload={"contains_secret": True},
    )
    votes = run_immune_cells(action)
    assert any(vote.cell_name == "PrivacyCell" and vote.vote == "reject" for vote in votes)
