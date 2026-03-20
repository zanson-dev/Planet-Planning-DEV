from __future__ import annotations

from typing import Any


class TaskApiQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db

    def list_projects(self) -> list[dict[str, Any]]:
        rows = self.db.execute("SELECT * FROM gantt_task ORDER BY created_at DESC").fetchall()
        return [self._row_to_dict(r) for r in rows]

    def get_project(self, project_id: int) -> dict[str, Any] | None:
        row = self.db.execute("SELECT * FROM gantt_task WHERE task_id=?", (project_id,)).fetchone()
        return self._row_to_dict(row)

    def list_project_tasks(self, project_id: int) -> list[dict[str, Any]]:
        rows = self.db.execute("SELECT * FROM tasks WHERE project_id=? ORDER BY start_date", (project_id,)).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        row = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return self._row_to_dict(row)

    @staticmethod
    def validate_dates(start: Any, end: Any) -> tuple[bool, str]:
        if start and end and start > end:
            return False, "start_date must be <= end_date"
        return True, ""

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any] | None:
        return dict(row) if row is not None else None
