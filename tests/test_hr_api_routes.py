from __future__ import annotations

import time


def _login_session(client, *, roles: list[str]):
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "hr-api", "roles": roles}
        session["roles"] = roles
        session["_roles_checked_at"] = time.time()
<<<<<<< Updated upstream
        session["_csrf_token"] = "hr-api-csrf-token"
=======
>>>>>>> Stashed changes


def test_hr_api_list_endpoints_work_for_authenticated_user(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    employees = client.get("/api/hr/employees")
    leave = client.get("/api/hr/leave")
    time_entries = client.get("/api/hr/time")

    assert employees.status_code == 200
    assert leave.status_code == 200
    assert time_entries.status_code == 200

    assert employees.get_json()["success"] is True
    assert leave.get_json()["success"] is True
    assert time_entries.get_json()["success"] is True


def test_hr_api_create_employee_and_leave_allow_admin(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import blueprints.api as hr_api_module

    monkeypatch.setattr(
        hr_api_module.EmployeeService,
        "create",
        lambda self, payload: {"employee_id": 7, **payload},
    )
    monkeypatch.setattr(
        hr_api_module.LeaveService,
        "create",
        lambda self, payload: {"leave_id": 9, **payload},
    )

<<<<<<< Updated upstream
    csrf_headers = {"X-CSRF-Token": "hr-api-csrf-token"}
    employee_response = client.post("/api/hr/employees", json={"first_name": "Ada", "last_name": "HR"}, headers=csrf_headers)
    leave_response = client.post(
        "/api/hr/leave",
        json={"employee_id": 7, "leave_type": "vacation", "start_date": "2026-01-01", "end_date": "2026-01-02"},
        headers=csrf_headers,
=======
    employee_response = client.post("/api/hr/employees", json={"first_name": "Ada", "last_name": "HR"})
    leave_response = client.post(
        "/api/hr/leave",
        json={"employee_id": 7, "leave_type": "vacation", "start_date": "2026-01-01", "end_date": "2026-01-02"},
>>>>>>> Stashed changes
    )

    assert employee_response.status_code == 201
    assert leave_response.status_code == 201
    assert employee_response.get_json()["data"]["employee"]["employee_id"] == 7
    assert leave_response.get_json()["data"]["leave"]["leave_id"] == 9
<<<<<<< Updated upstream


def test_hr_api_create_requires_csrf(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post("/api/hr/employees", json={"first_name": "Missing", "last_name": "Token"})

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["success"] is False
    assert payload["errors"] == ["invalid csrf token"]
=======
>>>>>>> Stashed changes
