from __future__ import annotations

from typing import Any


class RbacService:
    def __init__(self, db: Any, *, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def list_roles(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT role_id, role_name, role_description FROM role ORDER BY lower(role_name)"
        ).fetchall()
        return [dict(row) for row in rows]

    def list_permission_groups(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT group_id, group_name, group_description FROM permission_group ORDER BY lower(group_name)"
        ).fetchall()
        return [dict(row) for row in rows]

    def list_permissions(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT p.permission_id, p.permission_name, p.permission_description, p.group_id,
                   pg.group_name AS group_name
              FROM permission p
              LEFT JOIN permission_group pg ON pg.group_id = p.group_id
             ORDER BY lower(COALESCE(pg.group_name, '')), lower(p.permission_name)
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def list_role_permissions(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT role_id, permission_id FROM role_permission_map ORDER BY role_id, permission_id"
        ).fetchall()
        return [dict(row) for row in rows]

    def create_role(self, role_name: str, role_description: str | None) -> dict[str, Any]:
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
            (role_name, role_description),
        )
        self.db.commit()
        return {"role_id": cur.lastrowid, "role_name": role_name, "role_description": role_description}

    def update_role(self, role_id: int, role_name: str, role_description: str | None) -> None:
        self.db.execute(
            "UPDATE role SET role_name=?, role_description=? WHERE role_id=?",
            (role_name, role_description, role_id),
        )
        self.db.commit()

    def replace_role_permissions(self, role_id: int, permission_ids: list[int]) -> list[int]:
        normalized = sorted({int(pid) for pid in permission_ids})
        self.db.execute("DELETE FROM role_permission_map WHERE role_id=?", (role_id,))
        for permission_id in normalized:
            self.db.execute(
                "INSERT INTO role_permission_map (role_id, permission_id) VALUES (?, ?)",
                (role_id, permission_id),
            )
        self.db.commit()
        return normalized

    def create_permission_group(self, group_name: str, group_description: str | None) -> int:
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission_group (group_name, group_description) VALUES (?, ?)",
            (group_name, group_description),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def create_permission(
        self,
        permission_name: str,
        permission_description: str | None,
        group_id: int | None,
    ) -> int:
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission (permission_name, permission_description, group_id) VALUES (?, ?, ?)",
            (permission_name, permission_description, group_id),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def update_permission(
        self,
        permission_id: int,
        permission_name: str,
        permission_description: str | None,
        group_id: int | None,
    ) -> None:
        self.db.execute(
            """
            UPDATE permission
               SET permission_name=?, permission_description=?, group_id=?
             WHERE permission_id=?
            """,
            (permission_name, permission_description, group_id, permission_id),
        )
        self.db.commit()

    def assign_role_to_user(self, user_id: int, role_id: int) -> None:
        self.db.execute(
            "INSERT INTO user_role_map (user_id, role_id) VALUES (?, ?)",
            (user_id, role_id),
        )
        self.db.commit()
