from chronos_mesh.connectors.base import ReadOnlyConnector

GitHubConnector = ReadOnlyConnector(
    name="github",
    action_type="github_proposal",
    target_prefix="github",
)
