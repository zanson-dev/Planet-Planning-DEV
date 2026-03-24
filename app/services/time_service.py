from __future__ import annotations

from typing import Any


class TimeService:
    def __init__(self, db: Any, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def _table_exists(self) -> bool:
        row = self.db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='hr_time_entry'"
        ).fetchone()
        return bool(row)

    def list(self) -> list[dict[str, Any]]:
        if not self._table_exists():
            return []
        rows = self.db.execute(
            """
            SELECT time_id, employee_id, entry_date, hours, notes, created_at, updated_at
              FROM hr_time_entry
             ORDER BY entry_date DESC, time_id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._table_exists():
            self.db.execute(
                """
                CREATE TABLE IF NOT EXISTS hr_time_entry (
                    time_id INTEGER PRIMARY KEY,
                    employee_id INTEGER,
                    entry_date TEXT,
                    hours REAL,
                    notes TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
                """
            )
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_time_entry (employee_id, entry_date, hours, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'), datetime('now'))
            """,
            (
                payload.get("employee_id"),
                payload.get("entry_date"),
                payload.get("hours"),
                payload.get("notes"),
            ),
        )
        self.db.commit()
        return self.get(int(cur.lastrowid)) or {"time_id": int(cur.lastrowid)}

    def get(self, time_id: int) -> dict[str, Any] | None:
        if not self._table_exists():
            return None
        row = self.db.execute(
            """
            SELECT time_id, employee_id, entry_date, hours, notes, created_at, updated_at
              FROM hr_time_entry
             WHERE time_id=?
            """,
            (time_id,),
        ).fetchone()
        return dict(row) if row else None

    def update(self, time_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        current = self.get(time_id) or {}
        merged = {**current, **payload}
        self.db.execute(
            """
            UPDATE hr_time_entry
               SET employee_id=?, entry_date=?, hours=?, notes=?, updated_at=datetime('now')
             WHERE time_id=?
            """,
            (
                merged.get("employee_id"),
                merged.get("entry_date"),
                merged.get("hours"),
                merged.get("notes"),
                time_id,
            ),
        )
        self.db.commit()
        return self.get(time_id) or {"time_id": time_id}

    def delete(self, time_id: int) -> None:
        if not self._table_exists():
            return
        self.db.execute("DELETE FROM hr_time_entry WHERE time_id=?", (time_id,))
        self.db.commit()
