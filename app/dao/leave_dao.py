from dao.base import BaseDAO


class LeaveDAO(BaseDAO):
    def list(self):
        return self.db.execute(
            """
            SELECT leave_id, employee_id, start_date, end_date, leave_type,
                   status, reason, created_at, updated_at
              FROM hr_leave_request
             ORDER BY date(start_date) DESC
            """
        ).fetchall()

    def get(self, leave_id: int):
        return self.db.execute(
            "SELECT * FROM hr_leave_request WHERE leave_id=?",
            (leave_id,),
        ).fetchone()

    def create(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_leave_request (
                employee_id, start_date, end_date, leave_type, status, reason,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("employee_id"),
                payload.get("start_date"),
                payload.get("end_date"),
                payload.get("leave_type"),
                payload.get("status"),
                payload.get("reason"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, leave_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_leave_request
               SET employee_id=?, start_date=?, end_date=?, leave_type=?, status=?, reason=?, updated_at=?
             WHERE leave_id=?
            """,
            (
                payload.get("employee_id"),
                payload.get("start_date"),
                payload.get("end_date"),
                payload.get("leave_type"),
                payload.get("status"),
                payload.get("reason"),
                self._now(),
                leave_id,
            ),
        )
        self.db.commit()

    def delete(self, leave_id: int):
        self.db.execute("DELETE FROM hr_leave_request WHERE leave_id=?", (leave_id,))
        self.db.commit()
