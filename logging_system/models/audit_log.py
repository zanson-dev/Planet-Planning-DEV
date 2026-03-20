from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ensure_audit_schema(db: sqlite3.Connection):
    try:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                request_id TEXT,
                actor_user_id INTEGER,
                actor_role TEXT,
                action TEXT NOT NULL,
                entity_type TEXT,
                entity_id TEXT,
                route TEXT,
                method TEXT,
                ip_hash TEXT,
                user_agent_hash TEXT,
                before_json TEXT,
                after_json TEXT,
                diff_json TEXT,
                meta_json TEXT
            )
            """
        )
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_log(entity_type, entity_id)")
    except Exception:
        pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_audit_actor ON audit_log(actor_user_id)")
    except Exception:
        pass
    cols = {r["name"] for r in db.execute("PRAGMA table_info(audit_log)").fetchall()}
    if "created_at" not in cols:
        try:
            db.execute("ALTER TABLE audit_log ADD COLUMN created_at TEXT")
        except Exception:
            pass
    try:
        db.execute("CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_log(created_at)")
    except Exception:
        pass
    try:
        now = _utcnow_iso()
        db.execute("UPDATE audit_log SET created_at=? WHERE created_at IS NULL", (now,))
    except Exception:
        pass
    db.commit()


class AuditLogStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_audit_schema(self.db)

    def _id_column(self) -> str:
        try:
            cols = {r["name"] for r in self.db.execute("PRAGMA table_info(audit_log)").fetchall()}
        except Exception:
            cols = set()
        return "audit_id" if "audit_id" in cols else "rowid"

    def insert(
        self,
        *,
        action: str,
        actor_user_id: int | None,
        actor_role: str | None,
        request_id: str | None,
        entity_type: str | None,
        entity_id: str | None,
        route: str | None,
        method: str | None,
        ip_hash: str | None,
        user_agent_hash: str | None,
        before: dict[str, Any] | None = None,
        after: dict[str, Any] | None = None,
        diff: dict[str, Any] | None = None,
        meta: dict[str, Any] | None = None,
        created_at: str | None = None,
    ) -> int:
        created_at = created_at or _utcnow_iso()
        cur = self.db.execute(
            """
            INSERT INTO audit_log (
              created_at, request_id, actor_user_id, actor_role, action,
              entity_type, entity_id, route, method, ip_hash, user_agent_hash,
              before_json, after_json, diff_json, meta_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                request_id,
                actor_user_id,
                actor_role,
                action,
                entity_type,
                entity_id,
                route,
                method,
                ip_hash,
                user_agent_hash,
                json.dumps(before) if before is not None else None,
                json.dumps(after) if after is not None else None,
                json.dumps(diff) if diff is not None else None,
                json.dumps(meta) if meta is not None else None,
            ),
        )
        self.db.commit()
        return int(cur.lastrowid or 0)

    def list(
        self,
        *,
        limit: int = 200,
        offset: int = 0,
        actor_user_id: int | None = None,
        entity_type: str | None = None,
        entity_id: str | None = None,
        action: str | None = None,
        since_iso: str | None = None,
        until_iso: str | None = None,
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM audit_log WHERE 1=1"
        params: list[Any] = []
        if actor_user_id is not None:
            sql += " AND actor_user_id=?"
            params.append(int(actor_user_id))
        if entity_type:
            sql += " AND entity_type=?"
            params.append(str(entity_type))
        if entity_id:
            sql += " AND entity_id=?"
            params.append(str(entity_id))
        if action:
            sql += " AND action=?"
            params.append(str(action))
        if since_iso:
            sql += " AND created_at>=?"
            params.append(str(since_iso))
        if until_iso:
            sql += " AND created_at<=?"
            params.append(str(until_iso))
        id_col = self._id_column()
        if id_col == "rowid":
            sql = "SELECT rowid AS audit_id, * FROM audit_log WHERE 1=1" + sql.split("WHERE 1=1", 1)[1]
        sql += f" ORDER BY {id_col} DESC LIMIT ? OFFSET ?"
        params.extend([int(limit), int(offset)])
        rows = self.db.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get(self, audit_id: int) -> dict[str, Any] | None:
        id_col = self._id_column()
        if id_col == "rowid":
            row = self.db.execute(
                "SELECT rowid AS audit_id, * FROM audit_log WHERE rowid=?",
                (int(audit_id),),
            ).fetchone()
        else:
            row = self.db.execute("SELECT * FROM audit_log WHERE audit_id=?", (int(audit_id),)).fetchone()
        return dict(row) if row else None

    def delete_older_than(self, cutoff_iso: str) -> int:
        cur = self.db.execute("DELETE FROM audit_log WHERE created_at < ?", (str(cutoff_iso),))
        self.db.commit()
        return int(cur.rowcount or 0)
