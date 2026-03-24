from __future__ import annotations

from typing import Any


class EmployeeService:
    def __init__(self, db: Any, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def list(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT employee_id, user_id, first_name, last_name, email, department, title,
                   status, hire_date, manager_id, created_at, updated_at
              FROM hr_employee
             ORDER BY first_name, last_name
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_employee (
                user_id, first_name, last_name, email, department, title, status, hire_date, manager_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """,
            (
                payload.get("user_id"),
                payload.get("first_name"),
                payload.get("last_name"),
                payload.get("email"),
                payload.get("department"),
                payload.get("title"),
                payload.get("status") or "active",
                payload.get("hire_date"),
                payload.get("manager_id"),
            ),
        )
        self.db.commit()
        return self.get(int(cur.lastrowid)) or {"employee_id": int(cur.lastrowid)}

    def get(self, employee_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            """
            SELECT employee_id, user_id, first_name, last_name, email, department, title,
                   status, hire_date, manager_id, created_at, updated_at
              FROM hr_employee
             WHERE employee_id=?
            """,
            (employee_id,),
        ).fetchone()
        return dict(row) if row else None

    def update(self, employee_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        current = self.get(employee_id) or {}
        merged = {**current, **payload}
        self.db.execute(
            """
            UPDATE hr_employee
               SET first_name=?, last_name=?, email=?, department=?, title=?, status=?, hire_date=?, manager_id=?, updated_at=datetime('now')
             WHERE employee_id=?
            """,
            (
                merged.get("first_name"),
                merged.get("last_name"),
                merged.get("email"),
                merged.get("department"),
                merged.get("title"),
                merged.get("status"),
                merged.get("hire_date"),
                merged.get("manager_id"),
                employee_id,
            ),
        )
        self.db.commit()
        return self.get(employee_id) or {"employee_id": employee_id}

    def delete(self, employee_id: int) -> None:
        self.db.execute("DELETE FROM hr_employee WHERE employee_id=?", (employee_id,))
        self.db.commit()
