from datetime import datetime


class WidgetsDAO:
    _UNSET = object()

    def __init__(self, db):
        self.db = db

    def _now(self):
        return datetime.utcnow().replace(microsecond=0).isoformat()

    def get(self, widget_id):
        return self.db.execute(
            "SELECT * FROM dashboard_widgets WHERE widget_id=?",
            (int(widget_id),),
        ).fetchone()

    def list_for_dashboard(self, dashboard_id, include_hidden=False):
        sql = "SELECT * FROM dashboard_widgets WHERE dashboard_id=?"
        params = [int(dashboard_id)]
        if not include_hidden:
            sql += " AND COALESCE(is_hidden, 0)=0"
        sql += " ORDER BY widget_id ASC"
        return self.db.execute(sql, params).fetchall()

    def create(
        self,
        *,
        dashboard_id,
        widget_type,
        title,
        subtitle,
        position_json,
        options_json,
        refresh_seconds,
        data_source_key,
        is_hidden=0,
    ):
        now = self._now()
        cur = self.db.execute(
            """
            INSERT INTO dashboard_widgets (
                dashboard_id, widget_type, title, subtitle,
                position_json, options_json, refresh_seconds,
                data_source_key, is_hidden, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(dashboard_id),
                widget_type,
                title,
                subtitle or "",
                position_json,
                options_json,
                int(refresh_seconds or 60),
                data_source_key,
                1 if is_hidden else 0,
                now,
                now,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_fields(self, widget_id, **fields):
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
        params.append(int(widget_id))
        sql = f"UPDATE dashboard_widgets SET {', '.join(updates)}, updated_at=? WHERE widget_id=?"
        self.db.execute(sql, params)
        self.db.commit()

    def delete(self, widget_id):
        self.db.execute("DELETE FROM dashboard_widgets WHERE widget_id=?", (int(widget_id),))
        self.db.commit()

    def update_positions(self, dashboard_id, positions):
        now = self._now()
        for item in positions:
            self.db.execute(
                """
                UPDATE dashboard_widgets
                   SET position_json=?, updated_at=?
                 WHERE widget_id=? AND dashboard_id=?
                """,
                (
                    item["position_json"],
                    now,
                    int(item["widget_id"]),
                    int(dashboard_id),
                ),
            )
        self.db.commit()
