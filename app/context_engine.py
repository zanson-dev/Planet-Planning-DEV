# -------------------------------------------------------------
# Context Engine
# -------------------------------------------------------------
# This module provides:
#   - Global application context (app_context)
#   - Automatic template context injection
#   - User session context
#   - Project context
#   - Feature flags
#   - Permissions helper
#   - render_page() wrapper for Flask
#
# Used by:
#   - ALL routes
#   - CLI
#   - Workers
#   - Auth system
#   - Realtime sockets
# -------------------------------------------------------------

from flask import g, has_request_context, render_template, session, request
from datetime import datetime
import json

from config import APP_NAME, APP_VERSION, THEME, ENABLE_CACHE
from dao.project_dao import ProjectDAO
from dao.team_dao import TeamDAO
from dao.user_dao import UserDAO
from dao.cache_dao import CacheDAO


# GLOBAL APP CONTEXT
app_context = {}   # holds db, settings, mutable globals


# -------------------------------------------------------------
# PUBLIC: Set or get global context variables
# -------------------------------------------------------------

def set_context(key, value):
    """Store a global context value (e.g., db connection)"""
    app_context[key] = value
    if has_request_context():
        try:
            setattr(g, key, value)
        except Exception:
            pass


def get_context(key, default=None):
    """Retrieve global context value"""
    if has_request_context() and hasattr(g, key):
        return getattr(g, key)
    return app_context.get(key, default)


# -------------------------------------------------------------
# INTERNAL: Automatic context loader
# -------------------------------------------------------------

def load_internal_context():
    ctx = {}

    # Global system settings
    ctx["app_name"] = APP_NAME
    ctx["version"] = APP_VERSION
    ctx["theme"] = THEME

    # Database
    db = get_context("db")
    ctx["db"] = db

    # DAOs (easy access inside templates / routes)
    ctx["dao"] = {
        "project": ProjectDAO(db),

        "team": TeamDAO(db),
        "user": UserDAO(db),
        "cache": CacheDAO(db),
    }

    # User session
    user = session.get("user")
    ctx["user"] = user
    ctx["is_logged_in"] = bool(user)

    # Permissions
    if user:
        try:
            ctx["permissions"] = json.loads(user.get("permissions", "[]"))
        except:
            ctx["permissions"] = []
    else:
        ctx["permissions"] = []

    # Active project
    active_project_id = session.get("project_id")
    if active_project_id and db:
        dao_project = ProjectDAO(db)
        ctx["current_project"] = dao_project.get(active_project_id)
    else:
        ctx["current_project"] = None

    # Project details
    if ctx["current_project"]:
        pid = ctx["current_project"]["id"]

        
        dao_team = TeamDAO(db)

       
        team = dao_team.get_all(pid)

        
        ctx["team"] = team

        # Project statistics
  
    else:
        ctx["project_tasks"] = []
        ctx["team"] = []
        ctx["stats"] = {
            "total": 0,
            "done": 0,
            "in_progress": 0,
            "delayed": 0,
            "not_started": 0,
        }

    # Cache flag
    ctx["cache_enabled"] = ENABLE_CACHE
    db_cache = ctx["dao"]["cache"]

    db_cache.set("stats", {"done": 12}, ttl=300)

    value = db_cache.get("stats")

    # Debug info
    ctx["debug"] = {
        "path": request.path,
        "method": request.method,
        "server_time": datetime.utcnow(),
        "user_session": user,
    }
    from cache.cache_engine import cache, cached

    @cached(ttl=120)
    def get_dashboard_stats():
        return ctx["dao"]["task"].get_all_for_project(...)

    return ctx


# -------------------------------------------------------------
# PUBLIC: render_page wrapper (Flask → Jinja2)
# -------------------------------------------------------------

def render_page(template_name, **variables):
    ctx = load_internal_context()
    ctx.update(variables)     # override system defaults with route-specific data
    return render_template(template_name, **ctx)
