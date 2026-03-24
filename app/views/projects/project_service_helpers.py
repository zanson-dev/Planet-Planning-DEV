from flask import current_app, g, jsonify, session

from database.lifecycle import open_db
from services.project_mutation_service import ProjectMutationService
from services.project_query_service import ProjectQueryService
from services.project_service import ProjectService


def svc():
    db = getattr(g, "db", None) or open_db()
    return ProjectService(db)


def _user_id() -> int | None:
    uid = None
    try:
        user = session.get("user") or {}
        uid = user.get("user_id") or user.get("id")
    except Exception:
        uid = None
    try:
        return int(uid) if uid is not None else None
    except Exception:
        return None


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _csrf_json_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


def _mutation_service() -> ProjectMutationService:
    return ProjectMutationService(g.db, actor_user_id=_user_id(), logger=_app_logger())


def _query_service() -> ProjectQueryService:
    return ProjectQueryService(g.db)
