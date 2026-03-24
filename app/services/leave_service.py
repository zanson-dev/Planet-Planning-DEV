from __future__ import annotations

from typing import Any


class LeaveService:
    def __init__(self, db: Any, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def list(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT leave_id, employee_id, start_date, end_date, leave_type, status, reason, created_at, updated_at
              FROM hr_leave_request
             ORDER BY start_date DESC, leave_id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_leave_request (
                employee_id, start_date, end_date, leave_type, status, reason, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """,
            (
                payload.get("employee_id"),
                payload.get("start_date"),
                payload.get("end_date"),
                payload.get("leave_type"),
                payload.get("status") or "pending",
                payload.get("reason"),
            ),
        )
        self.db.commit()
        return self.get(int(cur.lastrowid)) or {"leave_id": int(cur.lastrowid)}

    def get(self, leave_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            """
            SELECT leave_id, employee_id, start_date, end_date, leave_type, status, reason, created_at, updated_at
              FROM hr_leave_request
             WHERE leave_id=?
            """,
            (leave_id,),
        ).fetchone()
        return dict(row) if row else None

    def update(self, leave_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        current = self.get(leave_id) or {}
        merged = {**current, **payload}
        self.db.execute(
            """
            UPDATE hr_leave_request
               SET employee_id=?, start_date=?, end_date=?, leave_type=?, status=?, reason=?, updated_at=datetime('now')
             WHERE leave_id=?
            """,
            (
                merged.get("employee_id"),
                merged.get("start_date"),
                merged.get("end_date"),
                merged.get("leave_type"),
                merged.get("status"),
                merged.get("reason"),
                leave_id,
            ),
        )
        self.db.commit()
        return self.get(leave_id) or {"leave_id": leave_id}

    def delete(self, leave_id: int) -> None:
        self.db.execute("DELETE FROM hr_leave_request WHERE leave_id=?", (leave_id,))
        self.db.commit()
