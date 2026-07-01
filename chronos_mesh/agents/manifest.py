from __future__ import annotations

from pydantic import BaseModel, Field


class AgentManifest(BaseModel):
    agent_id: str
    name: str
    version: str
    capabilities: list[str] = Field(default_factory=list)
    dry_run_only: bool = True
