from datetime import datetime, UTC


class TimeEntryDAO:
    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

    def get(self, entry_id):
        return self.db.execute(
            "SELECT * FROM time_entry WHERE time_entry_id=?", (entry_id,)
        ).fetchone()

    def list_for_project(self, project_id):
        return self.db.execute(
            """
            SELECT te.*, u.username AS user_name, gt.name AS task_name, pd.title AS deviation_title
              FROM time_entry te
              LEFT JOIN user u ON u.user_id = te.user_id
              LEFT JOIN gantt_task gt ON gt.task_id = te.task_id
              LEFT JOIN project_deviation pd ON pd.deviation_id = te.deviation_id
             WHERE te.project_id=?
             ORDER BY date(te.entry_date) DESC, te.time_entry_id DESC
            """,
            (project_id,),
        ).fetchall()

    def list_all(self):
        return self.db.execute(
            """
            SELECT te.*,
                   u.username AS user_name,
                   gt.name AS task_name,
                   p.project AS project_name,
                   pd.title AS deviation_title
              FROM time_entry te
              LEFT JOIN user u ON u.user_id = te.user_id
              LEFT JOIN gantt_task gt ON gt.task_id = te.task_id
              LEFT JOIN project p ON p.project_id = te.project_id
              LEFT JOIN project_deviation pd ON pd.deviation_id = te.deviation_id
             ORDER BY date(te.entry_date) DESC, te.time_entry_id DESC
            """
        ).fetchall()

    def create(self, project_id, user_id, task_id, entry_date, hours, notes=None, deviation_id=None):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO time_entry (
                project_id, user_id, task_id, entry_date, hours, notes, deviation_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                user_id,
                task_id,
                entry_date,
                hours,
                notes,
                deviation_id,
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, entry_id, project_id, user_id, task_id, entry_date, hours, notes=None, deviation_id=None):
        self.db.execute(
            """
            UPDATE time_entry
               SET project_id=?,
                   user_id=?,
                   task_id=?,
                   entry_date=?,
                   hours=?,
                   notes=?,
                   deviation_id=?,
                   updated_at=?
             WHERE time_entry_id=?
            """,
            (
                project_id,
                user_id,
                task_id,
                entry_date,
                hours,
                notes,
                deviation_id,
                self._now(),
                entry_id,
            ),
        )
        self.db.commit()

    def delete(self, entry_id):
        self.db.execute("DELETE FROM time_entry WHERE time_entry_id=?", (entry_id,))
        self.db.commit()
