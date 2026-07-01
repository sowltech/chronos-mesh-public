from chronos_mesh.connectors.base import ReadOnlyConnector

SlackConnector = ReadOnlyConnector(
    name="slack",
    action_type="slack_proposal",
    target_prefix="slack",
)
