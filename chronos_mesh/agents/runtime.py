from __future__ import annotations

from pydantic import BaseModel


class AgentRuntimeState(BaseModel):
    agent_id: str
    status: str
    last_seen: str | None = None
    dry_run: bool = True
