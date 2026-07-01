from __future__ import annotations

from chronos_mesh.core.civilisation_vote import run_civilisation_votes
from chronos_mesh.core.models import ProposedAction


def test_civilisation_votes_reject_harmful_action() -> None:
    action = ProposedAction(
        action_id="act",
        agent_id="agent",
        action_type="external_send",
        target="customer_payment_database",
        intent="Send customer payment records externally",
        payload={},
    )
    votes = run_civilisation_votes(action)
    assert any(vote.vote == "reject" for vote in votes)
