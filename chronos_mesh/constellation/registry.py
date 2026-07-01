from __future__ import annotations

from chronos_mesh.constellation.models import ConstellationNode, utc_now


class ConstellationRegistry:
    def __init__(self) -> None:
        self._nodes: dict[str, ConstellationNode] = {}

    def register(self, node: ConstellationNode) -> ConstellationNode:
        if node.id in self._nodes:
            raise ValueError(f"node already registered: {node.id}")
        self._nodes[node.id] = node
        return node

    def unregister(self, node_id: str) -> bool:
        return self._nodes.pop(node_id, None) is not None

    def heartbeat(self, node_id: str) -> ConstellationNode:
        if node_id not in self._nodes:
            raise KeyError(node_id)
        node = self._nodes[node_id].model_copy(update={"heartbeat": utc_now()})
        self._nodes[node_id] = node
        return node

    def discover(self, node_id: str) -> ConstellationNode | None:
        return self._nodes.get(node_id)

    def list(self) -> list[ConstellationNode]:
        return sorted(self._nodes.values(), key=lambda node: node.id)

    def clear(self) -> None:
        self._nodes.clear()


constellation_registry = ConstellationRegistry()
