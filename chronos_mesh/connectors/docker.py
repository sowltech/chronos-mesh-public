from chronos_mesh.connectors.base import ReadOnlyConnector

DockerConnector = ReadOnlyConnector(
    name="docker",
    action_type="docker_proposal",
    target_prefix="docker",
)
