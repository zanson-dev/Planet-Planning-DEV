from dao.base import BaseDAO


class CaseDAO(BaseDAO):
    def list(self):
        return self.db.execute(
            """
            SELECT case_id, employee_id, title, status, priority, assigned_to,
                   description, created_at, updated_at
              FROM hr_case
             ORDER BY created_at DESC
            """
        ).fetchall()

    def get(self, case_id: int):
        return self.db.execute(
            "SELECT * FROM hr_case WHERE case_id=?",
            (case_id,),
        ).fetchone()

    def create(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_case (
                employee_id, title, status, priority, assigned_to, description,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("employee_id"),
                payload.get("title"),
                payload.get("status"),
                payload.get("priority"),
                payload.get("assigned_to"),
                payload.get("description"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, case_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_case
               SET employee_id=?, title=?, status=?, priority=?, assigned_to=?, description=?, updated_at=?
             WHERE case_id=?
            """,
            (
                payload.get("employee_id"),
                payload.get("title"),
                payload.get("status"),
                payload.get("priority"),
                payload.get("assigned_to"),
                payload.get("description"),
                self._now(),
                case_id,
            ),
        )
        self.db.commit()

    def delete(self, case_id: int):
        self.db.execute("DELETE FROM hr_case WHERE case_id=?", (case_id,))
        self.db.commit()
