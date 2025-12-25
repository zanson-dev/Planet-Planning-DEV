import os
import sys

# Ensure repository root is on sys.path so root-level packages (e.g. `invoices/`) can be imported
# even when running from within the `app/` directory.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if REPO_ROOT not in sys.path:
    sys.path.append(REPO_ROOT)
APP_DIR = os.path.abspath(os.path.dirname(__file__))
if APP_DIR not in sys.path:
    sys.path.append(APP_DIR)

def _require_expected_python() -> None:
    venv_dir = os.getenv("VENV_DIR") or os.path.join(REPO_ROOT, ".venv")
    venv_py = os.path.join(venv_dir, "Scripts", "python.exe")
    if not os.path.exists(venv_py):
        venv_py = os.path.join(venv_dir, "bin", "python")

    if os.path.exists(venv_py):
        if os.path.realpath(sys.executable) != os.path.realpath(venv_py):
            if os.getenv("ALLOW_NON_VENV") != "1":
                raise RuntimeError(
                    "Wrong Python interpreter. Expected venv at "
                    f"{venv_py}. Set ALLOW_NON_VENV=1 to bypass."
                )

_require_expected_python()

import sqlite3
from flask import Flask, current_app, g, render_template, redirect, session,jsonify, request, abort
from datetime import datetime

from invoice_config import configure_invoice
from scaffold.blueprints import register_blueprints
from scaffold.api import register_scaffold_api
from scaffold.context import register_context_processors
from scaffold.health import register_healthcheck
from scaffold.navigation import load_navigation_live
from scaffold.permissions import filter_nav
from scaffold.router import register_scaffold_router
from database.iData import init_database
from database.lifecycle import open_db, close_db
from realtime.socket import init_socket
from context_engine import set_context
import yaml



from config import DB_FILE, ENABLE_WORKERS, SERVER_GATE
from scripts.validateYAML import validate_nav

import time
import hashlib

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = os.getenv("SECRET_KEY", "dev")

    # ---- Invoicing mode (dev/prod) ----
    configure_invoice(app, REPO_ROOT)

    # ---- Project accounting (auto-created per project) ----
    # Production-safe: enabled by default, but can be turned off via env var for manual control.
    app.config["PROJECT_ACCOUNT_AUTO_CREATE"] = (os.getenv("PROJECT_ACCOUNT_AUTO_CREATE") or "1").strip().lower() not in {"0", "false"}
    try:
        app.config["PROJECT_ACCOUNT_START_AT"] = int(os.getenv("PROJECT_ACCOUNT_START_AT") or "5000")
    except Exception:
        app.config["PROJECT_ACCOUNT_START_AT"] = 5000

    # ---- Logging system (audit + operational + UI events) ----
    # Safe by default: sanitizes payloads and never blocks user actions if logging fails.
    app.config["LOGGING_ENABLED"] = (os.getenv("LOGGING_ENABLED") or "1").strip().lower() not in {"0", "false"}
    app.config["LOGGING_MODE"] = (os.getenv("LOGGING_MODE") or ("prod" if app.config["INVOICE_MODE"] == "prod" else "dev")).strip().lower()
    try:
        app.config["LOG_RETENTION_DAYS"] = int(os.getenv("LOG_RETENTION_DAYS") or "180")
    except Exception:
        app.config["LOG_RETENTION_DAYS"] = 180
    app.config["LOG_ASYNC"] = (os.getenv("LOG_ASYNC") or "1").strip().lower() not in {"0", "false"}
    app.config["UI_EVENT_LOGGING_ENABLED"] = (os.getenv("UI_EVENT_LOGGING_ENABLED") or "1").strip().lower() not in {"0", "false"}

    # ---- Database ----
    init_database(DB_FILE)
    app.config["DB_FILE"] = DB_FILE

    @app.before_request
    def _open_db():
        open_db()

    @app.before_request
    def _sync_session_roles():
        if not session.get("user"):
            return

        # Refresh roles occasionally so DB role changes show up without logout/login.
        refresh_seconds = 30
        now = time.time()
        last = float(session.get("_roles_checked_at") or 0)
        if (now - last) < refresh_seconds:
            return
        session["_roles_checked_at"] = now

        user = session.get("user") or {}
        user_id = user.get("user_id") or 0
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return

        from services.user_service import UserService

        try:
            roles = UserService(g.db).get_roles(user_id)
        except Exception:
            return
        session["roles"] = roles
        try:
            user["roles"] = roles
            session["user"] = user
        except Exception:
            pass

    @app.teardown_appcontext
    def _close_db(error=None):
        close_db(error)

    # ---- Socket.IO ----
    socketio = init_socket(app)

    # ---- Scaffold core ----
    register_context_processors(app)
    register_scaffold_api(app)
    register_healthcheck(app)
    register_scaffold_router(app)

    # ---- Application routes ----
    register_blueprints(app)

    # ---- Logging init (must be after DB lifecycle hooks, before first request) ----
    try:
        from logging_system import init_app as init_logging_system

        init_logging_system(app)
    except Exception:
        pass

    if ENABLE_WORKERS and (not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true"):
        try:
            from workers.worker_engine import start_worker

            start_worker()
        except Exception:
            pass

    return app, socketio
