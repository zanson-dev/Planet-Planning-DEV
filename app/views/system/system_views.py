from flask import Blueprint, abort, jsonify, render_template, request, g

from scaffold.permissions import user_roles
from services.system_mutation_service import SystemMutationService
from services.system_query_service import SystemQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
<<<<<<< Updated upstream
from utils.decorators import log_role_denied
=======
>>>>>>> Stashed changes


system_bp = Blueprint("system", __name__, url_prefix="/system")


def _ensure_admin():
    roles = user_roles()
    if "ADMIN" not in roles:
        log_role_denied(required_roles=["ADMIN"], gate="system.admin")
        abort(403)


def _query_service() -> SystemQueryService:
    return SystemQueryService(g.db)


def _mutation_service() -> SystemMutationService:
    return SystemMutationService(g.db)


@system_bp.get("/timers")
@login_required
def timers_view():
    _ensure_admin()
    return render_template("views/system_timers.html", **_query_service().get_timers_bundle())


@system_bp.get("/api/timers")
@login_required
def timers_list_api():
    _ensure_admin()
    return jsonify(_query_service().list_timers_api())


@system_bp.route("/api/timers/<job_key>", methods=["PATCH"])
@login_required
def timers_update_api(job_key: str):
    _ensure_admin()
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
    payload = request.get_json() or {}
    timer = _mutation_service().update_timer(job_key, payload)
    if not timer:
        return jsonify({"status": "error", "message": "Timer not found"}), 404
    return jsonify({"status": "success", "timer": timer})
