from dao.base import BaseDAO


class RbacDAO(BaseDAO):
    def list_roles(self):
        return self.db.execute(
            "SELECT role_id, role_name, role_description FROM role ORDER BY lower(role_name)"
        ).fetchall()

    def get_role(self, role_id: int):
        return self.db.execute(
            "SELECT role_id, role_name, role_description FROM role WHERE role_id=?",
            (role_id,),
        ).fetchone()

    def create_role(self, name: str, description: str | None):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
            (name, description),
        )
        self.db.commit()
        return cur.lastrowid

    def update_role(self, role_id: int, name: str, description: str | None):
        self.db.execute(
            "UPDATE role SET role_name=?, role_description=? WHERE role_id=?",
            (name, description, role_id),
        )
        self.db.commit()

    def delete_role(self, role_id: int):
        self.db.execute("DELETE FROM role WHERE role_id=?", (role_id,))
        self.db.commit()

    def list_permission_groups(self):
        return self.db.execute(
            "SELECT group_id, group_name, group_description FROM permission_group ORDER BY lower(group_name)"
        ).fetchall()

    def create_permission_group(self, name: str, description: str | None):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission_group (group_name, group_description) VALUES (?, ?)",
            (name, description),
        )
        self.db.commit()
        return cur.lastrowid

    def list_permissions(self):
        return self.db.execute(
            """
            SELECT p.permission_id, p.permission_name, p.permission_description, p.group_id,
                   pg.group_name AS group_name
              FROM permission p
              LEFT JOIN permission_group pg ON pg.group_id = p.group_id
             ORDER BY lower(COALESCE(pg.group_name, '')), lower(p.permission_name)
            """
        ).fetchall()

    def create_permission(self, name: str, description: str | None, group_id: int | None):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission (permission_name, permission_description, group_id) VALUES (?, ?, ?)",
            (name, description, group_id),
        )
        self.db.commit()
        return cur.lastrowid

    def update_permission(self, permission_id: int, name: str, description: str | None, group_id: int | None):
        self.db.execute(
            "UPDATE permission SET permission_name=?, permission_description=?, group_id=? WHERE permission_id=?",
            (name, description, group_id, permission_id),
        )
        self.db.commit()

    def delete_permission(self, permission_id: int):
        self.db.execute("DELETE FROM permission WHERE permission_id=?", (permission_id,))
        self.db.commit()

    def list_role_permissions(self):
        return self.db.execute(
            "SELECT role_id, permission_id FROM role_permission_map ORDER BY role_id, permission_id"
        ).fetchall()

    def replace_role_permissions(self, role_id: int, permission_ids: list[int]):
        self.db.execute("DELETE FROM role_permission_map WHERE role_id=?", (role_id,))
        for pid in permission_ids:
            self.db.execute(
                "INSERT INTO role_permission_map (role_id, permission_id) VALUES (?, ?)",
                (role_id, pid),
            )
        self.db.commit()

    def list_user_roles(self, user_id: int):
        return self.db.execute(
            "SELECT role_id FROM user_role_map WHERE user_id=?",
            (user_id,),
        ).fetchall()

    def assign_role(self, user_id: int, role_id: int):
        self.db.execute(
            "INSERT INTO user_role_map (user_id, role_id) VALUES (?, ?)",
            (user_id, role_id),
        )
        self.db.commit()

    def revoke_role(self, user_id: int, role_id: int):
        self.db.execute(
            "DELETE FROM user_role_map WHERE user_id=? AND role_id=?",
            (user_id, role_id),
        )
        self.db.commit()
