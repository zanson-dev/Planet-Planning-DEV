import sqlite3

from flask import current_app, g, has_app_context

from config import DB_FILE
from context_engine import set_context
from scaffold.diagnostics import record_current_warning


def _log_db_warning(message: str, exc: Exception | None = None) -> None:
    if not has_app_context():
        return
    record_current_warning("RUNTIME_WARNINGS", "database_lifecycle", exc or message)
    if exc is None:
        current_app.logger.warning("[DatabaseLifecycle] %s", message)
        return
    current_app.logger.warning("[DatabaseLifecycle] %s: %s", message, exc)


def open_db():
    if hasattr(g, "db"):
        return g.db

    g.db = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=5.0)
    g.db.row_factory = sqlite3.Row
    try:
        g.db.execute("PRAGMA busy_timeout = 5000")
    except Exception as exc:
        _log_db_warning("Failed to apply PRAGMA busy_timeout", exc)
    set_context("db", g.db)
    return g.db


def close_db(error=None):
    db = getattr(g, "db", None)
    if db is None:
        return
    try:
        db.close()
    finally:
        try:
            delattr(g, "db")
        except Exception as exc:
            _log_db_warning("Failed to clear request-scoped db handle", exc)
