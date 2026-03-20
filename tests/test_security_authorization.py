from __future__ import annotations


import time


def _login_session(client, *, roles: list[str]):
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "security", "roles": roles}
        session["roles"] = roles
        session["_roles_checked_at"] = time.time()
        session["_csrf_token"] = "security-csrf-token"


def test_hr_api_mutation_requires_admin_or_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/api/hr/employees",
        json={"first_name": "Locked", "last_name": "User"},
    )

    assert response.status_code == 403


def test_hr_api_mutation_allows_admin(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import blueprints.api as hr_api_module

    monkeypatch.setattr(
        hr_api_module.EmployeeService,
        "create",
        lambda self, payload: {"employee_id": 99, **payload},
    )

    response = client.post(
        "/api/hr/employees",
        json={"first_name": "Ada", "last_name": "Admin"},
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload is not None
    assert payload["success"] is True
    assert payload["data"]["employee"]["employee_id"] == 99


def test_hr_export_requires_admin_or_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.get("/hr/employees/export")

    assert response.status_code == 403


def test_hr_export_allows_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.get("/hr/employees/export")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"


def test_hr_audit_requires_admin_or_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.get("/hr/audit")

    assert response.status_code == 403


def test_generated_api_requires_authentication(app_instance):
    client = app_instance.test_client()

    response = client.get("/api/cache/")

    assert response.status_code == 401
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "authentication_required"


def test_generated_api_requires_admin_role(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.get("/api/cache/")

    assert response.status_code == 403
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "forbidden"


def test_generated_api_allows_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.get("/api/cache/")

    assert response.status_code == 200
    assert response.is_json is True


def test_clients_create_requires_manage_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/clients/create",
        data={"fullname": "Blocked User", "email_address": "blocked@example.com"},
        follow_redirects=False,
    )

    assert response.status_code == 403


def test_clients_create_requires_csrf_for_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/clients/create",
        data={"fullname": "Blocked Client", "email_address": "blocked@example.com"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert "/clients/" in response.headers["Location"]
    assert "error=invalid+csrf+token" in response.headers["Location"]


def test_clients_create_allows_admin(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import views.clients.client_views as client_views

    class _StubDao:
        def create(self, **kwargs):
            return 123

    monkeypatch.setattr(client_views, "dao", lambda: _StubDao())

    response = client.post(
        "/clients/create",
        data={"fullname": "Demo Client", "email_address": "demo@example.com", "csrf_token": "security-csrf-token"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert "/clients/" in response.headers["Location"]
    assert "created=1" in response.headers["Location"]


def test_client_report_export_requires_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.get("/clients/reports/export.csv")

    assert response.status_code == 403


def test_client_report_export_allows_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.get("/clients/reports/export.csv")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"


def test_economy_defaults_requires_csrf_for_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/settings/economy/defaults",
        data={"default_main_account": "3000", "default_misc_account": "3999"},
        follow_redirects=False,
    )

    assert response.status_code == 400


def test_client_inline_update_requires_csrf(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/clients/42/inline-update",
        json={"field": "fullname", "value": "Blocked"},
        headers={"X-Requested-With": "fetch"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_client_inline_update_allows_admin_with_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import views.clients.client_views as client_views

    monkeypatch.setattr(
        client_views.CrmMutationService,
        "inline_update_client",
        lambda self, client_id, payload: (
            {"status": "success", "display": payload.get("value"), "value": payload.get("value")},
            200,
        ),
    )

    response = client.post(
        "/clients/42/inline-update",
        json={"field": "fullname", "value": "Allowed"},
        headers={"X-Requested-With": "fetch", "X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["display"] == "Allowed"


def test_company_inline_update_requires_csrf(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/companies/42/inline-update",
        json={"field": "company_name", "value": "Blocked"},
        headers={"X-Requested-With": "fetch"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_company_inline_update_allows_admin_with_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import views.companies.company_views as company_views

    monkeypatch.setattr(
        company_views.CrmMutationService,
        "inline_update_company",
        lambda self, company_id, payload: (
            {"status": "success", "display": payload.get("value"), "value": payload.get("value")},
            200,
        ),
    )

    response = client.post(
        "/companies/42/inline-update",
        json={"field": "company_name", "value": "Allowed Company"},
        headers={"X-Requested-With": "fetch", "X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["display"] == "Allowed Company"


def test_project_create_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/create",
        json={"project": "Blocked Project"},
    )

    assert response.status_code == 403


def test_project_create_allows_manager(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    import views.projects.project_views as project_views

    monkeypatch.setattr(project_views.ProjectService, "create_project", lambda self, data: 77)
    monkeypatch.setattr(
        project_views.ProjectService,
        "get_project",
        lambda self, pid: {"project_id": pid, "project": "Managed Project"},
    )
    monkeypatch.setattr(project_views.AccountsStore, "ensure_project_account", lambda self, pid, project_name, updated_by, start_at: None)

    response = client.post(
        "/projects/active/create",
        json={"project": "Managed Project"},
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["project"]["project_id"] == 77


def test_project_update_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/12/update",
        json={"project": "Blocked Update"},
    )

    assert response.status_code == 403


def test_project_delete_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post("/projects/active/12/delete")

    assert response.status_code == 403


def test_project_create_requires_csrf_for_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    response = client.post(
        "/projects/active/create",
        json={"project": "Missing Csrf"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_project_schedule_task_create_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/12/schedule/tasks",
        json={"name": "Blocked task"},
    )

    assert response.status_code == 403


def test_project_schedule_task_create_allows_manager(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    import views.projects.project_views as project_views

    monkeypatch.setattr(project_views.ProjectService, "get_project", lambda self, pid: {"id": pid, "project_id": pid, "project": "Managed"})
    monkeypatch.setattr(project_views.ProjectService, "create_task", lambda self, pid, data: {"task_id": 5, "project_id": pid, **data})
    monkeypatch.setattr(project_views.ProjectService, "get_project_summary", lambda self, pid: {"total": 1})

    response = client.post(
        "/projects/active/12/schedule/tasks",
        json={"name": "Allowed task"},
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["task"]["task_id"] == 5


def test_project_schedule_task_create_requires_csrf_for_manager(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    import views.projects.project_views as project_views

    monkeypatch.setattr(project_views.ProjectService, "get_project", lambda self, pid: {"id": pid, "project_id": pid, "project": "Managed"})

    response = client.post(
        "/projects/active/12/schedule/tasks",
        json={"name": "Blocked by csrf"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_project_budget_create_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/12/budget/create",
        data={"total_amount": "1000", "currency": "SEK"},
        follow_redirects=False,
    )

    assert response.status_code == 403


def test_project_cost_estimate_create_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/12/cost-estimate/create",
        data={"total_amount": "1000", "currency": "SEK"},
        follow_redirects=False,
    )

    assert response.status_code == 403
