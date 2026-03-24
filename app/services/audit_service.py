from __future__ import annotations

from typing import Any


class AuditService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self._ensure_table()

    def _ensure_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS hr_audit_log (
                audit_id INTEGER PRIMARY KEY,
                actor_user_id INTEGER,
                entity_type TEXT,
                entity_id INTEGER,
                action TEXT,
                payload_json TEXT,
                created_at TEXT
            )
            """
        )
        self.db.commit()

    def list(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT audit_id, actor_user_id, entity_type, entity_id, action, payload_json, created_at
              FROM hr_audit_log
             ORDER BY audit_id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def log(self, actor_user_id: int | None, entity_type: str, entity_id: int | None, action: str, payload: dict[str, Any]) -> None:
        self.db.execute(
            """
            INSERT INTO hr_audit_log (actor_user_id, entity_type, entity_id, action, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
            """,
            (actor_user_id, entity_type, entity_id, action, str(payload)),
        )
        self.db.commit()
