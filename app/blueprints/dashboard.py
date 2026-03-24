from flask import Blueprint, g, render_template

from utils.auth import login_required
from services.audit_service import AuditService
from services.case_service import CaseService
from services.document_service import DocumentService
from services.employee_service import EmployeeService
from services.leave_service import LeaveService
from services.time_service import TimeService


hr_dashboard_bp = Blueprint("hr_dashboard", __name__, url_prefix="/hr")


@hr_dashboard_bp.route("")
@hr_dashboard_bp.route("/")
@login_required
def hr_dashboard():
    summary = {
        "employees": len(EmployeeService(g.db).list()),
        "leave_requests": len(LeaveService(g.db).list()),
        "time_entries": len(TimeService(g.db).list()),
        "cases": len(CaseService(g.db).list()),
        "documents": len(DocumentService(g.db).list()),
    }
    return render_template("hr/dashboard.html", summary=summary)
