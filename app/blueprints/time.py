from flask import Blueprint, render_template, g, request, redirect, url_for
from utils.auth import login_required
from services.time_service import TimeService


hr_time_bp = Blueprint("hr_time", __name__, url_prefix="/hr/time")


@hr_time_bp.route("", methods=["GET", "POST"])
@login_required
def time_index():
    service = TimeService(g.db, actor_user_id=None)
    if request.method == "POST":
        payload = {
            "employee_id": request.form.get("employee_id"),
            "entry_date": request.form.get("entry_date"),
            "hours": request.form.get("hours"),
            "description": request.form.get("description"),
            "status": request.form.get("status") or "draft",
        }
        service.create(payload)
        return redirect(url_for("hr_time.time_index"))

    entries = service.list()
    return render_template("hr/time.html", entries=entries)
