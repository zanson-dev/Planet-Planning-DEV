from flask import Blueprint, jsonify, request, session, g

from services.user_settings_mutation_service import UserSettingsMutationService
from services.user_settings_query_service import UserSettingsQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf


settings_bp = Blueprint("settings_api", __name__, url_prefix="/api/settings")


def _query_service() -> UserSettingsQueryService:
    return UserSettingsQueryService(g.db)


def _mutation_service() -> UserSettingsMutationService:
    return UserSettingsMutationService(g.db)


@settings_bp.get("")
@settings_bp.get("/")
@login_required
def get_settings():
    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "invalid user"}), 400

    return jsonify(_query_service().get_settings(user_id))


@settings_bp.post("")
@settings_bp.post("/")
@login_required
def update_settings():
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400

    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "invalid user"}), 400

    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400

    return jsonify(_mutation_service().update_settings(user_id, patch))
