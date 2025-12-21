import json
import re
from datetime import datetime

from dao.dashboards_dao import DashboardsDAO
from services.permissions_service import PermissionsService
from services.widgets_service import WidgetsService


def _now():
    return datetime.utcnow().replace(microsecond=0).isoformat()


def _slugify(text):
    base = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return base or "dashboard"


class DashboardsService:
    def __init__(self, db):
        self.db = db
        self.dao = DashboardsDAO(db)
        self.permissions = PermissionsService(db)
        self.widgets = WidgetsService(db)

    def _serialize(self, row):
        data = dict(row)
        data["dashboard_id"] = data.get("dashboard_id") or data.get("id")
        return data

    def _unique_slug(self, base):
        slug = _slugify(base)
        attempt = slug
        idx = 2
        while True:
            row = self.db.execute(
                "SELECT dashboard_id FROM dashboards WHERE slug=?",
                (attempt,),
            ).fetchone()
            if not row:
                return attempt
            attempt = f"{slug}-{idx}"
            idx += 1

    def _audit(self, *, entity_type, entity_id, action, actor_user_id, before=None, after=None):
        try:
            self.dao.insert_audit(
                entity_type=entity_type,
                entity_id=entity_id,
                action=action,
                actor_user_id=actor_user_id,
                before=before,
                after=after,
            )
        except Exception:
            return

    def audit(self, *, entity_type, entity_id, action, actor_user_id, before=None, after=None):
        self._audit(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            actor_user_id=actor_user_id,
            before=before,
            after=after,
        )

    def list_dashboards(self, user_id, roles, include_archived=False):
        rows = self.dao.list_visible(user_id, self.permissions.role_ids_for_names(roles), include_archived)
        out = []
        for row in rows:
            data = self._serialize(row)
            if data.get("is_owner"):
                data["can_view"] = 1
                data["can_edit"] = 1
                data["can_share"] = 1
            out.append(data)
        return out

    def get_dashboard(self, dashboard_id):
        row = self.dao.get(dashboard_id)
        return self._serialize(row) if row else None

    def create_dashboard(self, owner_user_id, payload):
        name = (payload.get("name") or "").strip()
        if not name:
            raise ValueError("Dashboard name required")
        description = payload.get("description") or ""
        theme = payload.get("theme_variant") or "dark-blue"
        slug = self._unique_slug(payload.get("slug") or name)
        dashboard_id = self.dao.create(owner_user_id, name, description, slug, theme_variant=theme)
        self.permissions.add_permission(dashboard_id, "USER", owner_user_id, True, True, True)
        self._audit(
            entity_type="DASHBOARD",
            entity_id=dashboard_id,
            action="CREATE",
            actor_user_id=owner_user_id,
            before=None,
            after={"name": name, "slug": slug},
        )
        return self.get_dashboard(dashboard_id)

    def update_dashboard(self, dashboard_id, patch, actor_user_id):
        dashboard = self.get_dashboard(dashboard_id)
        if not dashboard:
            return None
        fields = {}
        if "name" in patch:
            fields["name"] = (patch.get("name") or "").strip()
        if "description" in patch:
            fields["description"] = patch.get("description") or ""
        if "theme_variant" in patch:
            fields["theme_variant"] = patch.get("theme_variant") or "dark-blue"
        if fields:
            self.dao.update_fields(dashboard_id, **fields)
            self._audit(
                entity_type="DASHBOARD",
                entity_id=dashboard_id,
                action="UPDATE",
                actor_user_id=actor_user_id,
                before=None,
                after=fields,
            )
        return self.get_dashboard(dashboard_id)

    def archive_dashboard(self, dashboard_id, actor_user_id, archived=True):
        self.dao.archive(dashboard_id, 1 if archived else 0)
        self._audit(
            entity_type="DASHBOARD",
            entity_id=dashboard_id,
            action="ARCHIVE" if archived else "RESTORE",
            actor_user_id=actor_user_id,
            before=None,
            after={"is_archived": 1 if archived else 0},
        )

    def delete_dashboard(self, dashboard_id, actor_user_id):
        self.dao.delete(dashboard_id)
        self._audit(
            entity_type="DASHBOARD",
            entity_id=dashboard_id,
            action="DELETE",
            actor_user_id=actor_user_id,
            before=None,
            after=None,
        )

    def duplicate_dashboard(self, dashboard_id, owner_user_id):
        original = self.get_dashboard(dashboard_id)
        if not original:
            return None
        name = f"{original.get('name') or 'Dashboard'} Copy"
        payload = {"name": name, "description": original.get("description") or ""}
        clone = self.create_dashboard(owner_user_id, payload)
        if not clone:
            return None
        widgets = self.widgets.list_widgets(dashboard_id, include_hidden=True)
        for w in widgets:
            self.widgets.create_widget(
                clone["dashboard_id"],
                {
                    "widget_type": w.get("widget_type"),
                    "title": w.get("title"),
                    "subtitle": w.get("subtitle"),
                    "position": w.get("position"),
                    "options": w.get("options"),
                    "refresh_seconds": w.get("refresh_seconds"),
                    "data_source_key": w.get("data_source_key"),
                    "is_hidden": w.get("is_hidden"),
                },
            )
        self._audit(
            entity_type="DASHBOARD",
            entity_id=clone["dashboard_id"],
            action="DUPLICATE",
            actor_user_id=owner_user_id,
            before={"source_id": dashboard_id},
            after={"name": name},
        )
        return clone

    def seed_defaults(self, owner_user_id):
        now = _now()
        dash_one = self.create_dashboard(
            owner_user_id,
            {"name": "Office KPIs", "description": "Shared office metrics"},
        )
        dash_two = self.create_dashboard(
            owner_user_id,
            {"name": "Operations", "description": "Live operations feed"},
        )
        if dash_one:
            self.widgets.create_widget(
                dash_one["dashboard_id"],
                {
                    "widget_type": "kpi_number",
                    "title": "Revenue",
                    "subtitle": f"Updated {now}",
                    "position": {"x": 0, "y": 0, "w": 3, "h": 2},
                    "data_source_key": "metrics.revenue_month",
                    "options": {"show_delta": True, "prefix": "SEK "},
                },
            )
            self.widgets.create_widget(
                dash_one["dashboard_id"],
                {
                    "widget_type": "kpi_number",
                    "title": "Tasks Completed (Week)",
                    "position": {"x": 3, "y": 0, "w": 3, "h": 2},
                    "data_source_key": "metrics.tasks_completed_week",
                },
            )
            self.widgets.create_widget(
                dash_one["dashboard_id"],
                {
                    "widget_type": "project_status_summary",
                    "title": "Project Status",
                    "position": {"x": 6, "y": 0, "w": 6, "h": 3},
                },
            )
            self.widgets.create_widget(
                dash_one["dashboard_id"],
                {
                    "widget_type": "announcement",
                    "title": "Announcement",
                    "subtitle": "All hands",
                    "position": {"x": 0, "y": 2, "w": 6, "h": 2},
                    "options": {"text": "Welcome to the office dashboard."},
                },
            )
        if dash_two:
            self.widgets.create_widget(
                dash_two["dashboard_id"],
                {
                    "widget_type": "task_activity_feed",
                    "title": "Task Activity",
                    "position": {"x": 0, "y": 0, "w": 6, "h": 3},
                },
            )
            self.widgets.create_widget(
                dash_two["dashboard_id"],
                {
                    "widget_type": "gantt_health",
                    "title": "Gantt Health",
                    "position": {"x": 6, "y": 0, "w": 6, "h": 3},
                },
            )
            self.widgets.create_widget(
                dash_two["dashboard_id"],
                {
                    "widget_type": "table",
                    "title": "Overdue Tasks",
                    "position": {"x": 0, "y": 3, "w": 12, "h": 3},
                    "data_source_key": "db.tasks",
                    "options": {
                        "columns": ["name", "end", "assigned_to", "progress"],
                        "sort": {"column": "end", "direction": "asc"},
                        "limit": 12,
                    },
                },
            )
        return {"dashboards": [dash_one, dash_two]}
