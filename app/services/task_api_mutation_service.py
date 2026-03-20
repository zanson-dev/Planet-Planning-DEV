from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from services.task_service import Task_Service


class TaskApiMutationService:
    def __init__(self, db: Any, *, task_service_cls: type = Task_Service) -> None:
        self.db = db
        self.task_service = task_service_cls(db)

    def create_project(self, data: dict[str, Any]) -> dict[str, Any]:
        name = (data.get("name") or "").strip()
        if not name:
            return {"status": "error", "message": "name required", "status_code": 400}

        start_date = data.get("start_date")
        end_date = data.get("end_date")
        if start_date and end_date and start_date > end_date:
            return {"status": "error", "message": "start_date must be <= end_date", "status_code": 400}

        now = self._now()
        self.db.execute(
            """
            INSERT INTO gantt_task (
                project_id, name, start, end, progress, assigned_to, color,
                dependencies, notes, budget_category_id, created_at, updated_at,
                sort_order, is_subheader, group_id, type, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("project_id"),
                name,
                start_date,
                end_date,
                int(data.get("progress", 0) or 0),
                data.get("assigned_to"),
                data.get("color"),
                data.get("dependencies"),
                data.get("description"),
                data.get("budget_category_id"),
                now,
                now,
                data.get("sort_order"),
                1 if data.get("is_subheader") else 0,
                data.get("group_id"),
                data.get("type") or "task",
                data.get("status", "planned"),
            ),
        )
        self.db.commit()
        project_id = self.db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        row = self.db.execute("SELECT * FROM gantt_task WHERE task_id=?", (project_id,)).fetchone()
        return {"status": "success", "project": dict(row), "status_code": 201}

    def update_project(self, project_id: int, row: Any, data: dict[str, Any]) -> dict[str, Any]:
        start_date = data.get("start_date", row["start_date"])
        end_date = data.get("end_date", row["end_date"])
        if start_date and end_date and start_date > end_date:
            return {"status": "error", "message": "start_date must be <= end_date", "status_code": 400}

        self.db.execute(
            """
            UPDATE gantt_task
            SET name=?, notes=?, status=?, start=?, end=?, updated_at=?
            WHERE task_id=?
            """,
            (
                data.get("name", row["name"]),
                data.get("description", row["notes"]),
                data.get("status", row["status"]),
                start_date,
                end_date,
                self._now(),
                project_id,
            ),
        )
        self.db.commit()
        updated = self.db.execute("SELECT * FROM gantt_task WHERE task_id=?", (project_id,)).fetchone()
        return {"status": "success", "project": dict(updated)}

    def archive_project(self, project_id: int) -> dict[str, Any]:
        self.db.execute("UPDATE gantt_task SET status='archived', updated_at=? WHERE task_id=?", (self._now(), project_id))
        self.db.commit()
        return {"status": "archived"}

    def create_project_task(self, project_id: int, data: dict[str, Any]) -> dict[str, Any]:
        name = (data.get("name") or "").strip()
        if not name:
            return {"status": "error", "message": "name required", "status_code": 400}
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        if start_date and end_date and start_date > end_date:
            return {"status": "error", "message": "start_date must be <= end_date", "status_code": 400}

        self.db.execute(
            """
            INSERT INTO tasks (project_id, name, description, start_date, end_date, progress, assignee, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                name,
                data.get("description"),
                start_date,
                end_date,
                int(data.get("progress", 0)),
                data.get("assignee"),
                data.get("status", "not_started"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        task_id = self.db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        row = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return {"status": "success", "task": dict(row), "status_code": 201}

    def update_task(self, task_id: int, row: Any, data: dict[str, Any]) -> dict[str, Any]:
        start_date = data.get("start_date", row["start_date"])
        end_date = data.get("end_date", row["end_date"])
        if start_date and end_date and start_date > end_date:
            return {"status": "error", "message": "start_date must be <= end_date", "status_code": 400}

        self.db.execute(
            """
            UPDATE tasks
            SET name=?, description=?, start_date=?, end_date=?, progress=?, assignee=?, status=?, updated_at=?
            WHERE id=?
            """,
            (
                data.get("name", row["name"]),
                data.get("description", row["description"]),
                start_date,
                end_date,
                int(data.get("progress", row["progress"])),
                data.get("assignee", row["assignee"]),
                data.get("status", row["status"]),
                self._now(),
                task_id,
            ),
        )
        self.db.commit()
        updated = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return {"status": "success", "task": dict(updated)}

    def delete_task(self, task_id: int) -> dict[str, Any]:
        self.db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        self.db.commit()
        return {"status": "deleted"}

    def sort_task_list(self, data: dict[str, Any] | None) -> dict[str, Any]:
        if not data or "sort_orderId" not in data:
            return {"status": "error", "message": "could not find sort_orderId in request", "status_code": 400}
        sorting = self.task_service.update_sort_order(data["sort_orderId"])
        if not sorting:
            return {"status": "error", "message": "Sorting failed!", "status_code": 400}
        return {"status": "success", "sorting": sorting}

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")
