from flask import Blueprint, jsonify, request, g
from utils.auth import login_required
from services.employee_service import EmployeeService
from services.leave_service import LeaveService
from services.time_service import TimeService
from services.document_service import DocumentService
from services.case_service import CaseService
from services.onboarding_service import OnboardingService
from services.audit_service import AuditService


hr_api_bp = Blueprint("hr_api", __name__, url_prefix="/api/hr")


def _ok(data=None, status=200):
    return jsonify({"success": True, "data": data}), status


def _error(message, status=400):
    return jsonify({"success": False, "errors": [message]}), status


@hr_api_bp.get("/employees")
@login_required
def list_employees():
    return _ok({"employees": EmployeeService(g.db).list()})


@hr_api_bp.post("/employees")
@login_required
def create_employee():
    payload = request.get_json(silent=True) or {}
    employee = EmployeeService(g.db).create(payload)
    return _ok({"employee": employee}, 201)


@hr_api_bp.put("/employees/<int:employee_id>")
@login_required
def update_employee(employee_id):
    payload = request.get_json(silent=True) or {}
    employee = EmployeeService(g.db).update(employee_id, payload)
    return _ok({"employee": employee})


@hr_api_bp.delete("/employees/<int:employee_id>")
@login_required
def delete_employee(employee_id):
    EmployeeService(g.db).delete(employee_id)
    return _ok({"deleted_id": employee_id})


@hr_api_bp.get("/leave")
@login_required
def list_leave():
    return _ok({"leave_requests": LeaveService(g.db).list()})


@hr_api_bp.post("/leave")
@login_required
def create_leave():
    payload = request.get_json(silent=True) or {}
    leave = LeaveService(g.db).create(payload)
    return _ok({"leave": leave}, 201)


@hr_api_bp.put("/leave/<int:leave_id>")
@login_required
def update_leave(leave_id):
    payload = request.get_json(silent=True) or {}
    leave = LeaveService(g.db).update(leave_id, payload)
    return _ok({"leave": leave})


@hr_api_bp.delete("/leave/<int:leave_id>")
@login_required
def delete_leave(leave_id):
    LeaveService(g.db).delete(leave_id)
    return _ok({"deleted_id": leave_id})


@hr_api_bp.get("/time")
@login_required
def list_time():
    return _ok({"time_entries": TimeService(g.db).list()})


@hr_api_bp.post("/time")
@login_required
def create_time():
    payload = request.get_json(silent=True) or {}
    entry = TimeService(g.db).create(payload)
    return _ok({"time_entry": entry}, 201)


@hr_api_bp.put("/time/<int:time_id>")
@login_required
def update_time(time_id):
    payload = request.get_json(silent=True) or {}
    entry = TimeService(g.db).update(time_id, payload)
    return _ok({"time_entry": entry})


@hr_api_bp.delete("/time/<int:time_id>")
@login_required
def delete_time(time_id):
    TimeService(g.db).delete(time_id)
    return _ok({"deleted_id": time_id})


@hr_api_bp.get("/documents")
@login_required
def list_documents():
    return _ok({"documents": DocumentService(g.db).list()})


@hr_api_bp.post("/documents")
@login_required
def create_document():
    payload = request.get_json(silent=True) or {}
    document = DocumentService(g.db).create(payload)
    return _ok({"document": document}, 201)


@hr_api_bp.put("/documents/<int:document_id>")
@login_required
def update_document(document_id):
    payload = request.get_json(silent=True) or {}
    document = DocumentService(g.db).update(document_id, payload)
    return _ok({"document": document})


@hr_api_bp.delete("/documents/<int:document_id>")
@login_required
def delete_document(document_id):
    DocumentService(g.db).delete(document_id)
    return _ok({"deleted_id": document_id})


@hr_api_bp.get("/cases")
@login_required
def list_cases():
    return _ok({"cases": CaseService(g.db).list()})


@hr_api_bp.post("/cases")
@login_required
def create_case():
    payload = request.get_json(silent=True) or {}
    case = CaseService(g.db).create(payload)
    return _ok({"case": case}, 201)


@hr_api_bp.put("/cases/<int:case_id>")
@login_required
def update_case(case_id):
    payload = request.get_json(silent=True) or {}
    case = CaseService(g.db).update(case_id, payload)
    return _ok({"case": case})


@hr_api_bp.delete("/cases/<int:case_id>")
@login_required
def delete_case(case_id):
    CaseService(g.db).delete(case_id)
    return _ok({"deleted_id": case_id})


@hr_api_bp.get("/onboarding")
@login_required
def list_onboarding_templates():
    return _ok({"templates": OnboardingService(g.db).list_templates()})


@hr_api_bp.post("/onboarding")
@login_required
def create_onboarding_template():
    payload = request.get_json(silent=True) or {}
    template = OnboardingService(g.db).create_template(payload)
    return _ok({"template": template}, 201)


@hr_api_bp.get("/audit")
@login_required
def list_audit():
    entries = AuditService(g.db).list()
    return _ok({"entries": entries})
