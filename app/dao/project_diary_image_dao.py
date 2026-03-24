from datetime import UTC, datetime


class ProjectDiaryImageDAO:
    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

    def list_for_diary(self, diary_id):
        return self.db.execute(
            "SELECT * FROM project_diary_image WHERE diary_id=? ORDER BY image_id",
            (diary_id,),
        ).fetchall()

    def get(self, image_id):
        return self.db.execute(
            "SELECT * FROM project_diary_image WHERE image_id=?",
            (image_id,),
        ).fetchone()

    def create(self, diary_id, file_path, image_data=None, content_type=None):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO project_diary_image (diary_id, file_path, image_data, content_type, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (diary_id, file_path, image_data, content_type, self._now()),
        )
        self.db.commit()
        return cur.lastrowid

    def delete(self, image_id):
        self.db.execute("DELETE FROM project_diary_image WHERE image_id=?", (image_id,))
        self.db.commit()
