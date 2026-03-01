from flask import Blueprint, render_template, g, request, redirect, url_for
from utils.auth import login_required
from services.leave_service import LeaveService


hr_leave_bp = Blueprint("hr_leave", __name__, url_prefix="/hr/leave")


@hr_leave_bp.route("", methods=["GET", "POST"])
@login_required
def leave_index():
    service = LeaveService(g.db, actor_user_id=None)
    if request.method == "POST":
        payload = {
            "employee_id": request.form.get("employee_id"),
            "start_date": request.form.get("start_date"),
            "end_date": request.form.get("end_date"),
            "leave_type": request.form.get("leave_type"),
            "status": request.form.get("status") or "pending",
            "reason": request.form.get("reason"),
        }
        service.create(payload)
        return redirect(url_for("hr_leave.leave_index"))

    leaves = service.list()
    return render_template("hr/leave.html", leaves=leaves)
