from __future__ import annotations

from chronos_mesh.core.config import ChronosConfig
from chronos_mesh.core.events import event_bus
from chronos_mesh.core.metrics import metrics_registry
from chronos_mesh.core.witness import WitnessChain
from chronos_mesh.storage.sqlite_store import SQLiteStore


def observatory_summary(config: ChronosConfig | None = None) -> dict[str, object]:
    config = config or ChronosConfig.default()
    config.ensure_dirs()
    witness = WitnessChain(config.witness_path)
    decisions = SQLiteStore(config.sqlite_path).list_decisions(limit=25)
    events = [
        {
            "event_type": event.event_type,
            "timestamp": event.timestamp,
            "payload": event.payload,
        }
        for event in event_bus.recent(limit=25)
    ]
    return {
        "read_only": True,
        "tenant_id": config.tenant_id,
        "environment": config.environment,
        "witness_valid": witness.verify(),
        "recent_decisions": decisions,
        "recent_events": events,
        "metrics": {
            "decision_count": metrics_registry.decision_count,
            "allow_count": metrics_registry.allow_count,
            "deny_count": metrics_registry.deny_count,
            "approval_count": metrics_registry.approval_count,
            "policy_violations": metrics_registry.policy_violations,
        },
    }
