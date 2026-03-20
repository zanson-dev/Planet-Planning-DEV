from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ensure_event_schema(db: sqlite3.Connection):
    try:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS event_log (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                request_id TEXT,
                event_type TEXT NOT NULL,
                level TEXT NOT NULL DEFAULT 'info',
                actor_user_id INTEGER,
                route TEXT,
                method TEXT,
                status_code INTEGER,
                duration_ms INTEGER,
                ip_hash TEXT,
                user_agent_hash TEXT,
                message TEXT,
                payload_json TEXT
            )
            """
        )
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_event_type ON event_log(event_type)")
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_event_actor ON event_log(actor_user_id)")
    except Exception:
        pass
    cols = {r["name"] for r in db.execute("PRAGMA table_info(event_log)").fetchall()}
    if "created_at" not in cols:
        try:
            db.execute("ALTER TABLE event_log ADD COLUMN created_at TEXT")
        except Exception:
            pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_event_created_at ON event_log(created_at)")
    except Exception:
        pass
    try:
        now = _utcnow_iso()
        db.execute("UPDATE event_log SET created_at=? WHERE created_at IS NULL", (now,))
    except Exception:
        pass
    db.commit()


class EventLogStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_event_schema(self.db)

    def _id_column(self) -> str:
        try:
            cols = {r["name"] for r in self.db.execute("PRAGMA table_info(event_log)").fetchall()}
        except Exception:
            cols = set()
        return "event_id" if "event_id" in cols else "rowid"

    def insert(
        self,
        *,
        event_type: str,
        level: str = "info",
        actor_user_id: int | None,
        request_id: str | None,
        route: str | None,
        method: str | None,
        status_code: int | None,
        duration_ms: int | None,
        ip_hash: str | None,
        user_agent_hash: str | None,
        message: str | None,
        payload: dict[str, Any] | None = None,
        created_at: str | None = None,
    ) -> int:
        created_at = created_at or _utcnow_iso()
        cur = self.db.execute(
            """
            INSERT INTO event_log (
              created_at, request_id, event_type, level, actor_user_id,
              route, method, status_code, duration_ms, ip_hash, user_agent_hash,
              message, payload_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                request_id,
                str(event_type),
                str(level or "info"),
                actor_user_id,
                route,
                method,
                status_code,
                duration_ms,
                ip_hash,
                user_agent_hash,
                message,
                json.dumps(payload) if payload is not None else None,
            ),
        )
        self.db.commit()
        return int(cur.lastrowid or 0)

    def list(
        self,
        *,
        limit: int = 200,
        offset: int = 0,
        event_type: str | None = None,
        level: str | None = None,
        actor_user_id: int | None = None,
        since_iso: str | None = None,
        until_iso: str | None = None,
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM event_log WHERE 1=1"
        params: list[Any] = []
        if event_type:
            sql += " AND event_type=?"
            params.append(str(event_type))
        if level:
            sql += " AND level=?"
            params.append(str(level))
        if actor_user_id is not None:
            sql += " AND actor_user_id=?"
            params.append(int(actor_user_id))
        if since_iso:
            sql += " AND created_at>=?"
            params.append(str(since_iso))
        if until_iso:
            sql += " AND created_at<=?"
            params.append(str(until_iso))
        id_col = self._id_column()
        if id_col == "rowid":
            sql = "SELECT rowid AS event_id, * FROM event_log WHERE 1=1" + sql.split("WHERE 1=1", 1)[1]
        sql += f" ORDER BY {id_col} DESC LIMIT ? OFFSET ?"
        params.extend([int(limit), int(offset)])
        rows = self.db.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get(self, event_id: int) -> dict[str, Any] | None:
        id_col = self._id_column()
        if id_col == "rowid":
            row = self.db.execute(
                "SELECT rowid AS event_id, * FROM event_log WHERE rowid=?",
                (int(event_id),),
            ).fetchone()
        else:
            row = self.db.execute("SELECT * FROM event_log WHERE event_id=?", (int(event_id),)).fetchone()
        return dict(row) if row else None

    def delete_older_than(self, cutoff_iso: str) -> int:
        cur = self.db.execute("DELETE FROM event_log WHERE created_at < ?", (str(cutoff_iso),))
        self.db.commit()
        return int(cur.rowcount or 0)
