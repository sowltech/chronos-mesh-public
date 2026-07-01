from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class SQLiteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS decisions (
                    decision_id TEXT PRIMARY KEY,
                    action_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    final_decision TEXT NOT NULL,
                    reality_score INTEGER NOT NULL,
                    witness_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def list_decisions(self, limit: int = 50) -> list[dict[str, Any]]:
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                """
                SELECT decision_id, action_id, agent_id, final_decision,
                       reality_score, witness_hash, created_at
                FROM decisions
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def save_decision(
        self,
        decision_id: str,
        action_id: str,
        agent_id: str,
        final_decision: str,
        reality_score: int,
        witness_hash: str,
        created_at: str,
    ) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO decisions (
                    decision_id, action_id, agent_id, final_decision,
                    reality_score, witness_hash, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision_id,
                    action_id,
                    agent_id,
                    final_decision,
                    reality_score,
                    witness_hash,
                    created_at,
                ),
            )
