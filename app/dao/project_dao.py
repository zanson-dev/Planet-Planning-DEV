class ProjectDAO:
    def __init__(self, db):
        self.db = db

    _UNSET = object()

    def get(self, id):
        return self.db.execute(
            "SELECT * FROM project WHERE project_id=?", (id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM project ORDER BY create_date DESC"
        ).fetchall()

    def create(self, name, description=""):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO project (project, description) VALUES (?, ?)",
            (name, description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, id, name, description=""):
        self.update_fields(id, name=name, description=description)
        return

    def update_fields(self, id, name=_UNSET, description=_UNSET, customer_id=_UNSET, client_id=_UNSET):
        fields = []
        params = []

        if name is not self._UNSET:
            fields.append("project=?")
            params.append(name)

        if description is not self._UNSET:
            fields.append("description=?")
            params.append(description)

        if customer_id is not self._UNSET:
            fields.append("customer_id=?")
            params.append(customer_id)

        if client_id is not self._UNSET:
            fields.append("client_id=?")
            params.append(client_id)

        if not fields:
            return

        params.append(id)
        self.db.execute(
            f"UPDATE project SET {', '.join(fields)} WHERE project_id=?",
            params,
        )
        self.db.commit()

    def delete(self, id):
        self.db.execute(
            "DELETE FROM project WHERE project_id=?", (id,)
        )
        self.db.commit()
