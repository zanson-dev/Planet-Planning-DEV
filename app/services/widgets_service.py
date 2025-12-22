import importlib
import json
import pkgutil
import re
from datetime import datetime

from dao.dashboards_dao import DashboardsDAO
from dao.widgets_dao import WidgetsDAO
from services import metrics_service
from services.permissions_service import PermissionsService


SAFE_TABLES = {
    "projects": {
        "table": "project",
        "columns": [
            "project_id",
            "project",
            "description",
            "create_date",
            "update_date",
            "current_status_id",
            "archive_id",
        ],
    },
    "tasks": {
        "table": "gantt_task",
        "columns": [
            "task_id",
            "project_id",
            "name",
            "start",
            "end",
            "progress",
            "assigned_to",
            "updated_at",
            "type",
            "start_date",
            "end_date",
            "assignee",
            "status",
            "id",
        ],
    },
    "issues": {
        "table": "issues",
        "columns": [
            "issue_id",
            "issue_title",
            "issue_description",
            "issue_date",
            "issue_owner",
            "issue_status",
        ],
    },
    "budget_items": {
        "table": "budget_item",
        "columns": [
            "budget_item_id",
            "budget_id",
            "item_name",
            "category",
            "quantity",
            "unit_cost",
            "line_total",
        ],
    },
}

# TODO: Add approved external data connectors with explicit opt-in + audit gates.

def _now():
    return datetime.utcnow().replace(microsecond=0).isoformat()


def _parse_json(text, fallback):
    if text in (None, ""):
        return fallback
    try:
        return json.loads(text)
    except Exception:
        return fallback


def _table_exists(db, name):
    try:
        row = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (name,),
        ).fetchone()
        return bool(row)
    except Exception:
        return False


def _column_exists(db, table, column):
    try:
        cols = {r["name"] for r in db.execute(f"PRAGMA table_info({table})").fetchall()}
        return column in cols
    except Exception:
        return False


def _safe_int(value, fallback=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


def _sanitize_text(value, max_len=200):
    if value is None:
        return ""
    text = str(value).strip()
    if len(text) > max_len:
        return text[: max_len - 3].strip() + "..."
    return text


def _validate_schema(schema, options):
    schema = schema or {}
    options = options or {}
    cleaned = {}
    for key, spec in schema.items():
        if not isinstance(spec, dict):
            continue
        required = bool(spec.get("required"))
        default = spec.get("default")
        value = options.get(key, default)
        if value is None and required:
            raise ValueError(f"Missing required option: {key}")
        if value is None:
            continue
        expected = spec.get("type")
        if expected == "string":
            value = str(value)
            enum = spec.get("enum")
            if enum and value not in enum:
                value = enum[0]
        elif expected == "number":
            try:
                value = float(value)
            except (TypeError, ValueError):
                value = float(default or 0)
        elif expected == "integer":
            value = _safe_int(value, _safe_int(default, 0))
        elif expected == "boolean":
            value = bool(value)
        elif expected == "array":
            if not isinstance(value, list):
                value = list(value) if value is not None else []
        elif expected == "object":
            if not isinstance(value, dict):
                value = {}
        cleaned[key] = value
    return cleaned


def _normalize_position(position):
    pos = position or {}
    x = _safe_int(pos.get("x"), 0)
    y = _safe_int(pos.get("y"), 0)
    w = max(1, _safe_int(pos.get("w"), 3))
    h = max(1, _safe_int(pos.get("h"), 2))
    return {"x": x, "y": y, "w": w, "h": h}


def _build_safe_query(ctx):
    db = ctx.get("db")

    def _inner(data_source_key, options):
        options = options or {}
        key = (data_source_key or "").strip()
        table_key = key.split("db.", 1)[1] if key.startswith("db.") else options.get("table")
        table_key = str(table_key or "").strip()
        if not table_key or table_key not in SAFE_TABLES:
            raise ValueError("Unknown data source")
        table_spec = SAFE_TABLES[table_key]
        table = table_spec["table"]
        if table == "gantt_task" and db and not _table_exists(db, "gantt_task") and _table_exists(db, "tasks"):
            table = "tasks"
        if db and not _table_exists(db, table):
            raise ValueError("Table not available")
        allowed = list(table_spec["columns"])
        if db:
            try:
                existing = {r["name"] for r in db.execute(f"PRAGMA table_info({table})").fetchall()}
                allowed = [c for c in allowed if c in existing]
            except Exception:
                pass

        columns = options.get("columns") or allowed[:5]
        if isinstance(columns, str):
            columns = [c.strip() for c in columns.split(",") if c.strip()]
        columns = [c for c in columns if c in allowed]
        if not columns:
            columns = allowed[:3]

        where = []
        params = []
        filters = options.get("filters") or []
        if isinstance(filters, dict):
            filters = [filters]
        for f in filters:
            if not isinstance(f, dict):
                continue
            col = f.get("column")
            if col not in allowed:
                continue
            op = str(f.get("op") or "eq").lower()
            value = f.get("value")
            if op == "eq":
                where.append(f"{col}=?")
                params.append(value)
            elif op == "neq":
                where.append(f"{col}<>?")
                params.append(value)
            elif op == "gt":
                where.append(f"{col}>?")
                params.append(value)
            elif op == "gte":
                where.append(f"{col}>=?")
                params.append(value)
            elif op == "lt":
                where.append(f"{col}<?")
                params.append(value)
            elif op == "lte":
                where.append(f"{col}<=?")
                params.append(value)
            elif op == "contains":
                where.append(f"{col} LIKE ?")
                params.append(f"%{value}%")
            elif op in ("in", "not_in"):
                if not isinstance(value, list):
                    continue
                placeholders = ",".join("?" for _ in value)
                where.append(f"{col} {'NOT IN' if op == 'not_in' else 'IN'} ({placeholders})")
                params.extend(value)

        sql = f"SELECT {', '.join(columns)} FROM {table}"
        if where:
            sql += " WHERE " + " AND ".join(where)

        sort = options.get("sort") or {}
        sort_col = sort.get("column")
        sort_dir = str(sort.get("direction") or "desc").lower()
        if sort_col in allowed and sort_dir in ("asc", "desc"):
            sql += f" ORDER BY {sort_col} {sort_dir.upper()}"

        limit = _safe_int(options.get("limit"), 20)
        limit = max(1, min(limit, 200))
        sql += " LIMIT ?"
        params.append(limit)
        return sql, params, columns

    return _inner


def _project_status_summary(db, options):
    if not _table_exists(db, "project"):
        return {"planned": 0, "started": 0, "not_planned": 0}
    include_archived = bool(options.get("include_archived"))
    where = "" if include_archived else "WHERE archive_id IS NULL"
    rows = []
    if _table_exists(db, "project_status") and _column_exists(db, "project", "current_status_id"):
        rows = db.execute(
            f"""
            SELECT ps.status_name AS name, COUNT(*) AS count
              FROM project p
              LEFT JOIN project_status ps ON ps.status_id = p.current_status_id
              {where}
             GROUP BY ps.status_name
            """
        ).fetchall()
    else:
        rows = db.execute(f"SELECT NULL AS name, COUNT(*) AS count FROM project {where}").fetchall()
    buckets = {"planned": 0, "started": 0, "not_planned": 0}
    for r in rows:
        name = (r["name"] or "").lower()
        if "plan" in name:
            buckets["planned"] += int(r["count"] or 0)
        elif "start" in name or "progress" in name or "active" in name:
            buckets["started"] += int(r["count"] or 0)
        else:
            buckets["not_planned"] += int(r["count"] or 0)
    if sum(buckets.values()) == 0:
        total = db.execute(f"SELECT COUNT(*) AS count FROM project {where}").fetchone()
        buckets["not_planned"] = int((total or {}).get("count") or 0)
    return buckets


def _task_activity_feed(db, options):
    limit = max(5, min(_safe_int(options.get("limit"), 20), 50))
    if _table_exists(db, "audit_log"):
        rows = db.execute(
            """
            SELECT created_at, action, entity_type, entity_id, route
              FROM audit_log
             WHERE entity_type LIKE '%task%' OR action LIKE '%task%'
             ORDER BY created_at DESC
             LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            {
                "timestamp": r["created_at"],
                "action": r["action"],
                "entity_type": r["entity_type"],
                "entity_id": r["entity_id"],
                "route": r["route"],
            }
            for r in rows
        ]
    if _table_exists(db, "gantt_task"):
        rows = db.execute(
            """
            SELECT task_id, name, updated_at, project_id, progress
              FROM gantt_task
             ORDER BY COALESCE(updated_at, end, start) DESC
             LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            {
                "timestamp": r["updated_at"],
                "action": "task.updated",
                "entity_type": "gantt_task",
                "entity_id": r["task_id"],
                "route": None,
                "summary": f"{r['name']} ({int(r['progress'] or 0)}%)",
                "project_id": r["project_id"],
            }
            for r in rows
        ]
    return []


def _gantt_health(db, options):
    if not _table_exists(db, "gantt_task"):
        return {"missing_dates": 0, "unassigned": 0, "overlaps": 0}
    project_id = options.get("project_id")
    params = []
    where = ""
    if project_id:
        where = "WHERE project_id=?"
        params.append(int(project_id))
    rows = db.execute(
        f"""
        SELECT task_id, project_id, name, start, end, assigned_to
          FROM gantt_task
          {where}
        """,
        params,
    ).fetchall()
    missing_dates = 0
    unassigned = 0
    overlaps = 0
    by_project = {}
    for r in rows:
        start = r["start"]
        end = r["end"]
        if not start or not end:
            missing_dates += 1
        if not (r["assigned_to"] or "").strip():
            unassigned += 1
        pid = r["project_id"]
        by_project.setdefault(pid, []).append(r)
    for pid, tasks in by_project.items():
        tasks = sorted(tasks, key=lambda t: str(t["start"] or ""))
        for i in range(1, len(tasks)):
            prev = tasks[i - 1]
            cur = tasks[i]
            if prev["end"] and cur["start"] and str(cur["start"]) < str(prev["end"]):
                overlaps += 1
    return {"missing_dates": missing_dates, "unassigned": unassigned, "overlaps": overlaps}


def _today_focus(db, options):
    if not _table_exists(db, "gantt_task"):
        return []
    today = datetime.utcnow().date().isoformat()
    rows = db.execute(
        """
        SELECT task_id, name, end, project_id
          FROM gantt_task
         WHERE date(end)=date(?)
         ORDER BY COALESCE(end, start) ASC
         LIMIT 3
        """,
        (today,),
    ).fetchall()
    return [
        {"task_id": r["task_id"], "name": r["name"], "end": r["end"], "project_id": r["project_id"]}
        for r in rows
    ]


class WidgetRegistry:
    def __init__(self):
        self._specs = {}

    def register(self, spec):
        if not isinstance(spec, dict):
            return
        key = str(spec.get("key") or "").strip()
        if not key:
            return
        self._specs[key] = spec

    def get(self, key):
        return self._specs.get(key)

    def all(self):
        return list(self._specs.values())

    def payload(self):
        payload = []
        for spec in self._specs.values():
            payload.append(
                {
                    "key": spec.get("key"),
                    "name": spec.get("name"),
                    "category": spec.get("category"),
                    "default_size": spec.get("default_size"),
                    "config_schema": spec.get("config_schema"),
                    "renderer_hint": spec.get("renderer_hint"),
                    "permissions_needed": spec.get("permissions_needed") or [],
                    "default_data_source_key": spec.get("default_data_source_key"),
                    "default_options": spec.get("default_options") or {},
                }
            )
        return payload


_REGISTRY = None


def _load_registry():
    global _REGISTRY
    if _REGISTRY is not None:
        return _REGISTRY
    registry = WidgetRegistry()
    try:
        pkg = importlib.import_module("services.widgets")
        for mod in pkgutil.iter_modules(pkg.__path__, pkg.__name__ + "."):
            try:
                module = importlib.import_module(mod.name)
            except Exception:
                continue
            widgets = getattr(module, "WIDGETS", None)
            if not widgets:
                continue
            for spec in widgets:
                registry.register(spec)
    except Exception:
        pass
    _REGISTRY = registry
    return registry


class WidgetsService:
    def __init__(self, db):
        self.db = db
        self.dao = WidgetsDAO(db)
        self.dashboards = DashboardsDAO(db)
        self.permissions = PermissionsService(db)
        self.registry = _load_registry()

    def _serialize(self, row):
        data = dict(row)
        data["position"] = _parse_json(data.get("position_json"), {})
        data["options"] = _parse_json(data.get("options_json"), {})
        return data

    def list_widgets(self, dashboard_id, include_hidden=False):
        rows = self.dao.list_for_dashboard(dashboard_id, include_hidden=include_hidden)
        return [self._serialize(r) for r in rows]

    def get_widget(self, widget_id):
        row = self.dao.get(widget_id)
        return self._serialize(row) if row else None

    def registry_payload(self):
        return self.registry.payload()

    def create_widget(self, dashboard_id, payload):
        widget_type = str(payload.get("widget_type") or "").strip()
        spec = self.registry.get(widget_type)
        if not spec:
            raise ValueError("Unknown widget type")
        title = _sanitize_text(payload.get("title") or spec.get("name") or "Widget", 80)
        subtitle = _sanitize_text(payload.get("subtitle") or "", 120)
        position = _normalize_position(payload.get("position") or spec.get("default_size") or {})
        data_source_key = (
            payload.get("data_source_key")
            or spec.get("default_data_source_key")
            or "metrics.projects_total"
        )
        options = payload.get("options") or spec.get("default_options") or {}
        options = _validate_schema(spec.get("config_schema"), options)
        refresh_seconds = max(10, _safe_int(payload.get("refresh_seconds"), 60))
        widget_id = self.dao.create(
            dashboard_id=dashboard_id,
            widget_type=widget_type,
            title=title,
            subtitle=subtitle,
            position_json=json.dumps(position),
            options_json=json.dumps(options),
            refresh_seconds=refresh_seconds,
            data_source_key=data_source_key,
            is_hidden=_safe_int(payload.get("is_hidden"), 0),
        )
        return self.get_widget(widget_id)

    def update_widget(self, widget_id, patch):
        widget = self.get_widget(widget_id)
        if not widget:
            return None
        spec = self.registry.get(widget.get("widget_type"))
        options = widget.get("options") or {}
        if "options" in patch and spec:
            merged = dict(options)
            merged.update(patch.get("options") or {})
            options = _validate_schema(spec.get("config_schema"), merged)
        position = widget.get("position") or {}
        if "position" in patch:
            position = _normalize_position(patch.get("position") or {})
        fields = {
            "title": _sanitize_text(patch.get("title"), 80) if "title" in patch else WidgetsDAO._UNSET,
            "subtitle": _sanitize_text(patch.get("subtitle"), 120) if "subtitle" in patch else WidgetsDAO._UNSET,
            "position_json": json.dumps(position) if "position" in patch else WidgetsDAO._UNSET,
            "options_json": json.dumps(options) if "options" in patch else WidgetsDAO._UNSET,
            "refresh_seconds": max(10, _safe_int(patch.get("refresh_seconds"), 60))
            if "refresh_seconds" in patch
            else WidgetsDAO._UNSET,
            "data_source_key": patch.get("data_source_key") if "data_source_key" in patch else WidgetsDAO._UNSET,
            "is_hidden": _safe_int(patch.get("is_hidden")) if "is_hidden" in patch else WidgetsDAO._UNSET,
        }
        self.dao.update_fields(widget_id, **fields)
        return self.get_widget(widget_id)

    def delete_widget(self, widget_id):
        self.dao.delete(widget_id)

    def duplicate_widget(self, widget_id):
        widget = self.get_widget(widget_id)
        if not widget:
            return None
        payload = {
            "widget_type": widget.get("widget_type"),
            "title": f"{widget.get('title') or 'Widget'} Copy",
            "subtitle": widget.get("subtitle"),
            "position": widget.get("position"),
            "options": widget.get("options"),
            "refresh_seconds": widget.get("refresh_seconds"),
            "data_source_key": widget.get("data_source_key"),
            "is_hidden": widget.get("is_hidden"),
        }
        return self.create_widget(widget.get("dashboard_id"), payload)

    def reorder_widgets(self, dashboard_id, positions):
        cleaned = []
        for item in positions:
            if not isinstance(item, dict):
                continue
            wid = item.get("widget_id")
            pos = _normalize_position(item.get("position"))
            cleaned.append({"widget_id": wid, "position_json": json.dumps(pos)})
        self.dao.update_positions(dashboard_id, cleaned)

    def resolve_widget_data(self, widget_id, dashboard_id, user_id, roles, context=None):
        widget = self.get_widget(widget_id)
        if not widget or int(widget.get("dashboard_id") or 0) != int(dashboard_id):
            raise ValueError("Widget not found")
        if not self.permissions.can_view(dashboard_id, user_id=user_id, roles=roles):
            raise PermissionError("Not allowed")
        spec = self.registry.get(widget.get("widget_type"))
        if not spec:
            raise ValueError("Unknown widget type")
        required = spec.get("permissions_needed") or []
        if required and not self.permissions.has_permissions(required, user_id=user_id, roles=roles):
            raise PermissionError("Missing permissions")
        context = context or {}
        resolver = spec.get("resolver")
        if not callable(resolver):
            raise ValueError("Widget resolver missing")
        payload = resolver(
            {
                "db": self.db,
                "widget": widget,
                "dashboard_id": dashboard_id,
                "user_id": user_id,
                "roles": roles,
                "data_source_key": widget.get("data_source_key"),
                "context": context,
                "helpers": {
                    "metrics": metrics_service,
                    "build_safe_query": _build_safe_query,
                    "project_status_summary": _project_status_summary,
                    "task_activity_feed": _task_activity_feed,
                    "gantt_health": _gantt_health,
                    "today_focus": _today_focus,
                },
            },
            widget.get("options") or {},
        )
        if not isinstance(payload, dict):
            payload = {"data": payload}
        payload.setdefault("meta", {})
        payload["generated_at"] = _now()
        return payload


def default_widget_specs():
    registry = _load_registry()
    return registry.payload()
