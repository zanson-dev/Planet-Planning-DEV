import json
from datetime import UTC, datetime


class DashboardsDAO:
    _UNSET = object()

    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.now(UTC).replace(microsecond=0).isoformat()

    def get(self, dashboard_id):
        return self.db.execute(
            "SELECT * FROM dashboards WHERE dashboard_id=?",
            (int(dashboard_id),),
        ).fetchone()

    def list_visible(self, user_id, role_ids=None, include_archived=False):
        role_ids = [int(r) for r in (role_ids or []) if r is not None]
        join_clause = "(p.subject_type='USER' AND p.subject_id=?)"
        params = [int(user_id)]
        if role_ids:
            join_clause += " OR (p.subject_type='ROLE' AND p.subject_id IN ({}) )".format(
                ",".join("?" for _ in role_ids)
            )
            params.extend(role_ids)

        params = [int(user_id)] + params

        sql = f"""
            SELECT
                d.*,
                CASE WHEN d.owner_user_id=? THEN 1 ELSE 0 END AS is_owner,
                MAX(COALESCE(p.can_view, 0)) AS can_view,
                MAX(COALESCE(p.can_edit, 0)) AS can_edit,
                MAX(COALESCE(p.can_share, 0)) AS can_share
            FROM dashboards d
            LEFT JOIN dashboard_permissions p
              ON p.dashboard_id = d.dashboard_id
             AND ({join_clause})
            WHERE (?=1 OR d.is_archived=0)
              AND (d.owner_user_id=? OR p.perm_id IS NOT NULL)
            GROUP BY d.dashboard_id
            ORDER BY d.updated_at DESC, d.dashboard_id DESC
        """
        params.extend([1 if include_archived else 0, int(user_id)])
        return self.db.execute(sql, params).fetchall()

    def create(self, owner_user_id, name, description, slug, theme_variant="dark-blue"):
        now = self._now()
        cur = self.db.execute(
            """
            INSERT INTO dashboards (
                owner_user_id, name, description, slug,
                layout_version, theme_variant, is_archived,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, 1, ?, 0, ?, ?)
            """,
            (
                int(owner_user_id),
                name,
                description or "",
                slug,
                theme_variant or "dark-blue",
                now,
                now,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_fields(self, dashboard_id, **fields):
        updates = []
        params = []
        for key, value in fields.items():
            if value is self._UNSET:
                continue
            updates.append(f"{key}=?")
            params.append(value)
        if not updates:
            return
        params.append(self._now())
        params.append(int(dashboard_id))
        sql = f"UPDATE dashboards SET {', '.join(updates)}, updated_at=? WHERE dashboard_id=?"
        self.db.execute(sql, params)
        self.db.commit()

    def archive(self, dashboard_id, is_archived=1):
        self.db.execute(
            "UPDATE dashboards SET is_archived=?, updated_at=? WHERE dashboard_id=?",
            (1 if is_archived else 0, self._now(), int(dashboard_id)),
        )
        self.db.commit()

    def delete(self, dashboard_id):
        self.db.execute("DELETE FROM dashboards WHERE dashboard_id=?", (int(dashboard_id),))
        self.db.commit()

    def insert_audit(self, *, entity_type, entity_id, action, actor_user_id, before=None, after=None):
        self.db.execute(
            """
            INSERT INTO dashboard_audit_log (
                entity_type, entity_id, action, actor_user_id,
                before_json, after_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(entity_type),
                int(entity_id),
                str(action),
                int(actor_user_id),
                json.dumps(before) if before is not None else None,
                json.dumps(after) if after is not None else None,
                self._now(),
            ),
        )
        self.db.commit()
