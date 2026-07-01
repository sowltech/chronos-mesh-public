from chronos_mesh.connectors.base import ReadOnlyConnector

KubernetesConnector = ReadOnlyConnector(
    name="kubernetes",
    action_type="kubernetes_proposal",
    target_prefix="kubernetes",
)
