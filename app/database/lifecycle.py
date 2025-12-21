import sqlite3

from flask import g

from config import DB_FILE
from context_engine import set_context


def open_db():
    if hasattr(g, "db"):
        return g.db

    g.db = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=5.0)
    g.db.row_factory = sqlite3.Row
    try:
        g.db.execute("PRAGMA busy_timeout = 5000")
    except Exception:
        pass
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
        except Exception:
            pass
