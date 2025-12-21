from flask import session

from scaffold.permissions import user_roles


class PermissionsService:
    def __init__(self, db):
        self.db = db

    def _table_exists(self, name):
        try:
            row = self.db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (name,),
            ).fetchone()
            return bool(row)
        except Exception:
            return False

    def user_id(self):
        user = session.get("user") or {}
        uid = user.get("user_id") or user.get("id")
        try:
            return int(uid)
        except (TypeError, ValueError):
            return None

    def roles(self):
        return user_roles()

    def is_admin(self, roles=None):
        roles = roles or self.roles()
        return "ADMIN" in roles

    def role_ids_for_names(self, roles):
        if not roles or not self._table_exists("role"):
            return []
        try:
            rows = self.db.execute("SELECT role_id, role_name FROM role").fetchall()
        except Exception:
            return []
        name_map = {str(r["role_name"]).upper(): int(r["role_id"]) for r in rows}
        out = []
        for name in roles:
            rid = name_map.get(str(name).upper())
            if rid is not None:
                out.append(rid)
        return out

    def permission_names_for_user(self, user_id):
        if not user_id:
            return set()
        if not (self._table_exists("user_role_map") and self._table_exists("role_permission_map") and self._table_exists("permission")):
            return set()
        try:
            rows = self.db.execute(
                """
                SELECT p.permission_name
                  FROM permission p
                  JOIN role_permission_map rpm ON rpm.permission_id = p.permission_id
                  JOIN user_role_map urm ON urm.role_id = rpm.role_id
                 WHERE urm.user_id=?
                """,
                (int(user_id),),
            ).fetchall()
        except Exception:
            return set()
        return {str(r["permission_name"]).upper() for r in rows}

    def has_permissions(self, permissions, user_id=None, roles=None):
        permissions = {str(p).upper() for p in (permissions or []) if p}
        if not permissions:
            return True
        roles = roles or self.roles()
        if self.is_admin(roles):
            return True
        user_id = user_id or self.user_id()
        if not user_id:
            return False
        allowed = self.permission_names_for_user(user_id)
        return permissions.issubset(allowed)

    def _owner_id(self, dashboard_id):
        row = self.db.execute(
            "SELECT owner_user_id FROM dashboards WHERE dashboard_id=?",
            (int(dashboard_id),),
        ).fetchone()
        if not row:
            return None
        try:
            return int(row[0])
        except (TypeError, ValueError):
            return None

    def _permission_summary(self, dashboard_id, user_id, role_ids):
        if not user_id:
            return {"can_view": 0, "can_edit": 0, "can_share": 0}
        role_ids = [int(r) for r in (role_ids or []) if r is not None]
        params = [int(dashboard_id), int(user_id)]
        role_clause = ""
        if role_ids:
            role_clause = " OR (subject_type='ROLE' AND subject_id IN ({}))".format(
                ",".join("?" for _ in role_ids)
            )
            params.extend(role_ids)
        sql = f"""
            SELECT
                MAX(COALESCE(can_view, 0)) AS can_view,
                MAX(COALESCE(can_edit, 0)) AS can_edit,
                MAX(COALESCE(can_share, 0)) AS can_share
            FROM dashboard_permissions
            WHERE dashboard_id=?
              AND ((subject_type='USER' AND subject_id=?){role_clause})
        """
        row = self.db.execute(sql, params).fetchone()
        if not row:
            return {"can_view": 0, "can_edit": 0, "can_share": 0}
        return {
            "can_view": int(row["can_view"] or 0),
            "can_edit": int(row["can_edit"] or 0),
            "can_share": int(row["can_share"] or 0),
        }

    def can_view(self, dashboard_id, user_id=None, roles=None):
        roles = roles or self.roles()
        user_id = user_id or self.user_id()
        if self.is_admin(roles):
            return True
        owner_id = self._owner_id(dashboard_id)
        if owner_id and user_id and owner_id == user_id:
            return True
        role_ids = self.role_ids_for_names(roles)
        perms = self._permission_summary(dashboard_id, user_id, role_ids)
        return bool(perms.get("can_view"))

    def can_edit(self, dashboard_id, user_id=None, roles=None):
        roles = roles or self.roles()
        user_id = user_id or self.user_id()
        if self.is_admin(roles):
            return True
        owner_id = self._owner_id(dashboard_id)
        if owner_id and user_id and owner_id == user_id:
            return True
        role_ids = self.role_ids_for_names(roles)
        perms = self._permission_summary(dashboard_id, user_id, role_ids)
        return bool(perms.get("can_edit"))

    def can_share(self, dashboard_id, user_id=None, roles=None):
        roles = roles or self.roles()
        user_id = user_id or self.user_id()
        if self.is_admin(roles):
            return True
        owner_id = self._owner_id(dashboard_id)
        if owner_id and user_id and owner_id == user_id:
            return True
        role_ids = self.role_ids_for_names(roles)
        perms = self._permission_summary(dashboard_id, user_id, role_ids)
        return bool(perms.get("can_share"))

    def list_permissions(self, dashboard_id):
        rows = self.db.execute(
            "SELECT * FROM dashboard_permissions WHERE dashboard_id=? ORDER BY perm_id DESC",
            (int(dashboard_id),),
        ).fetchall()
        return [dict(r) for r in rows]

    def add_permission(self, dashboard_id, subject_type, subject_id, can_view, can_edit, can_share):
        self.db.execute(
            """
            INSERT OR REPLACE INTO dashboard_permissions (
                dashboard_id, subject_type, subject_id,
                can_view, can_edit, can_share, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                int(dashboard_id),
                str(subject_type).upper(),
                int(subject_id),
                1 if can_view else 0,
                1 if can_edit else 0,
                1 if can_share else 0,
            ),
        )
        self.db.commit()

    def delete_permission(self, perm_id):
        self.db.execute("DELETE FROM dashboard_permissions WHERE perm_id=?", (int(perm_id),))
        self.db.commit()
