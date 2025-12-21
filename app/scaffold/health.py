from datetime import datetime
import os
import sqlite3

from flask import abort, jsonify, render_template, session
from config import DB_FILE
from scaffold.navigation import _NAV_CACHE, load_navigation_live


def _build_health_report(app) -> dict:
    report = {
        "ok": True,
        "checks": {},
        "timestamp": datetime.utcnow().isoformat() + "Z"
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
            report["ok"] = False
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
        socketio = app.extensions.get("socketio")
        if not socketio:
            raise RuntimeError("Socket.IO not initialized")
        report["checks"]["socketio"] = "ok"
    except Exception as e:
        report["checks"]["socketio"] = str(e)
        report["ok"] = False

    # ---- Fragment sanity check ----
    try:
        fragments_dir = os.path.join(
            app.template_folder, "fragments"
        )
        if not os.path.isdir(fragments_dir):
            raise RuntimeError("templates/fragments directory missing")
        report["checks"]["fragments"] = "ok"
    except Exception as e:
        report["checks"]["fragments"] = str(e)
        report["ok"] = False

    return report

def register_healthcheck(app):

        @app.get("/__health")
        def healthcheck_page():
            # Optional: restrict to admins
            if session.get("roles") and "ADMIN" not in session.get("roles", []):
                abort(403)

            report = _build_health_report(app)
            status = 200 if report["ok"] else 500
            report["checks"]["navigation"]["socketio_push"] = (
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