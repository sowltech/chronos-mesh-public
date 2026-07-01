from chronos_mesh.agents.builtins.ci_agent import CIAgent
from chronos_mesh.agents.builtins.document_agent import DocumentAgent
from chronos_mesh.agents.builtins.filesystem_agent import FilesystemAgent
from chronos_mesh.agents.builtins.github_agent import GitHubAgent
from chronos_mesh.agents.builtins.monitor_agent import MonitorAgent
from chronos_mesh.agents.registry import AgentRegistry


def builtin_registry() -> AgentRegistry:
    registry = AgentRegistry()
    for agent in [FilesystemAgent(), GitHubAgent(), CIAgent(), DocumentAgent(), MonitorAgent()]:
        registry.register(agent)
    return registry
