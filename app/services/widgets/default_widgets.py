from datetime import datetime


def _metrics_helper(ctx):
    return ctx["helpers"]["metrics"]


def _build_safe_query(ctx):
    return ctx["helpers"]["build_safe_query"](ctx)


def _kpi_number(ctx, options):
    key = ctx.get("data_source_key") or ""
    if not key.startswith("metrics."):
        return {"data": {"value": 0, "delta": 0}, "meta": {"warning": "invalid data source"}}
    metrics = _metrics_helper(ctx)
    metric = metrics.get_metric(ctx["db"], key, options)
    return {"data": metric, "meta": {"source": key}}


def _kpi_trend(ctx, options):
    key = ctx.get("data_source_key") or ""
    if not key.startswith("metrics."):
        return {"data": {"series": []}, "meta": {"warning": "invalid data source"}}
    metrics = _metrics_helper(ctx)
    period = options.get("period") or "day"
    points = options.get("points") or 12
    series = metrics.get_series(ctx["db"], key, period=period, points=points)
    if options.get("show_avg"):
        avg = sum(p["value"] for p in series) / max(1, len(series))
    else:
        avg = None
    return {"data": {"series": series, "avg": avg}, "meta": {"source": key, "period": period}}


def _table_widget(ctx, options):
    key = ctx.get("data_source_key") or ""
    if not key.startswith("db."):
        return {"data": {"columns": [], "rows": []}, "meta": {"warning": "invalid data source"}}
    sql, params, columns = _build_safe_query(ctx)(key, options)
    rows = ctx["db"].execute(sql, params).fetchall()
    return {
        "data": {"columns": columns, "rows": [dict(r) for r in rows]},
        "meta": {"source": key, "count": len(rows)},
    }


def _project_status_summary(ctx, options):
    summary = ctx["helpers"]["project_status_summary"](ctx["db"], options)
    return {"data": summary, "meta": {"source": "project_status"}}


def _task_activity_feed(ctx, options):
    feed = ctx["helpers"]["task_activity_feed"](ctx["db"], options)
    return {"data": {"items": feed}, "meta": {"source": "audit"}}


def _gantt_health(ctx, options):
    health = ctx["helpers"]["gantt_health"](ctx["db"], options)
    return {"data": health, "meta": {"source": "gantt_task"}}


def _text_announcement(ctx, options):
    text = options.get("text") or ""
    return {"data": {"text": text}, "meta": {"format": "markdown-lite"}}


def _clock_focus(ctx, options):
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    focus = ctx["helpers"]["today_focus"](ctx["db"], options)
    return {"data": {"now": now, "focus": focus}, "meta": {"source": "gantt_task"}}


WIDGETS = [
    {
        "key": "kpi_number",
        "name": "KPI Number",
        "category": "KPI",
        "default_size": {"w": 3, "h": 2},
        "config_schema": {
            "number_format": {"type": "string", "default": "0,0"},
            "prefix": {"type": "string", "default": ""},
            "suffix": {"type": "string", "default": ""},
            "thresholds": {"type": "object", "default": {}},
            "show_delta": {"type": "boolean", "default": True},
        },
        "default_options": {"show_delta": True},
        "default_data_source_key": "metrics.revenue_month",
        "resolver": _kpi_number,
        "renderer_hint": "number",
        "permissions_needed": [],
    },
    {
        "key": "kpi_trend",
        "name": "KPI Trend Line",
        "category": "KPI",
        "default_size": {"w": 4, "h": 2},
        "config_schema": {
            "period": {"type": "string", "default": "day", "enum": ["day", "week", "month"]},
            "points": {"type": "integer", "default": 12},
            "smooth": {"type": "boolean", "default": False},
            "show_avg": {"type": "boolean", "default": True},
        },
        "default_options": {"period": "day", "points": 12, "show_avg": True},
        "default_data_source_key": "metrics.tasks_completed_week",
        "resolver": _kpi_trend,
        "renderer_hint": "line",
        "permissions_needed": [],
    },
    {
        "key": "table",
        "name": "Table",
        "category": "Custom",
        "default_size": {"w": 6, "h": 4},
        "config_schema": {
            "table": {"type": "string", "default": "projects"},
            "columns": {"type": "array", "default": []},
            "filters": {"type": "array", "default": []},
            "sort": {"type": "object", "default": {"column": "create_date", "direction": "desc"}},
            "limit": {"type": "integer", "default": 20},
        },
        "default_options": {"table": "projects", "limit": 20},
        "default_data_source_key": "db.projects",
        "resolver": _table_widget,
        "renderer_hint": "table",
        "permissions_needed": [],
    },
    {
        "key": "project_status_summary",
        "name": "Project Status Summary",
        "category": "Projects",
        "default_size": {"w": 4, "h": 3},
        "config_schema": {"include_archived": {"type": "boolean", "default": False}},
        "default_data_source_key": "metrics.projects_active",
        "resolver": _project_status_summary,
        "renderer_hint": "progress",
        "permissions_needed": ["PROJECT_VIEW"],
    },
    {
        "key": "task_activity_feed",
        "name": "Task Activity Feed",
        "category": "Activity",
        "default_size": {"w": 4, "h": 3},
        "config_schema": {
            "scope": {"type": "string", "default": "all"},
            "limit": {"type": "integer", "default": 20},
        },
        "default_data_source_key": "logs.task_activity",
        "resolver": _task_activity_feed,
        "renderer_hint": "text",
        "permissions_needed": ["PROJECT_VIEW"],
    },
    {
        "key": "gantt_health",
        "name": "Gantt Health",
        "category": "Projects",
        "default_size": {"w": 4, "h": 3},
        "config_schema": {"project_id": {"type": "integer", "default": 0}},
        "default_data_source_key": "db.tasks",
        "resolver": _gantt_health,
        "renderer_hint": "progress",
        "permissions_needed": ["PROJECT_VIEW"],
    },
    {
        "key": "announcement",
        "name": "Text / Announcement",
        "category": "Custom",
        "default_size": {"w": 4, "h": 2},
        "config_schema": {"text": {"type": "string", "default": ""}},
        "default_data_source_key": "custom.text",
        "resolver": _text_announcement,
        "renderer_hint": "text",
        "permissions_needed": [],
    },
    {
        "key": "clock_focus",
        "name": "Clock + Today Focus",
        "category": "Activity",
        "default_size": {"w": 3, "h": 2},
        "config_schema": {},
        "default_data_source_key": "metrics.tasks_completed_week",
        "resolver": _clock_focus,
        "renderer_hint": "text",
        "permissions_needed": [],
    },
]

