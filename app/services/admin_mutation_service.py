from __future__ import annotations

from typing import Any

import bcrypt

from services.rbac_service import RbacService


class AdminMutationService:
    def __init__(self, db: Any, *, actor_user_id: int | None) -> None:
        self.db = db
        self.rbac = RbacService(db, actor_user_id=actor_user_id)

    def create_role(self, *, role_name: str, role_description: str | None) -> dict[str, Any]:
        created = self.rbac.create_role(role_name, role_description or None)
        return {
            "role_id": created["role_id"],
            "role_name": role_name,
            "role_description": role_description or "",
        }

    def update_role(self, role_id: int, *, role_name: str, role_description: str | None) -> dict[str, Any]:
        self.rbac.update_role(role_id, role_name, role_description or None)
        return {
            "role_id": role_id,
            "role_name": role_name,
            "role_description": role_description or "",
        }

    def replace_role_permissions(self, role_id: int, permission_ids: list[str]) -> list[int]:
        normalized: list[int] = []
        for permission_id in permission_ids:
            try:
                normalized.append(int(permission_id))
            except (TypeError, ValueError):
                continue
        return self.rbac.replace_role_permissions(role_id, normalized)

    def create_permission_group(self, *, group_name: str, group_description: str | None) -> dict[str, Any]:
        group_id = self.rbac.create_permission_group(group_name, group_description or None)
        return {
            "group_id": group_id,
            "group_name": group_name,
            "group_description": group_description or "",
        }

    def update_permission_group(self, group_id: int, *, group_name: str, group_description: str | None) -> dict[str, Any]:
        self.db.execute(
            "UPDATE permission_group SET group_name=?, group_description=? WHERE group_id=?",
            (group_name, group_description or None, group_id),
        )
        self.db.commit()
        return {
            "group_id": group_id,
            "group_name": group_name,
            "group_description": group_description or "",
        }

    def create_permission(
        self,
        *,
        permission_name: str,
        permission_description: str | None,
        group_id: int | None,
    ) -> dict[str, Any]:
        permission_id = self.rbac.create_permission(permission_name, permission_description or None, group_id)
        return {
            "permission_id": permission_id,
            "permission_name": permission_name,
            "permission_description": permission_description or "",
            "group_id": group_id,
        }

    def update_permission(
        self,
        permission_id: int,
        *,
        permission_name: str,
        permission_description: str | None,
        group_id: int | None,
    ) -> dict[str, Any]:
        self.rbac.update_permission(permission_id, permission_name, permission_description or None, group_id)
        return {
            "permission_id": permission_id,
            "permission_name": permission_name,
            "permission_description": permission_description or "",
            "group_id": group_id,
        }

    def update_user(self, user_id: int, *, username: str, email_address: str | None) -> dict[str, Any]:
        self.db.execute(
            "UPDATE user SET username=?, email_address=? WHERE user_id=?",
            (username, email_address or None, user_id),
        )
        self.db.commit()
        return {
            "user_id": user_id,
            "username": username,
            "email_address": email_address or "",
        }

    def replace_user_roles(self, user_id: int, role_ids: list[str]) -> None:
        normalized: list[int] = []
        for role_id in role_ids:
            try:
                normalized.append(int(role_id))
            except (TypeError, ValueError):
                continue
        self.db.execute("DELETE FROM user_role_map WHERE user_id=?", (user_id,))
        for role_id in sorted(set(normalized)):
            self.rbac.assign_role_to_user(user_id, role_id)

    def set_user_password(self, user_id: int, *, new_password: str) -> None:
        hashed = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        self.db.execute("UPDATE user SET password=? WHERE user_id=?", (hashed, user_id))
        self.db.commit()
