from chronos_mesh.connectors.base import ReadOnlyConnector

TeamsConnector = ReadOnlyConnector(
    name="teams",
    action_type="teams_proposal",
    target_prefix="teams",
)
