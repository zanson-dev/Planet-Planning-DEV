import os
import sys
from datetime import timedelta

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

<<<<<<< Updated upstream
from flask import Flask, current_app, g, jsonify, render_template, request, session
=======

from flask import Flask, current_app, g, render_template, redirect, session,jsonify, request, abort
>>>>>>> Stashed changes
from datetime import datetime
from werkzeug.exceptions import HTTPException



from invoice_config import configure_invoice
from scaffold.blueprints import register_blueprints
from scaffold.api import register_scaffold_api
from scaffold.context import register_context_processors
from scaffold.diagnostics import record_warning
from scaffold.health import register_healthcheck
from scaffold.navigation import load_navigation_live
from scaffold.permissions import filter_nav
from scaffold.router import register_scaffold_router
from database.iData import init_database
from database.lifecycle import open_db, close_db
from realtime.socket import init_socket, socketio as base_socketio
from context_engine import set_context

import yaml

from config import (
    ALLOW_UNSAFE_WERKZEUG,
    CSRF_ENABLED,
    DB_FILE,
    DEBUG,
    PERMANENT_SESSION_LIFETIME_MINUTES,
<<<<<<< Updated upstream
    CSP_ENABLED,
=======
>>>>>>> Stashed changes
    SECRET_KEY,
    SECURITY_HEADERS_ENABLED,
    SERVER_GATE,
    SERVER_PATH,
    LOGIN_LOCKOUT_SECONDS,
    LOGIN_MAX_ATTEMPTS,
    LOGIN_WINDOW_SECONDS,
<<<<<<< Updated upstream
    MAX_CONTENT_LENGTH,
    PROJECT_DIARY_IMAGE_ALLOWED_TYPES,
    PROJECT_DIARY_IMAGE_MAX_BYTES,
    PROJECT_DIARY_IMAGE_MAX_FILES,
    REQUEST_THROTTLE_LOCKOUT_SECONDS,
    REQUEST_THROTTLE_MAX_ATTEMPTS,
    REQUEST_THROTTLE_WINDOW_SECONDS,
=======
>>>>>>> Stashed changes
    SESSION_COOKIE_HTTPONLY,
    SESSION_COOKIE_NAME,
    SESSION_COOKIE_SAMESITE,
    SESSION_COOKIE_SECURE,
)
from scripts.validateYAML import validate_nav

import time
import hashlib


FEATURE_PROFILES: dict[str, dict[str, bool]] = {
    "default": {},
    "slim": {
        "FEATURE_DASHBOARDS_ENABLED": False,
        "FEATURE_INVOICES_ENABLED": False,
        "FEATURE_PPP_ENABLED": False,
    },
}


def _env_flag(name: str, default: str = "1") -> bool:
    return (os.getenv(name) or default).strip().lower() not in {"0", "false", "off", "no"}


def _feature_flag(name: str, default: str = "1") -> bool:
    raw = os.getenv(name)
    if raw is not None:
        return _env_flag(name, default)

    profile_name = (os.getenv("FEATURE_PROFILE") or "default").strip().lower()
    profile = FEATURE_PROFILES.get(profile_name, FEATURE_PROFILES["default"])
    if name in profile:
        return bool(profile[name])
    return _env_flag(name, default)


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = os.getenv("SECRET_KEY") or SECRET_KEY

    app.config["SECRET_KEY"] = app.secret_key
    if os.getenv("APP_DEBUG") is not None:
        app.config["DEBUG"] = _env_flag("APP_DEBUG", "1" if DEBUG else "0")
    elif os.getenv("DEBUG") is not None:
        app.config["DEBUG"] = _env_flag("DEBUG", "1" if DEBUG else "0")
    else:
        app.config["DEBUG"] = DEBUG
    app.config["ALLOW_UNSAFE_WERKZEUG"] = _env_flag(
        "ALLOW_UNSAFE_WERKZEUG",
        "1" if ALLOW_UNSAFE_WERKZEUG else "0",
    )
    try:
        app.config["SERVER_GATE"] = int(os.getenv("SERVER_GATE", str(SERVER_GATE)))
    except (TypeError, ValueError):
        app.config["SERVER_GATE"] = SERVER_GATE
    app.config["SERVER_PATH"] = os.getenv("SERVER_PATH", SERVER_PATH)
    app.config["SESSION_COOKIE_NAME"] = os.getenv("SESSION_COOKIE_NAME", SESSION_COOKIE_NAME)
    app.config["SESSION_COOKIE_HTTPONLY"] = _env_flag(
        "SESSION_COOKIE_HTTPONLY",
        "1" if SESSION_COOKIE_HTTPONLY else "0",
    )
    app.config["SESSION_COOKIE_SECURE"] = _env_flag(
        "SESSION_COOKIE_SECURE",
        "1" if SESSION_COOKIE_SECURE else "0",
    )
    app.config["SESSION_COOKIE_SAMESITE"] = (os.getenv("SESSION_COOKIE_SAMESITE") or SESSION_COOKIE_SAMESITE or "Lax").strip() or "Lax"
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(
        minutes=max(5, int(os.getenv("PERMANENT_SESSION_LIFETIME_MINUTES", str(PERMANENT_SESSION_LIFETIME_MINUTES))))
    )
    app.config["SESSION_REFRESH_EACH_REQUEST"] = False
    app.config["SECURITY_HEADERS_ENABLED"] = _env_flag(
        "SECURITY_HEADERS_ENABLED",
        "1" if SECURITY_HEADERS_ENABLED else "0",
    )
<<<<<<< Updated upstream
    app.config["CSP_ENABLED"] = _env_flag(
        "CSP_ENABLED",
        "1" if CSP_ENABLED else "0",
    )
=======
>>>>>>> Stashed changes
    app.config["CSRF_ENABLED"] = _env_flag(
        "CSRF_ENABLED",
        "1" if CSRF_ENABLED else "0",
    )
    app.config["LOGIN_MAX_ATTEMPTS"] = max(1, int(os.getenv("LOGIN_MAX_ATTEMPTS", str(LOGIN_MAX_ATTEMPTS))))
    app.config["LOGIN_WINDOW_SECONDS"] = max(30, int(os.getenv("LOGIN_WINDOW_SECONDS", str(LOGIN_WINDOW_SECONDS))))
    app.config["LOGIN_LOCKOUT_SECONDS"] = max(30, int(os.getenv("LOGIN_LOCKOUT_SECONDS", str(LOGIN_LOCKOUT_SECONDS))))
<<<<<<< Updated upstream
    app.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = max(
        1, int(os.getenv("REQUEST_THROTTLE_MAX_ATTEMPTS", str(REQUEST_THROTTLE_MAX_ATTEMPTS)))
    )
    app.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = max(
        30, int(os.getenv("REQUEST_THROTTLE_WINDOW_SECONDS", str(REQUEST_THROTTLE_WINDOW_SECONDS)))
    )
    app.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = max(
        30, int(os.getenv("REQUEST_THROTTLE_LOCKOUT_SECONDS", str(REQUEST_THROTTLE_LOCKOUT_SECONDS)))
    )
    app.config["MAX_CONTENT_LENGTH"] = max(
        1024, int(os.getenv("MAX_CONTENT_LENGTH", str(MAX_CONTENT_LENGTH)))
    )
    app.config["PROJECT_DIARY_IMAGE_MAX_FILES"] = max(
        1, int(os.getenv("PROJECT_DIARY_IMAGE_MAX_FILES", str(PROJECT_DIARY_IMAGE_MAX_FILES)))
    )
    app.config["PROJECT_DIARY_IMAGE_MAX_BYTES"] = max(
        1024, int(os.getenv("PROJECT_DIARY_IMAGE_MAX_BYTES", str(PROJECT_DIARY_IMAGE_MAX_BYTES)))
    )
    allowed_diary_types = os.getenv("PROJECT_DIARY_IMAGE_ALLOWED_TYPES", PROJECT_DIARY_IMAGE_ALLOWED_TYPES)
    app.config["PROJECT_DIARY_IMAGE_ALLOWED_TYPES"] = tuple(
        value.strip().lower() for value in str(allowed_diary_types).split(",") if value.strip()
    ) or ("image/jpeg", "image/png", "image/webp", "image/gif")
=======
>>>>>>> Stashed changes
    app.config["FEATURE_PROFILE"] = (os.getenv("FEATURE_PROFILE") or "default").strip().lower()
    app.config["FEATURE_DASHBOARDS_ENABLED"] = _feature_flag("FEATURE_DASHBOARDS_ENABLED", "1")
    app.config["FEATURE_INVOICES_ENABLED"] = _feature_flag("FEATURE_INVOICES_ENABLED", "1")
    app.config["FEATURE_LOGGING_ENABLED"] = _feature_flag("FEATURE_LOGGING_ENABLED", "1")
    app.config["FEATURE_PPP_ENABLED"] = _feature_flag("FEATURE_PPP_ENABLED", "1")
    app.config["FEATURE_CLIENTS_ENABLED"] = _feature_flag("FEATURE_CLIENTS_ENABLED", "1")
    app.config["ENABLE_WORKERS"] = _env_flag("ENABLE_WORKERS", "1")
    app.config["ENABLE_LOGGING_INIT"] = _env_flag("ENABLE_LOGGING_INIT", "1")
    app.config["ENABLE_DB_INIT"] = _env_flag("ENABLE_DB_INIT", "1")
    app.config["ENABLE_DB_MIGRATIONS"] = _env_flag("ENABLE_DB_MIGRATIONS", "1")
    app.config["ENABLE_SOCKET"] = _env_flag("ENABLE_SOCKET", "1")
    app.config["STARTUP_WARNINGS"] = []
    app.config["RUNTIME_WARNINGS"] = []
    app.debug = app.config["DEBUG"]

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
    app.config["LOGGING_ENABLED"] = app.config["FEATURE_LOGGING_ENABLED"] and _env_flag("LOGGING_ENABLED", "1")
    app.config["LOGGING_MODE"] = (os.getenv("LOGGING_MODE") or ("prod" if app.config["INVOICE_MODE"] == "prod" else "dev")).strip().lower()
    try:
        app.config["LOG_RETENTION_DAYS"] = int(os.getenv("LOG_RETENTION_DAYS") or "180")
    except Exception:
        app.config["LOG_RETENTION_DAYS"] = 180
    app.config["LOG_ASYNC"] = (os.getenv("LOG_ASYNC") or "1").strip().lower() not in {"0", "false"}
    app.config["UI_EVENT_LOGGING_ENABLED"] = (os.getenv("UI_EVENT_LOGGING_ENABLED") or "1").strip().lower() not in {"0", "false"}

    # ---- Database ----
    if app.config["ENABLE_DB_INIT"]:
        init_database(DB_FILE, run_migrations=app.config["ENABLE_DB_MIGRATIONS"])
    else:
        print("[Database] init_database disabled by env flag.")
    app.config["DB_FILE"] = DB_FILE

    @app.before_request
    def _open_db():
        open_db()

    @app.after_request
    def _apply_security_headers(response):
        if app.config.get("SECURITY_HEADERS_ENABLED"):
            response.headers.setdefault("X-Content-Type-Options", "nosniff")
            response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
            response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
            response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
<<<<<<< Updated upstream
            response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
            response.headers.setdefault("Origin-Agent-Cluster", "?1")
            if app.config.get("CSP_ENABLED"):
                response.headers.setdefault(
                    "Content-Security-Policy",
                    "; ".join(
                        [
                            "default-src 'self'",
                            "script-src 'self' 'unsafe-inline' https://cdn.socket.io",
                            "style-src 'self' 'unsafe-inline'",
                            "img-src 'self' data: blob:",
                            "font-src 'self' data:",
                            "connect-src 'self' ws: wss:",
                            "object-src 'none'",
                            "base-uri 'self'",
                            "frame-ancestors 'self'",
                            "form-action 'self'",
                        ]
                    ),
                )
=======
>>>>>>> Stashed changes
        if request.path.startswith("/auth/"):
            response.headers.setdefault("Cache-Control", "no-store")
            response.headers.setdefault("Pragma", "no-cache")
        return response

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

    def _request_prefers_json_errors() -> bool:
        path = request.path or ""
        if path.startswith("/api/") or "/api/" in path:
            return True
        if (request.headers.get("X-Requested-With") or "").lower() == "fetch":
            return True
        if request.is_json:
            return True
        best = request.accept_mimetypes.best_match(["application/json", "text/html"])
        return best == "application/json" and (
            request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]
        )

    def _safe_error_payload(status_code: int, description: str | None = None) -> tuple[str, str]:
        default_messages = {
            400: ("Invalid request", "The request could not be processed."),
            403: ("Access denied", "You do not have permission to access this resource."),
            404: ("Not found", "The requested resource could not be found."),
            413: ("Request too large", "The submitted payload exceeds the allowed size."),
            429: ("Too many requests", "Too many requests were received. Try again shortly."),
            500: ("Server error", "An unexpected error occurred. Try again later."),
        }
        title, fallback = default_messages.get(status_code, ("Request failed", "The request could not be completed."))
        message = fallback
        if description and status_code != 500:
            message = description
        return title, message

    def _render_error(status_code: int, description: str | None = None):
        title, message = _safe_error_payload(status_code, description)
        if _request_prefers_json_errors():
            response = jsonify(
                {
                    "status": "error",
                    "error": title.lower().replace(" ", "_"),
                    "message": message,
                }
            )
            response.status_code = status_code
            return response
        return (
            render_template(
                "error_page.html",
                error_code=status_code,
                error_title=title,
                error_message=message,
            ),
            status_code,
        )

    @app.errorhandler(HTTPException)
    def _handle_http_exception(exc: HTTPException):
        default_description = getattr(exc.__class__, "description", None)
        description = exc.description
        if description == default_description:
            description = None
        return _render_error(exc.code or 500, description)

    @app.errorhandler(Exception)
    def _handle_unexpected_exception(exc: Exception):
        app.logger.exception("Unhandled application error", exc_info=exc)
        return _render_error(500)

    @app.teardown_appcontext
    def _close_db(error=None):
        close_db(error)

    # ---- Socket.IO ----
    socketio = base_socketio
    if app.config["ENABLE_SOCKET"]:
        socketio = init_socket(app)
    else:
        print("[Socket] init_socket disabled by env flag.")

    # ---- Scaffold core ----
    register_context_processors(app)
    register_scaffold_api(app)
    register_healthcheck(app)
    register_scaffold_router(app)

    # ---- Application routes ----
    register_blueprints(app)

    from utils.csrf import get_csrf_token

    app.jinja_env.globals["csrf_token"] = get_csrf_token

    # ---- Logging init (must be after DB lifecycle hooks, before first request) ----
    try:
        from logging_system import init_app as init_logging_system

        if app.config["ENABLE_LOGGING_INIT"]:
            init_logging_system(app)
        else:
            print("[Logging] init_app disabled by env flag.")
    except Exception as exc:
        warning = record_warning(app, "STARTUP_WARNINGS", "logging_init", exc)
        app.logger.warning("[logging_init] %s", warning["error"])

    if app.config["ENABLE_WORKERS"] and (not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true"):
        try:
            from workers.worker_engine import start_worker

            start_worker()
        except Exception as exc:
            warning = record_warning(app, "STARTUP_WARNINGS", "worker_start", exc)
            app.logger.warning("[worker_start] %s", warning["error"])
    else:
        print("[Worker] Startup disabled by env flag or reloader state.")

    return app, socketio
