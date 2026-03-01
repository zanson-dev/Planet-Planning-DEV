from dao.base import BaseDAO


class DocumentDAO(BaseDAO):
    def list(self):
        return self.db.execute(
            """
            SELECT document_id, employee_id, file_name, file_path, category,
                   visibility, uploaded_by, uploaded_at, created_at, updated_at
              FROM hr_document
             ORDER BY uploaded_at DESC
            """
        ).fetchall()

    def get(self, document_id: int):
        return self.db.execute(
            "SELECT * FROM hr_document WHERE document_id=?",
            (document_id,),
        ).fetchone()

    def create(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_document (
                employee_id, file_name, file_path, category, visibility,
                uploaded_by, uploaded_at, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("employee_id"),
                payload.get("file_name"),
                payload.get("file_path"),
                payload.get("category"),
                payload.get("visibility"),
                payload.get("uploaded_by"),
                payload.get("uploaded_at"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, document_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_document
               SET employee_id=?, file_name=?, file_path=?, category=?, visibility=?,
                   uploaded_by=?, uploaded_at=?, updated_at=?
             WHERE document_id=?
            """,
            (
                payload.get("employee_id"),
                payload.get("file_name"),
                payload.get("file_path"),
                payload.get("category"),
                payload.get("visibility"),
                payload.get("uploaded_by"),
                payload.get("uploaded_at"),
                self._now(),
                document_id,
            ),
        )
        self.db.commit()

    def delete(self, document_id: int):
        self.db.execute("DELETE FROM hr_document WHERE document_id=?", (document_id,))
        self.db.commit()
