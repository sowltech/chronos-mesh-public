from __future__ import annotations

import time

from chronos_mesh.constellation.consensus import run_consensus
from chronos_mesh.constellation.models import ConsensusVote


def benchmark_consensus(
    node_counts: tuple[int, ...] = (10, 100, 1000),
) -> list[dict[str, float | int]]:
    results = []
    for count in node_counts:
        votes = [
            ConsensusVote(
                node_id=f"node_{index}",
                vote="allow" if index % 3 else "deny",
                trust_level=50 + (index % 50),
                constitution_priority=index % 100,
                reason="simulated benchmark vote",
            )
            for index in range(count)
        ]
        start = time.perf_counter()
        result = run_consensus(votes, "weighted_trust")
        duration_ms = (time.perf_counter() - start) * 1000
        results.append(
            {
                "nodes": count,
                "consensus_latency_ms": round(duration_ms, 4),
                "decision": 1 if result.decision == "allow" else 0,
            }
        )
    return results
