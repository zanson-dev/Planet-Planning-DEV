from flask import Blueprint, jsonify, g
from services.employee_service import EmployeeService
from services.leave_service import LeaveService
from services.time_service import TimeService
from services.document_service import DocumentService
from services.case_service import CaseService
from services.onboarding_service import OnboardingService
from services.audit_service import AuditService
from services.hr_api_query_service import HrApiQueryService
from services.hr_api_mutation_service import HrApiMutationService


hr_api_bp = Blueprint("hr_api", __name__, url_prefix="/api/hr")


def _ok(data=None, status=200):
    return jsonify({"success": True, "data": data}), status


def _error(message, status=400):
    return jsonify({"success": False, "errors": [message]}), status


def _query_service() -> HrApiQueryService:
    return HrApiQueryService(
        g.db,
        employee_service_cls=EmployeeService,
        leave_service_cls=LeaveService,
        time_service_cls=TimeService,
        document_service_cls=DocumentService,
        case_service_cls=CaseService,
        onboarding_service_cls=OnboardingService,
        audit_service_cls=AuditService,
    )


def _mutation_service() -> HrApiMutationService:
    return HrApiMutationService(
        g.db,
        employee_service_cls=EmployeeService,
        leave_service_cls=LeaveService,
        time_service_cls=TimeService,
        document_service_cls=DocumentService,
        case_service_cls=CaseService,
        onboarding_service_cls=OnboardingService,
    )


from blueprints.hr_api_mutation_routes import (
    create_case,
    create_document,
    create_employee,
    create_leave,
    create_onboarding_template,
    create_time,
    delete_case,
    delete_document,
    delete_employee,
    delete_leave,
    delete_time,
    update_case,
    update_document,
    update_employee,
    update_leave,
    update_time,
)
from blueprints.hr_api_read_routes import (
    list_audit,
    list_cases,
    list_documents,
    list_employees,
    list_leave,
    list_onboarding_templates,
    list_time,
)
