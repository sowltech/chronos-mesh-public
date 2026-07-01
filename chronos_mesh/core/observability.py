from __future__ import annotations

import json
import logging
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str
    correlation_id: str
    request_id: str


def new_trace_context(request_id: str | None = None) -> TraceContext:
    return TraceContext(
        trace_id=uuid.uuid4().hex,
        span_id=uuid.uuid4().hex[:16],
        correlation_id=uuid.uuid4().hex,
        request_id=request_id or uuid.uuid4().hex,
    )


def configure_json_logging(level: str = "INFO") -> None:
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO), force=True)


def log_json(event: str, **fields: Any) -> None:
    record = {"event": event, **fields}
    logging.getLogger("chronos_mesh").info(json.dumps(record, sort_keys=True, default=str))


@contextmanager
def timed_span(name: str, trace: TraceContext | None = None) -> Iterator[dict[str, Any]]:
    start = time.perf_counter()
    payload: dict[str, Any] = {
        "span_name": name,
        "trace_id": trace.trace_id if trace else None,
        "span_id": trace.span_id if trace else None,
    }
    try:
        yield payload
    finally:
        payload["duration_ms"] = round((time.perf_counter() - start) * 1000, 3)
