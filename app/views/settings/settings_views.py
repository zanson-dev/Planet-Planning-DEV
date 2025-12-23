from flask import Blueprint, jsonify, request, session, g

from utils.auth import login_required
from services.settings_service import SettingsService


settings_bp = Blueprint("settings_api", __name__, url_prefix="/api/settings")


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

    settings = SettingsService(g.db).get(user_id)
    return jsonify({"status": "success", "settings": settings})


@settings_bp.post("")
@settings_bp.post("/")
@login_required
def update_settings():
    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "invalid user"}), 400

    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400

    settings = SettingsService(g.db).update(user_id, patch)
    return jsonify({"status": "success", "settings": settings})
