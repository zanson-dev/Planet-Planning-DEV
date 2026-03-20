from datetime import datetime, timezone
import os
import sqlite3

from flask import abort, jsonify, render_template, session
from config import DB_FILE
from scaffold.diagnostics import get_warnings
from scaffold.navigation import _NAV_CACHE, load_navigation_live


def _template_path(app, *parts: str) -> str:
    return os.path.join(app.root_path, app.template_folder, *parts)


def _warning_bucket(report: dict) -> list[dict]:
    return report.setdefault("warnings", [])


def _add_warning(report: dict, component: str, detail) -> None:
    _warning_bucket(report).append(
        {
            "component": component,
            "detail": detail,
        }
    )


def _build_health_report(app) -> dict:
    report = {
        "ok": True,
        "checks": {},
        "warnings": [],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    # ---- Navigation config ----
    try:
        load_navigation_live()
        report["checks"]["navigation"] = {
            "status": "ok",
            "last_loaded": _NAV_CACHE["last_loaded"],
            "mtime": _NAV_CACHE["mtime"],
            "error": _NAV_CACHE["error"],
        }
        if _NAV_CACHE["error"]:
            _add_warning(report, "navigation_cache", _NAV_CACHE["error"])
    except Exception as e:
        report["checks"]["navigation"] = {
            "status": "fail",
            "error": str(e),
        }
        report["ok"] = False

    # ---- Database ----
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("SELECT 1")
        conn.close()
        report["checks"]["database"] = "ok"
    except Exception as e:
        report["checks"]["database"] = str(e)
        report["ok"] = False

    # ---- Socket.IO ----
    try:
        if not app.config.get("ENABLE_SOCKET", True):
            report["checks"]["socketio"] = "disabled"
        else:
            socketio = app.extensions.get("socketio")
            if not socketio:
                raise RuntimeError("Socket.IO not initialized")
            report["checks"]["socketio"] = "ok"
    except Exception as e:
        report["checks"]["socketio"] = str(e)
        report["ok"] = False

    # ---- Fragment sanity check ----
    try:
        fragments_dir = _template_path(app, "fragments")
        if not os.path.isdir(fragments_dir):
            raise RuntimeError(f"templates/fragments directory missing: {fragments_dir}")
        report["checks"]["fragments"] = "ok"
    except Exception as e:
        report["checks"]["fragments"] = str(e)
        report["ok"] = False

    startup_warnings = get_warnings(app, "STARTUP_WARNINGS")
    if startup_warnings:
        report["checks"]["startup_warnings"] = startup_warnings
        for warning in startup_warnings:
            _add_warning(report, warning.get("component", "startup"), warning.get("error"))

    runtime_warnings = get_warnings(app, "RUNTIME_WARNINGS")
    if runtime_warnings:
        report["checks"]["runtime_warnings"] = runtime_warnings
        for warning in runtime_warnings:
            _add_warning(report, warning.get("component", "runtime"), warning.get("error"))

    report["summary"] = {
        "ok": report["ok"],
        "failed_checks": sum(
            1
            for value in report["checks"].values()
            if isinstance(value, dict) and value.get("status") == "fail"
        ),
        "warning_count": len(report["warnings"]),
    }

    return report

def register_healthcheck(app):

        @app.get("/__health")
        def healthcheck_page():
            # Optional: restrict to admins
            if session.get("roles") and "ADMIN" not in session.get("roles", []):
                abort(403)

            report = _build_health_report(app)
            status = 200 if report["ok"] else 500
            navigation_check = report["checks"].get("navigation")
            if isinstance(navigation_check, dict):
                navigation_check["socketio_push"] = (
                    "enabled" if "socketio" in app.extensions else "disabled"
                )

            return render_template(
                "healthcheck.html",
                report=report
            ), status

        @app.get("/__health.json")
        def healthcheck_json():
            report = _build_health_report(app)
            status = 200 if report["ok"] else 500
            return jsonify(report), status
