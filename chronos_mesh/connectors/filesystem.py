from chronos_mesh.connectors.base import ReadOnlyConnector

FilesystemConnector = ReadOnlyConnector(
    name="filesystem",
    action_type="filesystem_proposal",
    target_prefix="filesystem",
)
