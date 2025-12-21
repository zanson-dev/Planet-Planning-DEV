class TeamDAO:
    def __init__(self, db):
        self.db = db

    def get_all(self, project_id):
        return self.db.execute(
            "SELECT * FROM team WHERE project_id=?", (project_id,)
        ).fetchall()

    def add_member(self, project_id, full_name, role):
        self.db.execute(
            "INSERT INTO team (project_id, full_name, role) VALUES (?, ?, ?)",
            (project_id, full_name, role)
        )
        self.db.commit()

    def delete(self, id):
        self.db.execute("DELETE FROM team WHERE id=?", (id,))
        self.db.commit()
