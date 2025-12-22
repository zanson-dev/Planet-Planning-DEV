from datetime import datetime, timedelta


def _utcnow():
    return datetime.utcnow().replace(microsecond=0)


def _iso(dt):
    return dt.isoformat()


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


def _safe_scalar(db, sql, params=(), fallback=0):
    try:
        row = db.execute(sql, params).fetchone()
        if not row:
            return fallback
        val = row[0]
        return val if val is not None else fallback
    except Exception:
        return fallback


def _month_start(dt):
    return dt.replace(day=1, hour=0, minute=0, second=0)


def _week_start(dt):
    return (dt - timedelta(days=dt.weekday())).replace(hour=0, minute=0, second=0)


def _series_default(points):
    return [{"label": str(i + 1), "value": 0} for i in range(points)]


def revenue_month(db):
    if not _table_exists(db, "budget"):
        return {"value": 0, "delta": 0}
    value_col = "expected_revenue" if _column_exists(db, "budget", "expected_revenue") else "total_amount"
    created_col = "created_at" if _column_exists(db, "budget", "created_at") else None
    now = _utcnow()
    this_start = _month_start(now)
    last_start = _month_start(this_start - timedelta(days=1))
    if created_col:
        this_val = _safe_scalar(
            db,
            f"SELECT SUM(COALESCE({value_col}, 0)) FROM budget WHERE date({created_col}) >= date(?)",
            (_iso(this_start),),
        )
        last_val = _safe_scalar(
            db,
            f"SELECT SUM(COALESCE({value_col}, 0)) FROM budget WHERE date({created_col}) >= date(?) AND date({created_col}) < date(?)",
            (_iso(last_start), _iso(this_start)),
        )
    else:
        this_val = _safe_scalar(db, f"SELECT SUM(COALESCE({value_col}, 0)) FROM budget")
        last_val = 0
    delta = (this_val or 0) - (last_val or 0)
    return {"value": float(this_val or 0), "delta": float(delta or 0)}


def tasks_completed_week(db):
    table = "gantt_task" if _table_exists(db, "gantt_task") else "tasks"
    if not _table_exists(db, table):
        return {"value": 0, "delta": 0}
    now = _utcnow()
    this_start = _week_start(now)
    last_start = _week_start(this_start - timedelta(days=1))
    date_expr = "date(COALESCE(updated_at, end, start))" if table == "gantt_task" else "date(COALESCE(updated_at, end_date, start_date))"
    this_val = _safe_scalar(
        db,
        f"""
        SELECT COUNT(*)
          FROM {table}
         WHERE COALESCE(progress, 0) >= 100
           AND {date_expr} >= date(?)
        """,
        (_iso(this_start),),
    )
    last_val = _safe_scalar(
        db,
        f"""
        SELECT COUNT(*)
          FROM {table}
         WHERE COALESCE(progress, 0) >= 100
           AND {date_expr} >= date(?)
           AND {date_expr} < date(?)
        """,
        (_iso(last_start), _iso(this_start)),
    )
    delta = (this_val or 0) - (last_val or 0)
    return {"value": int(this_val or 0), "delta": int(delta or 0)}


def projects_total(db):
    if not _table_exists(db, "project"):
        return {"value": 0, "delta": 0}
    total = _safe_scalar(db, "SELECT COUNT(*) FROM project")
    return {"value": int(total or 0), "delta": 0}


def projects_active(db):
    if not _table_exists(db, "project"):
        return {"value": 0, "delta": 0}
    if _column_exists(db, "project", "archive_id"):
        total = _safe_scalar(db, "SELECT COUNT(*) FROM project WHERE archive_id IS NULL")
    else:
        total = _safe_scalar(db, "SELECT COUNT(*) FROM project")
    return {"value": int(total or 0), "delta": 0}


def tasks_completed_series(db, *, period="day", points=12):
    points = max(3, min(int(points or 12), 60))
    table = "gantt_task" if _table_exists(db, "gantt_task") else "tasks"
    if not _table_exists(db, table):
        return _series_default(points)
    date_expr = "date(COALESCE(updated_at, end, start))" if table == "gantt_task" else "date(COALESCE(updated_at, end_date, start_date))"
    now = _utcnow()
    if period == "month":
        start = (now.replace(day=1) - timedelta(days=points * 31)).replace(day=1)
        fmt = "%Y-%m"
        group_expr = "substr({}, 1, 7)".format(date_expr)
    elif period == "week":
        start = now - timedelta(days=points * 7)
        fmt = "%Y-%W"
        group_expr = "strftime('%Y-%W', {})".format(date_expr)
    else:
        start = now - timedelta(days=points - 1)
        fmt = "%Y-%m-%d"
        group_expr = date_expr

    rows = []
    try:
        rows = db.execute(
            f"""
            SELECT {group_expr} AS bucket, COUNT(*) AS count
              FROM {table}
             WHERE COALESCE(progress, 0) >= 100
               AND {date_expr} >= date(?)
             GROUP BY bucket
            """,
            (_iso(start),),
        ).fetchall()
    except Exception:
        rows = []
    counts = {str(r["bucket"]): int(r["count"] or 0) for r in rows}
    series = []
    for i in range(points):
        if period == "month":
            dt = (start.replace(day=1) + timedelta(days=i * 31)).replace(day=1)
        elif period == "week":
            dt = start + timedelta(days=i * 7)
        else:
            dt = start + timedelta(days=i)
        label = dt.strftime(fmt)
        series.append({"label": label, "value": counts.get(label, 0)})
    return series


def revenue_series(db, *, points=12):
    points = max(3, min(int(points or 12), 60))
    if not _table_exists(db, "budget"):
        return _series_default(points)
    value_col = "expected_revenue" if _column_exists(db, "budget", "expected_revenue") else "total_amount"
    created_col = "created_at" if _column_exists(db, "budget", "created_at") else None
    if not created_col:
        return _series_default(points)
    now = _utcnow()
    start = (now.replace(day=1) - timedelta(days=points * 31)).replace(day=1)
    rows = []
    try:
        rows = db.execute(
            f"""
            SELECT substr({created_col}, 1, 7) AS bucket,
                   SUM(COALESCE({value_col}, 0)) AS total
              FROM budget
             WHERE date({created_col}) >= date(?)
             GROUP BY bucket
            """,
            (_iso(start),),
        ).fetchall()
    except Exception:
        rows = []
    totals = {str(r["bucket"]): float(r["total"] or 0) for r in rows}
    series = []
    for i in range(points):
        dt = (start + timedelta(days=i * 31)).replace(day=1)
        label = dt.strftime("%Y-%m")
        series.append({"label": label, "value": totals.get(label, 0)})
    return series


def get_metric(db, key, options=None):
    options = options or {}
    if key == "metrics.revenue_month":
        return revenue_month(db)
    if key == "metrics.tasks_completed_week":
        return tasks_completed_week(db)
    if key == "metrics.projects_total":
        return projects_total(db)
    if key == "metrics.projects_active":
        return projects_active(db)
    return {"value": 0, "delta": 0}


def get_series(db, key, *, period="day", points=12):
    if key == "metrics.revenue_month":
        return revenue_series(db, points=points)
    if key in ("metrics.tasks_completed_week", "metrics.tasks_completed"):
        return tasks_completed_series(db, period=period, points=points)
    return _series_default(points)
