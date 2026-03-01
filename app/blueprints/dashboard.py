from flask import Blueprint, render_template, g
from utils.auth import login_required
from services.employee_service import EmployeeService
from services.leave_service import LeaveService
from services.time_service import TimeService
from services.case_service import CaseService
from services.document_service import DocumentService


hr_dashboard_bp = Blueprint("hr_dashboard", __name__, url_prefix="/hr")


@hr_dashboard_bp.route("")
@login_required
def hr_dashboard():
    employees = EmployeeService(g.db).list()
    leaves = LeaveService(g.db).list()
    time_entries = TimeService(g.db).list()
    cases = CaseService(g.db).list()
    documents = DocumentService(g.db).list()
    summary = {
        "employees": len(employees),
        "leave_requests": len(leaves),
        "time_entries": len(time_entries),
        "cases": len(cases),
        "documents": len(documents),
    }
    return render_template("hr/dashboard.html", summary=summary)
