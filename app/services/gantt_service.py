"""GanttService provides the canonical data access layer for the new Gantt API."""

from __future__ import annotations

from datetime import datetime, date
from typing import Any


class GanttService:
    def __init__(self, db):
        self.db = db
        if hasattr(db, "row_factory") and db.row_factory is None:
            import sqlite3

            db.row_factory = sqlite3.Row

    def _now(self) -> str:
        return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    def _parse_date(self, value: Any) -> date | None:
        if value is None or value == "":
            return None
        if isinstance(value, date):
            return value
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            cleaned = value.strip()[:10]
            try:
                return datetime.strptime(cleaned, "%Y-%m-%d").date()
            except ValueError:
                return None
        return None

    def _format_date(self, value: Any) -> str | None:
        d = self._parse_date(value)
        return d.isoformat() if d else None

    def _validate_dates(self, start: str | None, end: str | None) -> None:
        if not start or not end:
            return
        start_date = self._parse_date(start)
        end_date = self._parse_date(end)
        if not start_date or not end_date:
            raise ValueError("Ogiltigt datumformat")
        if end_date < start_date:
            raise ValueError("Slutdatum kan inte vara fore startdatum")

    def _duration_days(self, start: str | None, end: str | None) -> int | None:
        s = self._parse_date(start)
        e = self._parse_date(end)
        if not s or not e:
            return None
        return (e - s).days + 1

    def _normalize_percent(self, value: Any, fallback: Any = 0) -> int:
        raw = fallback if value is None else value
        try:
            num = int(float(raw))
        except (TypeError, ValueError):
            num = 0
        return max(0, min(100, num))

    def _parse_predecessors(self, value: Any) -> list[int]:
        if value is None:
            return []
        if isinstance(value, (list, tuple)):
            items = value
        elif isinstance(value, str):
            items = [part.strip() for part in value.replace(";", ",").split(",")]
        else:
            items = [value]
        output: list[int] = []
        for item in items:
            if item in (None, ""):
                continue
            try:
                output.append(int(item))
            except (TypeError, ValueError):
                continue
        return output

    def _store_predecessors(self, items: list[int]) -> str:
        return ",".join(str(i) for i in items)

    def _serialize_task(self, row: Any) -> dict[str, Any]:
        data = dict(row)
        start = self._format_date(data.get("start"))
        end = self._format_date(data.get("end"))
        return {
            "id": data.get("task_id"),
            "project_id": data.get("project_id"),
            "name": data.get("name") or "",
            "description": data.get("notes") or "",
            "start_date": start,
            "end_date": end,
            "duration_days": self._duration_days(start, end),
            "percent_complete": self._normalize_percent(data.get("progress"), 0),
            "assigned_to": data.get("assigned_to") or "",
            "predecessors": self._parse_predecessors(data.get("dependencies")),
            "sort_order": data.get("sort_order"),
            "color": data.get("color") or "#3b82f6",
            "status": data.get("status") or "planned",
            "type": data.get("type") or "task",
            "is_subheader": bool(data.get("is_subheader")),
            "updated_at": data.get("updated_at"),
        }

    def project_exists(self, project_id: int) -> bool:
        row = self.db.execute(
            "SELECT project_id FROM project WHERE project_id=?",
            (project_id,),
        ).fetchone()
        return bool(row)

    def get_gantt_tasks(self, project_id: int) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT *
              FROM gantt_task
             WHERE project_id=?
             ORDER BY COALESCE(sort_order, 0), date(start), date(end)
            """,
            (project_id,),
        ).fetchall()
        return [self._serialize_task(r) for r in rows]

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT * FROM gantt_task WHERE task_id=?",
            (task_id,),
        ).fetchone()
        return self._serialize_task(row) if row else None

    def create_gantt_task(self, project_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        name = (payload.get("name") or "").strip()
        if not name:
            raise ValueError("Aktivitet maste ha ett namn")

        start = self._format_date(payload.get("start_date") or payload.get("start"))
        end = self._format_date(payload.get("end_date") or payload.get("end"))
        if not start or not end:
            today = date.today().isoformat()
            start = start or today
            end = end or start
        self._validate_dates(start, end)

        percent = self._normalize_percent(payload.get("percent_complete"), payload.get("progress"))
        predecessors = self._parse_predecessors(payload.get("predecessors"))
        sort_order = payload.get("sort_order")

        if sort_order is None:
            row = self.db.execute(
                "SELECT COALESCE(MAX(sort_order), 0) AS max_sort FROM gantt_task WHERE project_id=?",
                (project_id,),
            ).fetchone()
            sort_order = (row["max_sort"] if row and row["max_sort"] is not None else 0) + 1

        self.db.execute(
            """
            INSERT INTO gantt_task (
                project_id, name, start, end, progress, assigned_to, color,
                dependencies, notes, budget_category_id, sort_order, is_subheader,
                group_id, type, status, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                name,
                start,
                end,
                percent,
                payload.get("assigned_to") or payload.get("assignee"),
                payload.get("color"),
                self._store_predecessors(predecessors),
                payload.get("description") or payload.get("notes"),
                payload.get("budget_category_id"),
                sort_order,
                1 if payload.get("is_subheader") else 0,
                payload.get("group_id"),
                payload.get("type") or "task",
                payload.get("status") or "planned",
                self._now(),
            ),
        )
        self.db.commit()
        task_id = self.db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        return self.get_task(task_id)

    def update_gantt_task(self, task_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        existing = self.db.execute(
            "SELECT * FROM gantt_task WHERE task_id=?",
            (task_id,),
        ).fetchone()
        if not existing:
            raise LookupError("Aktivitet hittades inte")
        current = dict(existing)

        incoming_updated_at = payload.get("updated_at")
        if incoming_updated_at and current.get("updated_at") and incoming_updated_at != current.get("updated_at"):
            raise RuntimeError("Konflikt: aktiviteten har uppdaterats av nagon annan")

        start = self._format_date(payload.get("start_date") or payload.get("start") or current.get("start"))
        end = self._format_date(payload.get("end_date") or payload.get("end") or current.get("end"))
        self._validate_dates(start, end)

        predecessors = self._parse_predecessors(payload.get("predecessors", current.get("dependencies")))
        percent = self._normalize_percent(payload.get("percent_complete"), payload.get("progress", current.get("progress")))

        self.db.execute(
            """
            UPDATE gantt_task
               SET name=?,
                   start=?,
                   end=?,
                   progress=?,
                   assigned_to=?,
                   color=?,
                   dependencies=?,
                   notes=?,
                   budget_category_id=?,
                   sort_order=?,
                   is_subheader=?,
                   group_id=?,
                   type=?,
                   status=?,
                   updated_at=?
             WHERE task_id=?
            """,
            (
                payload.get("name", current.get("name")),
                start,
                end,
                percent,
                payload.get("assigned_to", payload.get("assignee", current.get("assigned_to"))),
                payload.get("color", current.get("color")),
                self._store_predecessors(predecessors),
                payload.get("description", payload.get("notes", current.get("notes"))),
                payload.get("budget_category_id", current.get("budget_category_id")),
                payload.get("sort_order", current.get("sort_order")),
                1 if payload.get("is_subheader", current.get("is_subheader")) else 0,
                payload.get("group_id", current.get("group_id")),
                payload.get("type", current.get("type")),
                payload.get("status", current.get("status") or "planned"),
                self._now(),
                task_id,
            ),
        )
        self.db.commit()
        return self.get_task(task_id)

    def delete_gantt_task(self, task_id: int) -> None:
        self.db.execute("DELETE FROM gantt_task WHERE task_id=?", (task_id,))
        self.db.commit()

    def reorder_gantt_tasks(self, project_id: int, order_list: list[int]) -> list[int]:
        if not isinstance(order_list, (list, tuple)):
            raise ValueError("order maste vara en lista")
        normalized: list[int] = []
        for item in order_list:
            try:
                normalized.append(int(item))
            except (TypeError, ValueError):
                continue

        rows = self.db.execute(
            "SELECT task_id FROM gantt_task WHERE project_id=? ORDER BY sort_order ASC",
            (project_id,),
        ).fetchall()
        existing = [row["task_id"] for row in rows]

        final_order = [tid for tid in normalized if tid in existing]
        for tid in existing:
            if tid not in final_order:
                final_order.append(tid)

        cur = self.db.cursor()
        for idx, task_id in enumerate(final_order):
            cur.execute(
                "UPDATE gantt_task SET sort_order=? WHERE task_id=? AND project_id=?",
                (idx, task_id, project_id),
            )
        self.db.commit()
        return final_order

    def update_predecessors(self, task_id: int, predecessors: list[int]) -> dict[str, Any]:
        self.db.execute(
            "UPDATE gantt_task SET dependencies=?, updated_at=? WHERE task_id=?",
            (self._store_predecessors(predecessors), self._now(), task_id),
        )
        self.db.commit()
        return self.get_task(task_id)

    def parse_predecessors(self, value: Any) -> list[int]:
        return self._parse_predecessors(value)

    def get_summary(self, project_id: int) -> dict[str, int]:
        tasks = self.get_gantt_tasks(project_id)
        total = len(tasks)
        done = sum(1 for t in tasks if (t.get("percent_complete") or 0) == 100)
        in_progress = sum(1 for t in tasks if 0 < (t.get("percent_complete") or 0) < 100)
        not_started = sum(1 for t in tasks if (t.get("percent_complete") or 0) == 0)
        delayed = 0
        today = datetime.utcnow().date()
        for task in tasks:
            end_date = self._parse_date(task.get("end_date"))
            if end_date and end_date < today and (task.get("percent_complete") or 0) < 100:
                delayed += 1
        return {
            "total": total,
            "done": done,
            "in_progress": in_progress,
            "not_started": not_started,
            "delayed": delayed,
        }
