from flask import Blueprint, abort, jsonify, render_template, request, g

from scaffold.permissions import user_roles
from services.system_timer_service import SystemTimerService
from utils.auth import login_required


system_bp = Blueprint("system", __name__, url_prefix="/system")


def _ensure_admin():
    roles = user_roles()
    if "ADMIN" not in roles:
        abort(403)


DAY_CHOICES = [
    {"value": 0, "label": "Mon"},
    {"value": 1, "label": "Tue"},
    {"value": 2, "label": "Wed"},
    {"value": 3, "label": "Thu"},
    {"value": 4, "label": "Fri"},
    {"value": 5, "label": "Sat"},
    {"value": 6, "label": "Sun"},
]


@system_bp.get("/timers")
@login_required
def timers_view():
    _ensure_admin()
    svc = SystemTimerService(g.db)
    timers = svc.list_timers()
    return render_template("views/system_timers.html", timers=timers, day_choices=DAY_CHOICES)


@system_bp.get("/api/timers")
@login_required
def timers_list_api():
    _ensure_admin()
    svc = SystemTimerService(g.db)
    timers = svc.list_timers()
    return jsonify({"timers": timers})


@system_bp.route("/api/timers/<job_key>", methods=["PATCH"])
@login_required
def timers_update_api(job_key: str):
    _ensure_admin()
    payload = request.get_json() or {}
    svc = SystemTimerService(g.db)
    timer = svc.update_timer(job_key, payload)
    if not timer:
        return jsonify({"status": "error", "message": "Timer not found"}), 404
    return jsonify({"status": "success", "timer": timer})
