from chronos_mesh.connectors.base import ReadOnlyConnector

AIAgentConnector = ReadOnlyConnector(
    name="ai_agents",
    action_type="agent_proposal",
    target_prefix="agent",
)
