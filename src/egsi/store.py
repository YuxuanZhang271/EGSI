"""Small SQLite event/state store, intentionally independent of CRF runtime."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from .models import UnifiedSurgicalState, jsonable


class SQLiteEventStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_timestamp
                    ON events(timestamp);
                CREATE TABLE IF NOT EXISTS current_state (
                    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
                    updated_at TEXT NOT NULL,
                    state_json TEXT NOT NULL
                );
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10.0)
        connection.row_factory = sqlite3.Row
        return connection

    def append(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        source: str = "egsi",
        timestamp: datetime | None = None,
        event_id: str | None = None,
    ) -> str:
        stamp = timestamp or datetime.now(timezone.utc)
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("event timestamp must include a timezone")
        identifier = event_id or str(uuid4())
        with self._connect() as connection:
            connection.execute(
                """INSERT OR IGNORE INTO events
                   (event_id, event_type, source, timestamp, payload_json)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    identifier,
                    event_type,
                    source,
                    stamp.astimezone(timezone.utc).isoformat(),
                    json.dumps(jsonable(payload), ensure_ascii=False, allow_nan=False),
                ),
            )
        return identifier

    def list_events(
        self, *, limit: int = 100, since: datetime | None = None
    ) -> list[dict[str, Any]]:
        if not 1 <= limit <= 5000:
            raise ValueError("limit must be between 1 and 5000")
        query = "SELECT * FROM events"
        args: list[Any] = []
        if since is not None:
            query += " WHERE timestamp >= ?"
            args.append(since.astimezone(timezone.utc).isoformat())
        query += " ORDER BY timestamp DESC LIMIT ?"
        args.append(limit)
        with self._connect() as connection:
            rows = connection.execute(query, args).fetchall()
        result = []
        for row in reversed(rows):
            result.append(
                {
                    "event_id": row["event_id"],
                    "type": row["event_type"],
                    "source": row["source"],
                    "timestamp": row["timestamp"],
                    "data": json.loads(row["payload_json"]),
                }
            )
        return result

    def save_state(self, state: UnifiedSurgicalState) -> None:
        state_json = json.dumps(state.model_dump(mode="json"), ensure_ascii=False)
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO current_state(singleton, updated_at, state_json)
                   VALUES (1, ?, ?)
                   ON CONFLICT(singleton) DO UPDATE SET
                     updated_at=excluded.updated_at, state_json=excluded.state_json""",
                (state.updated_at.astimezone(timezone.utc).isoformat(), state_json),
            )

    def load_state(self) -> UnifiedSurgicalState:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT state_json FROM current_state WHERE singleton=1"
            ).fetchone()
        if row is None:
            return UnifiedSurgicalState()
        return UnifiedSurgicalState.model_validate_json(row["state_json"])

