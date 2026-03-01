from dao.base import BaseDAO


class EmployeeDAO(BaseDAO):
    def list(self):
        return self.db.execute(
            """
            SELECT employee_id, user_id, first_name, last_name, email, phone,
                   department, title, status, hire_date, manager_id, created_at, updated_at
              FROM hr_employee
             ORDER BY lower(last_name), lower(first_name)
            """
        ).fetchall()

    def get(self, employee_id: int):
        return self.db.execute(
            "SELECT * FROM hr_employee WHERE employee_id=?",
            (employee_id,),
        ).fetchone()

    def create(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_employee (
                user_id, first_name, last_name, email, phone, department, title,
                status, hire_date, manager_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("user_id"),
                payload.get("first_name"),
                payload.get("last_name"),
                payload.get("email"),
                payload.get("phone"),
                payload.get("department"),
                payload.get("title"),
                payload.get("status"),
                payload.get("hire_date"),
                payload.get("manager_id"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, employee_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_employee
               SET user_id=?, first_name=?, last_name=?, email=?, phone=?, department=?, title=?,
                   status=?, hire_date=?, manager_id=?, updated_at=?
             WHERE employee_id=?
            """,
            (
                payload.get("user_id"),
                payload.get("first_name"),
                payload.get("last_name"),
                payload.get("email"),
                payload.get("phone"),
                payload.get("department"),
                payload.get("title"),
                payload.get("status"),
                payload.get("hire_date"),
                payload.get("manager_id"),
                self._now(),
                employee_id,
            ),
        )
        self.db.commit()

    def delete(self, employee_id: int):
        self.db.execute("DELETE FROM hr_employee WHERE employee_id=?", (employee_id,))
        self.db.commit()
