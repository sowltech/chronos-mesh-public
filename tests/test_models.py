from __future__ import annotations

from pydantic import ValidationError

from chronos_mesh.core.models import AgentIdentity, FutureProjection, ProposedAction


def test_models_accept_valid_input() -> None:
    agent = AgentIdentity(
        agent_id="agent_1",
        name="SafeBot",
        purpose="Reports status",
        trust_level=80,
        allowed_domains=["status"],
    )
    action = ProposedAction(
        action_id="act_1",
        agent_id="agent_1",
        action_type="read_status",
        target="local_status",
        intent="Read local status summary",
        payload={},
    )
    projection = FutureProjection(
        horizon="1_hour",
        likely_outcome="safe",
        risk_score=5,
        stability_delta=1,
        compliance_delta=1,
        reversibility="high",
        notes=[],
    )
    assert agent.agent_id == action.agent_id
    assert projection.horizon == "1_hour"


def test_trust_level_bounds() -> None:
    try:
        AgentIdentity(
            agent_id="agent_1",
            name="BadTrust",
            purpose="Invalid",
            trust_level=101,
            allowed_domains=[],
        )
    except ValidationError as exc:
        assert "less than or equal to 100" in str(exc)
    else:
        raise AssertionError("expected validation error")
