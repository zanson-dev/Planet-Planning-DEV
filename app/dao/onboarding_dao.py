from dao.base import BaseDAO


class OnboardingDAO(BaseDAO):
    def list_templates(self):
        return self.db.execute(
            """
            SELECT template_id, name, description, created_at, updated_at
              FROM hr_onboarding_template
             ORDER BY created_at DESC
            """
        ).fetchall()

    def get_template(self, template_id: int):
        return self.db.execute(
            "SELECT * FROM hr_onboarding_template WHERE template_id=?",
            (template_id,),
        ).fetchone()

    def create_template(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_onboarding_template (name, description, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                payload.get("name"),
                payload.get("description"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_template(self, template_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_onboarding_template
               SET name=?, description=?, updated_at=?
             WHERE template_id=?
            """,
            (
                payload.get("name"),
                payload.get("description"),
                self._now(),
                template_id,
            ),
        )
        self.db.commit()

    def delete_template(self, template_id: int):
        self.db.execute("DELETE FROM hr_onboarding_template WHERE template_id=?", (template_id,))
        self.db.commit()

    def list_items(self, template_id: int):
        return self.db.execute(
            """
            SELECT item_id, template_id, title, due_days, status, created_at, updated_at
              FROM hr_onboarding_item
             WHERE template_id=?
             ORDER BY item_id
            """,
            (template_id,),
        ).fetchall()

    def create_item(self, payload: dict):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_onboarding_item (template_id, title, due_days, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("template_id"),
                payload.get("title"),
                payload.get("due_days"),
                payload.get("status"),
                self._now(),
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_item(self, item_id: int, payload: dict):
        self.db.execute(
            """
            UPDATE hr_onboarding_item
               SET title=?, due_days=?, status=?, updated_at=?
             WHERE item_id=?
            """,
            (
                payload.get("title"),
                payload.get("due_days"),
                payload.get("status"),
                self._now(),
                item_id,
            ),
        )
        self.db.commit()

    def delete_item(self, item_id: int):
        self.db.execute("DELETE FROM hr_onboarding_item WHERE item_id=?", (item_id,))
        self.db.commit()
