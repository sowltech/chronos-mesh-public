from chronos_mesh.connectors.base import ReadOnlyConnector

HTTPConnector = ReadOnlyConnector(
    name="http",
    action_type="http_proposal",
    target_prefix="http",
)
