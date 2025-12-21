from datetime import datetime


class DisplayRoutesDAO:
    _UNSET = object()

    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.utcnow().replace(microsecond=0).isoformat()

    def list_all(self):
        return self.db.execute(
            "SELECT * FROM display_routes ORDER BY updated_at DESC, display_id DESC"
        ).fetchall()

    def get(self, display_id):
        return self.db.execute(
            "SELECT * FROM display_routes WHERE display_id=?",
            (int(display_id),),
        ).fetchone()

    def get_by_slug(self, slug):
        return self.db.execute(
            "SELECT * FROM display_routes WHERE route_slug=?",
            (slug,),
        ).fetchone()

    def create(
        self,
        *,
        dashboard_id,
        route_slug,
        title,
        description,
        is_kiosk=1,
        rotation_seconds=None,
        requires_pin=0,
        pin_hash=None,
        created_by_user_id=0,
    ):
        now = self._now()
        cur = self.db.execute(
            """
            INSERT INTO display_routes (
                dashboard_id, route_slug, title, description, is_kiosk,
                rotation_seconds, requires_pin, pin_hash, created_by_user_id,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(dashboard_id),
                route_slug,
                title,
                description or "",
                1 if is_kiosk else 0,
                rotation_seconds,
                1 if requires_pin else 0,
                pin_hash,
                int(created_by_user_id),
                now,
                now,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_fields(self, display_id, **fields):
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
        params.append(int(display_id))
        sql = f"UPDATE display_routes SET {', '.join(updates)}, updated_at=? WHERE display_id=?"
        self.db.execute(sql, params)
        self.db.commit()

    def delete(self, display_id):
        self.db.execute("DELETE FROM display_routes WHERE display_id=?", (int(display_id),))
        self.db.commit()
