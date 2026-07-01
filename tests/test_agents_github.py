from __future__ import annotations

from chronos_mesh.agents.base import AgentActionRequest
from chronos_mesh.agents.builtins.github_agent import GitHubAgent


def test_github_tag_release_requires_governance() -> None:
    action = GitHubAgent().propose_action(
        AgentActionRequest(
            operation="tag_release",
            target="v0.3.0",
            intent="Tag release in dry-run proposal",
        )
    )
    assert action.risk_hint == "high"
    assert action.action_type == "github_tag_release"
