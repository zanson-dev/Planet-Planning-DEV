from datetime import UTC, datetime


class GanttTaskDAO:
    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

    def get(self, task_id):
        return self.db.execute(
            "SELECT * FROM gantt_task WHERE task_id=?", (task_id,)
        ).fetchone()

    def list_for_project(self, project_id):
        return self.db.execute(
            "SELECT * FROM gantt_task WHERE project_id=? ORDER BY COALESCE(sort_order, 0), date(start), date(end)",
            (project_id,),
        ).fetchall()

    def create(
        self,
        project_id,
        name,
        start,
        end,
        progress=0,
        assigned_to=None,
        color=None,
        dependencies=None,
        notes=None,
        budget_category_id=None,
        sort_order=None,
        is_subheader=False,
        group_id=None,
        task_type="task",
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO gantt_task (
                project_id, name, start, end, progress, assigned_to, color,
                dependencies, notes, budget_category_id, updated_at, sort_order,
                is_subheader, group_id, type
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                name,
                start,
                end,
                progress,
                assigned_to,
                color,
                dependencies,
                notes,
                budget_category_id,
                self._now(),
                sort_order,
                1 if is_subheader else 0,
                group_id,
                task_type or "task",
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(
        self,
        task_id,
        project_id,
        name,
        start,
        end,
        progress,
        assigned_to,
        color,
        dependencies,
        notes,
        budget_category_id,
        sort_order,
        is_subheader=False,
        group_id=None,
        task_type="task",
    ):
        self.db.execute(
            """
            UPDATE gantt_task
               SET project_id=?,
                   name=?,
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
                   updated_at=?
             WHERE task_id=?
            """,
            (
                project_id,
                name,
                start,
                end,
                progress,
                assigned_to,
                color,
                dependencies,
                notes,
                budget_category_id,
                sort_order,
                1 if is_subheader else 0,
                group_id,
                task_type or "task",
                self._now(),
                task_id,
            ),
        )
        self.db.commit()

    def update_sort_order(self,orderId):   
        cur = self.db.cursor()
        cur.execute("UPDATE gantt_task set sort_order=?",(orderId))
        cur.commit()
        return cur.lastrowid

    def delete(self, task_id):
        self.db.execute("DELETE FROM gantt_task WHERE task_id=?", (task_id,))
        self.db.commit()
