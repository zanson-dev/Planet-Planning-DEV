from flask import Blueprint, redirect


hr_legacy_bp = Blueprint("hr_legacy", __name__)


@hr_legacy_bp.route("/hr_management/employees")
def legacy_hr_employees():
    return redirect("/hr/employees")
