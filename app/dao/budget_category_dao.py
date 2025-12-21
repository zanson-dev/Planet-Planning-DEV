class BudgetCategoryDAO:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.execute("SELECT * FROM budget_category ORDER BY name").fetchall()

    def get(self, category_id):
        return self.db.execute(
            "SELECT * FROM budget_category WHERE category_id=?", (category_id,)
        ).fetchone()

    def create(self, name, description=None):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO budget_category (name, description) VALUES (?, ?)",
            (name, description),
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, category_id, name, description=None):
        self.db.execute(
            "UPDATE budget_category SET name=?, description=?, updated_at=CURRENT_TIMESTAMP WHERE category_id=?",
            (name, description, category_id),
        )
        self.db.commit()

    def delete(self, category_id):
        self.db.execute("DELETE FROM budget_category WHERE category_id=?", (category_id,))
        self.db.commit()
