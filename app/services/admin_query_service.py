from __future__ import annotations

from typing import Any

from services.rbac_service import RbacService


class AdminQueryService:
    def __init__(self, db: Any, *, actor_user_id: int | None) -> None:
        self.db = db
        self.rbac = RbacService(db, actor_user_id=actor_user_id)

    def get_roles_bundle(self) -> dict[str, Any]:
        return {
            "roles": self.rbac.list_roles(),
            "groups": self.rbac.list_permission_groups(),
            "permissions": self.rbac.list_permissions(),
            "role_permission_map": self.rbac.list_role_permissions(),
        }

    def get_permissions_bundle(self) -> dict[str, Any]:
        return {
            "groups": [dict(r) for r in self.rbac.list_permission_groups()],
            "permissions": [dict(r) for r in self.rbac.list_permissions()],
        }

    def get_users_bundle(self) -> dict[str, Any]:
        users = self.db.execute(
            """
            SELECT u.user_id,
                   u.username,
                   u.email_address,
                   u.created_at,
                   COALESCE(GROUP_CONCAT(r.role_name, ', '), '') AS roles,
                   COALESCE(GROUP_CONCAT(r.role_id), '') AS role_ids
              FROM user u
              LEFT JOIN user_role_map urm ON urm.user_id = u.user_id
              LEFT JOIN role r ON r.role_id = urm.role_id
             GROUP BY u.user_id, u.username, u.email_address, u.created_at
             ORDER BY u.username
            """
        ).fetchall()
        roles = self.db.execute("SELECT role_id, role_name FROM role ORDER BY role_name").fetchall()
        return {
            "users": [dict(r) for r in users],
            "roles": [dict(r) for r in roles],
        }

    def get_group_name(self, group_id: int | None) -> str | None:
        if not group_id:
            return None
        row = self.db.execute("SELECT group_name FROM permission_group WHERE group_id=?", (group_id,)).fetchone()
        return row["group_name"] if row else None

    def get_user_role_names(self, user_id: int) -> list[str]:
        names = self.db.execute(
            """
            SELECT r.role_name
              FROM user_role_map urm
              JOIN role r ON r.role_id = urm.role_id
             WHERE urm.user_id=?
             ORDER BY r.role_name
            """,
            (user_id,),
        ).fetchall()
        return [r["role_name"] for r in names or [] if r and r["role_name"]]
