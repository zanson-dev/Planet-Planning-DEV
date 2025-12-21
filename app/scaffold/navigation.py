import hashlib
import os
import time
from flask import current_app, g, has_request_context, session
import yaml

from scaffold.permissions import filter_nav, user_roles
from scripts.validateYAML import validate_nav

_NAV_CACHE = {
    "data": None,
    "mtime": None,
    "hash": None,
    "last_loaded": None,
    "error": None,
    "version": 0,   # increment on every successful reload
}


def _navigation_config_path() -> str:
    override = current_app.config.get("SCAFFOLD_NAVIGATION_PATH")
    if override:
        return str(override)

    here = os.path.dirname(__file__)
    return os.path.normpath(os.path.join(here, "..", "config", "navigation.yaml"))


def _count(db, sql: str, params=()) -> int:
    try:
        row = db.execute(sql, params).fetchone()
        if not row:
            return 0
        return int(row[0] or 0)
    except Exception:
        return 0


def _resolve_badge_value(db, badge):
    if badge is None:
        return None

    if isinstance(badge, bool):
        return int(badge)

    if isinstance(badge, (int, float)):
        try:
            return int(badge)
        except Exception:
            return 0

    if not isinstance(badge, str):
        return badge

    key = badge.strip()
    if not key:
        return None

    if db is None:
        return 0

    providers = {
        "project_total_count": lambda: _count(db, "SELECT COUNT(*) FROM project"),
        "project_active_count": lambda: _count(db, "SELECT COUNT(*) FROM project WHERE archive_id IS NULL"),
        "project_archived_count": lambda: _count(db, "SELECT COUNT(*) FROM project WHERE archive_id IS NOT NULL"),
    }

    fn = providers.get(key)
    if fn:
        try:
            return int(fn() or 0)
        except Exception:
            return 0

    return badge


def _apply_badges(items, db):
    out = []
    for item in items or []:
        it = dict(item)
        if "badge" in it:
            it["badge"] = _resolve_badge_value(db, it.get("badge"))
        children = it.get("children") or []
        if children:
            it["children"] = _apply_badges(children, db)
        out.append(it)
    return out


def _get_session_user_id():
    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        return int(user_id)
    except (TypeError, ValueError):
        return None


def _load_user_settings(db) -> dict:
    if db is None or not has_request_context():
        return {}

    cached = getattr(g, "_scaffold_user_settings", None)
    if isinstance(cached, dict):
        return cached

    user_id = _get_session_user_id()
    if not user_id:
        g._scaffold_user_settings = {}
        return {}

    try:
        from services.settings_service import SettingsService

        settings = SettingsService(db).get(user_id) or {}
        if not isinstance(settings, dict):
            settings = {}
    except Exception:
        settings = {}

    g._scaffold_user_settings = settings
    return settings


def load_navigation_live() -> dict:
    global _NAV_CACHE

    config_path = _navigation_config_path()

    try:
        stat = os.stat(config_path)
        mtime = stat.st_mtime

        if _NAV_CACHE["mtime"] == mtime and _NAV_CACHE["data"] is not None:
            return _NAV_CACHE["data"]

        with open(config_path, "rb") as f:
            raw = f.read()

        digest = hashlib.sha256(raw).hexdigest()

        if _NAV_CACHE["hash"] == digest and _NAV_CACHE["data"] is not None:
            _NAV_CACHE["mtime"] = mtime
            return _NAV_CACHE["data"]

        parsed = yaml.safe_load(raw) or {}
        validate_nav(parsed)

        # ---- COMMIT NEW NAV ----
        _NAV_CACHE.update({
            "data": parsed,
            "mtime": mtime,
            "hash": digest,
            "last_loaded": time.time(),
            "error": None,
            "version": _NAV_CACHE["version"] + 1,
        })

        # ---- SOCKET.IO PUSH ----
        socketio = current_app.extensions.get("socketio")
        if socketio:
            # Flask-SocketIO / python-socketio compatibility: broadcast is the default when no room/to is provided.
            socketio.emit(
                "scaffold:navigation:reload",
                {
                    "version": _NAV_CACHE["version"],
                    "timestamp": _NAV_CACHE["last_loaded"],
                },
            )

        return parsed

    except Exception as e:
        _NAV_CACHE["error"] = str(e)
        if _NAV_CACHE["data"] is not None:
            return _NAV_CACHE["data"]
        raise

def get_filtered_navigation() -> dict:
    raw = load_navigation_live()

    current_app.config["SCAFFOLD_NAVIGATION_RAW"] = raw

    roles = user_roles()
    nav = dict(raw)
    nav["settings"] = dict(raw.get("settings") or {})
    nav["sidebar"] = filter_nav(raw.get("sidebar") or [], roles)

    db = None
    if has_request_context():
        db = getattr(g, "db", None)
    nav["sidebar"] = _apply_badges(nav["sidebar"], db)

    user_settings = _load_user_settings(db)
    if user_settings:
        nav["user_settings"] = user_settings
        if user_settings.get("workspace_default_route"):
            nav["settings"]["default_route"] = user_settings["workspace_default_route"]
        if user_settings.get("workspace_max_panels") is not None:
            nav["settings"]["max_panels"] = user_settings["workspace_max_panels"]

    return nav
