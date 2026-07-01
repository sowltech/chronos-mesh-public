from chronos_mesh.connectors.base import ReadOnlyConnector

GitLabConnector = ReadOnlyConnector(
    name="gitlab",
    action_type="gitlab_proposal",
    target_prefix="gitlab",
)
