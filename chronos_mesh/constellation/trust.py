from __future__ import annotations

from chronos_mesh.constellation.models import TrustVector


def calculate_network_trust(vector: TrustVector) -> int:
    return vector.score()


def recalculate_trust(vectors: list[TrustVector]) -> dict[str, int]:
    return {vector.node_id: calculate_network_trust(vector) for vector in vectors}
