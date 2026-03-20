from datetime import datetime, UTC


class ProjectDiaryDAO:
    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

    def get(self, diary_id):
        return self.db.execute(
            "SELECT * FROM project_diary WHERE diary_id=?", (diary_id,)
        ).fetchone()

    def list_for_project(self, project_id):
        return self.db.execute(
            """
            SELECT pd.*, u.username AS user_name
              FROM project_diary pd
              LEFT JOIN user u ON u.user_id = pd.created_by
             WHERE pd.project_id=?
             ORDER BY date(pd.entry_date) DESC, pd.diary_id DESC
            """,
            (project_id,),
        ).fetchall()

    def create(
        self,
        project_id,
        entry_date,
        headline=None,
        progress_notes=None,
        safety_notes=None,
        blockers=None,
        crew_count=None,
        created_by=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO project_diary (
                project_id, entry_date, headline, progress_notes, safety_notes,
                blockers, crew_count, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                entry_date,
                headline,
                progress_notes,
                safety_notes,
                blockers,
                crew_count,
                created_by,
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(
        self,
        diary_id,
        project_id,
        entry_date,
        headline=None,
        progress_notes=None,
        safety_notes=None,
        blockers=None,
        crew_count=None,
    ):
        self.db.execute(
            """
            UPDATE project_diary
               SET project_id=?,
                   entry_date=?,
                   headline=?,
                   progress_notes=?,
                   safety_notes=?,
                   blockers=?,
                   crew_count=?,
                   created_at=created_at
             WHERE diary_id=?
            """,
            (
                project_id,
                entry_date,
                headline,
                progress_notes,
                safety_notes,
                blockers,
                crew_count,
                diary_id,
            ),
        )
        self.db.commit()

    def delete(self, diary_id):
        self.db.execute("DELETE FROM project_diary WHERE diary_id=?", (diary_id,))
        self.db.commit()
