from __future__ import annotations

from typing import Any


class CaseService:
    def __init__(self, db: Any, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def list(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT case_id, employee_id, title, status, priority, assigned_to, description, created_at, updated_at
              FROM hr_case
             ORDER BY created_at DESC, case_id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_case (
                employee_id, title, status, priority, assigned_to, description, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """,
            (
                payload.get("employee_id"),
                payload.get("title"),
                payload.get("status") or "open",
                payload.get("priority") or "medium",
                payload.get("assigned_to"),
                payload.get("description"),
            ),
        )
        self.db.commit()
        return self.get(int(cur.lastrowid)) or {"case_id": int(cur.lastrowid)}

    def get(self, case_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            """
            SELECT case_id, employee_id, title, status, priority, assigned_to, description, created_at, updated_at
              FROM hr_case
             WHERE case_id=?
            """,
            (case_id,),
        ).fetchone()
        return dict(row) if row else None

    def update(self, case_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        current = self.get(case_id) or {}
        merged = {**current, **payload}
        self.db.execute(
            """
            UPDATE hr_case
               SET employee_id=?, title=?, status=?, priority=?, assigned_to=?, description=?, updated_at=datetime('now')
             WHERE case_id=?
            """,
            (
                merged.get("employee_id"),
                merged.get("title"),
                merged.get("status"),
                merged.get("priority"),
                merged.get("assigned_to"),
                merged.get("description"),
                case_id,
            ),
        )
        self.db.commit()
        return self.get(case_id) or {"case_id": case_id}

    def delete(self, case_id: int) -> None:
        self.db.execute("DELETE FROM hr_case WHERE case_id=?", (case_id,))
        self.db.commit()
