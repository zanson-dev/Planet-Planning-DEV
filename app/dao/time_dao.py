from dao.base import BaseDAO


class TimeDAO(BaseDAO):
    def list(self):
        return self.db.execute(
            """
            SELECT time_id, employee_id, entry_date, hours, description, status,
                   created_at, updated_at
              FROM hr_time_entry
             ORDER BY date(entry_date) DESC
            """
        ).fetchall()

    def get(self, time_id: int):
        return self.db.execute(
            "SELECT * FROM hr_time_entry WHERE time_id=?",
            (time_id,),
        ).fetchone()

    def create(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_time_entry (
                employee_id, entry_date, hours, description, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("employee_id"),
                payload.get("entry_date"),
                payload.get("hours"),
                payload.get("description"),
                payload.get("status"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, time_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_time_entry
               SET employee_id=?, entry_date=?, hours=?, description=?, status=?, updated_at=?
             WHERE time_id=?
            """,
            (
                payload.get("employee_id"),
                payload.get("entry_date"),
                payload.get("hours"),
                payload.get("description"),
                payload.get("status"),
                self._now(),
                time_id,
            ),
        )
        self.db.commit()

    def delete(self, time_id: int):
        self.db.execute("DELETE FROM hr_time_entry WHERE time_id=?", (time_id,))
        self.db.commit()
