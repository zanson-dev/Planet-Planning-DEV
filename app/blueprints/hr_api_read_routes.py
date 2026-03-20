from __future__ import annotations

from utils.auth import login_required
from utils.decorators import require_permission
from blueprints import api as base


@base.hr_api_bp.get("/employees")
@login_required
def list_employees():
    return base._ok(base._query_service().list_employees())


@base.hr_api_bp.get("/leave")
@login_required
def list_leave():
    return base._ok(base._query_service().list_leave())


@base.hr_api_bp.get("/time")
@login_required
def list_time():
    return base._ok(base._query_service().list_time())


@base.hr_api_bp.get("/documents")
@login_required
def list_documents():
    return base._ok(base._query_service().list_documents())


@base.hr_api_bp.get("/cases")
@login_required
def list_cases():
    return base._ok(base._query_service().list_cases())


@base.hr_api_bp.get("/onboarding")
@login_required
def list_onboarding_templates():
    return base._ok(base._query_service().list_onboarding_templates())


@base.hr_api_bp.get("/audit")
@require_permission("HR_AUDIT_VIEW")
def list_audit():
    return base._ok(base._query_service().list_audit())
