from flask import Blueprint, redirect, url_for
from utils.auth import login_required


hr_legacy_bp = Blueprint("hr_legacy", __name__, url_prefix="/hr_management")


@hr_legacy_bp.route("/employees")
@login_required
def legacy_employees():
    return redirect(url_for("hr_employees.employees_index"))


@hr_legacy_bp.route("/departments")
@login_required
def legacy_departments():
    return redirect(url_for("hr_employees.employees_index"))


@hr_legacy_bp.route("/attendance")
@login_required
def legacy_attendance():
    return redirect(url_for("hr_time.time_index"))
