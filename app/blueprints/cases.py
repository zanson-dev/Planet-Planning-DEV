from flask import Blueprint, render_template, g, request, redirect, url_for
from utils.auth import login_required
<<<<<<< Updated upstream
from utils.csrf import validate_csrf
=======
>>>>>>> Stashed changes
from utils.decorators import enforce_permission
from services.case_service import CaseService


hr_cases_bp = Blueprint("hr_cases", __name__, url_prefix="/hr/cases")


@hr_cases_bp.route("", methods=["GET", "POST"])
@login_required
def cases_index():
    service = CaseService(g.db, actor_user_id=None)
    if request.method == "POST":
        enforce_permission("HR_CASE_EDIT")
<<<<<<< Updated upstream
        if not validate_csrf():
            return ("invalid csrf token", 400)
=======
>>>>>>> Stashed changes
        payload = {
            "employee_id": request.form.get("employee_id"),
            "title": request.form.get("title"),
            "status": request.form.get("status") or "open",
            "priority": request.form.get("priority") or "medium",
            "assigned_to": request.form.get("assigned_to"),
            "description": request.form.get("description"),
        }
        service.create(payload)
        return redirect(url_for("hr_cases.cases_index"))

    cases = service.list()
    return render_template("hr/cases.html", cases=cases)
