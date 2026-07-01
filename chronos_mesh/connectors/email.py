from chronos_mesh.connectors.base import ReadOnlyConnector

EmailConnector = ReadOnlyConnector(
    name="email",
    action_type="email_proposal",
    target_prefix="email",
)
