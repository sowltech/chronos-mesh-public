from chronos_mesh.connectors.base import ReadOnlyConnector

MCPConnector = ReadOnlyConnector(
    name="mcp",
    action_type="mcp_proposal",
    target_prefix="mcp",
)
