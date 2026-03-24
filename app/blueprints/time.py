from flask import Blueprint, g, redirect, render_template, request, url_for

from services.time_service import TimeService
from utils.auth import login_required
from utils.csrf import validate_csrf
from utils.decorators import enforce_permission


hr_time_bp = Blueprint("hr_time", __name__, url_prefix="/hr/time")


@hr_time_bp.route("", methods=["GET", "POST"])
@login_required
def time_index():
    service = TimeService(g.db, actor_user_id=None)
    if request.method == "POST":
        enforce_permission("HR_TIME_EDIT")
        if not validate_csrf():
            return ("invalid csrf token", 400)
        payload = {
            "employee_id": request.form.get("employee_id"),
            "entry_date": request.form.get("entry_date"),
            "hours": request.form.get("hours"),
            "notes": request.form.get("notes"),
        }
        service.create(payload)
        return redirect(url_for("hr_time.time_index"))
    return render_template("hr/time.html", time_entries=service.list())
