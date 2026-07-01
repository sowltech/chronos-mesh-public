from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import Response

from chronos_mesh.api.routes import router
from chronos_mesh.core.observability import new_trace_context

app = FastAPI(
    title="CHRONOS MESH",
    description="Temporal Governance Engine for Autonomous AI Agents",
    version="0.1.0",
)


@app.middleware("http")
async def trace_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    request_id = request.headers.get("x-request-id")
    trace = new_trace_context(request_id)
    request.state.trace = trace
    response = await call_next(request)
    response.headers["x-trace-id"] = trace.trace_id
    response.headers["x-span-id"] = trace.span_id
    response.headers["x-correlation-id"] = trace.correlation_id
    response.headers["x-request-id"] = trace.request_id
    return response


app.include_router(router)
