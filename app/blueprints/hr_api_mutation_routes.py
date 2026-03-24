from __future__ import annotations

from flask import request

from utils.decorators import require_permission
<<<<<<< Updated upstream
from utils.csrf import validate_csrf
from blueprints import api as base


def _csrf_error():
    return base._error("invalid csrf token", 400)


@base.hr_api_bp.post("/employees")
@require_permission("HR_EMPLOYEE_EDIT")
def create_employee():
    if not validate_csrf():
        return _csrf_error()
=======
from blueprints import api as base


@base.hr_api_bp.post("/employees")
@require_permission("HR_EMPLOYEE_EDIT")
def create_employee():
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_employee(payload), 201)


@base.hr_api_bp.put("/employees/<int:employee_id>")
@require_permission("HR_EMPLOYEE_EDIT")
def update_employee(employee_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().update_employee(employee_id, payload))


@base.hr_api_bp.delete("/employees/<int:employee_id>")
@require_permission("HR_EMPLOYEE_EDIT")
def delete_employee(employee_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    return base._ok(base._mutation_service().delete_employee(employee_id))


@base.hr_api_bp.post("/leave")
@require_permission("HR_LEAVE_EDIT")
def create_leave():
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_leave(payload), 201)


@base.hr_api_bp.put("/leave/<int:leave_id>")
@require_permission("HR_LEAVE_EDIT")
def update_leave(leave_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().update_leave(leave_id, payload))


@base.hr_api_bp.delete("/leave/<int:leave_id>")
@require_permission("HR_LEAVE_EDIT")
def delete_leave(leave_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    return base._ok(base._mutation_service().delete_leave(leave_id))


@base.hr_api_bp.post("/time")
@require_permission("HR_TIME_EDIT")
def create_time():
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_time(payload), 201)


@base.hr_api_bp.put("/time/<int:time_id>")
@require_permission("HR_TIME_EDIT")
def update_time(time_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().update_time(time_id, payload))


@base.hr_api_bp.delete("/time/<int:time_id>")
@require_permission("HR_TIME_EDIT")
def delete_time(time_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    return base._ok(base._mutation_service().delete_time(time_id))


@base.hr_api_bp.post("/documents")
@require_permission("HR_DOCUMENT_EDIT")
def create_document():
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_document(payload), 201)


@base.hr_api_bp.put("/documents/<int:document_id>")
@require_permission("HR_DOCUMENT_EDIT")
def update_document(document_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().update_document(document_id, payload))


@base.hr_api_bp.delete("/documents/<int:document_id>")
@require_permission("HR_DOCUMENT_EDIT")
def delete_document(document_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    return base._ok(base._mutation_service().delete_document(document_id))


@base.hr_api_bp.post("/cases")
@require_permission("HR_CASE_EDIT")
def create_case():
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_case(payload), 201)


@base.hr_api_bp.put("/cases/<int:case_id>")
@require_permission("HR_CASE_EDIT")
def update_case(case_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().update_case(case_id, payload))


@base.hr_api_bp.delete("/cases/<int:case_id>")
@require_permission("HR_CASE_EDIT")
def delete_case(case_id):
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    return base._ok(base._mutation_service().delete_case(case_id))


@base.hr_api_bp.post("/onboarding")
@require_permission("HR_ONBOARDING_EDIT")
def create_onboarding_template():
<<<<<<< Updated upstream
    if not validate_csrf():
        return _csrf_error()
=======
>>>>>>> Stashed changes
    payload = request.get_json(silent=True) or {}
    return base._ok(base._mutation_service().create_onboarding_template(payload), 201)
