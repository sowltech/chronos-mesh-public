from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

EVENT_TYPES = {
    "ActionSubmitted",
    "ProjectionCompleted",
    "EntropyCalculated",
    "ImmuneReviewFinished",
    "PolicyViolationDetected",
    "DecisionCreated",
    "ApprovalRequested",
    "WitnessWritten",
}


@dataclass(frozen=True)
class ChronosEvent:
    event_type: str
    payload: dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class EventBus:
    def __init__(self) -> None:
        self._events: list[ChronosEvent] = []

    def publish(self, event_type: str, payload: dict[str, Any]) -> ChronosEvent:
        if event_type not in EVENT_TYPES:
            raise ValueError(f"unknown event type: {event_type}")
        event = ChronosEvent(event_type=event_type, payload=payload)
        self._events.append(event)
        return event

    def recent(self, limit: int = 50) -> list[ChronosEvent]:
        return self._events[-limit:]

    def clear(self) -> None:
        self._events.clear()


event_bus = EventBus()
