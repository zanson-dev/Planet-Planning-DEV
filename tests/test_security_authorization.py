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
<<<<<<< Updated upstream
        headers={"X-CSRF-Token": "security-csrf-token"},
=======
>>>>>>> Stashed changes
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload is not None
    assert payload["success"] is True
    assert payload["data"]["employee"]["employee_id"] == 99


<<<<<<< Updated upstream
def test_clients_api_create_requires_csrf_for_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/api/clients/",
        json={"fullname": "Blocked API Client", "email_address": "blocked-api@example.com"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "error"
    assert payload["message"] == "invalid csrf token"


def test_gantt_api_create_requires_csrf_for_authenticated_user(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/api/gantt/project/12/tasks",
        json={"name": "Blocked Gantt task"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["success"] is False
    assert payload["errors"] == ["invalid csrf token"]


=======
>>>>>>> Stashed changes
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


<<<<<<< Updated upstream
def test_hr_export_is_rate_limited_and_logged(app_instance):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    first = client.get("/hr/employees/export")
    assert first.status_code == 200

    blocked = client.get("/hr/employees/export")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"].isdigit()
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "hr.employees.export"


=======
>>>>>>> Stashed changes
def test_hr_audit_requires_admin_or_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.get("/hr/audit")

    assert response.status_code == 403


def test_generated_api_requires_authentication(app_instance):
    client = app_instance.test_client()
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    response = client.get("/api/cache/")

    assert response.status_code == 401
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "authentication_required"
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "authentication_required"
=======
>>>>>>> Stashed changes


def test_generated_api_requires_admin_role(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    response = client.get("/api/cache/")

    assert response.status_code == 403
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "forbidden"
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "forbidden"
=======
>>>>>>> Stashed changes


def test_generated_api_allows_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.get("/api/cache/")

    assert response.status_code == 200
    assert response.is_json is True


def test_clients_create_requires_manage_permission(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    response = client.post(
        "/clients/create",
        data={"fullname": "Blocked User", "email_address": "blocked@example.com"},
        follow_redirects=False,
    )

    assert response.status_code == 403
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "permission_denied"
    assert events[-1]["payload"]["permission"] == "CLIENTS_MANAGE"
=======
>>>>>>> Stashed changes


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


<<<<<<< Updated upstream
def test_client_report_export_is_rate_limited_and_logged(app_instance):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    first = client.get("/clients/reports/export.csv")
    assert first.status_code == 200

    blocked = client.get("/clients/reports/export.csv")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"].isdigit()
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "clients.reports.export"


=======
>>>>>>> Stashed changes
def test_economy_defaults_requires_csrf_for_admin(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    response = client.post(
        "/settings/economy/defaults",
        data={"default_main_account": "3000", "default_misc_account": "3999"},
        follow_redirects=False,
    )

    assert response.status_code == 400


<<<<<<< Updated upstream
def test_economy_settings_requires_admin_and_logs_denial(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    response = client.get("/settings/economy")

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "role_denied"
    assert events[-1]["payload"]["gate"] == "economy.admin"


=======
>>>>>>> Stashed changes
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
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    response = client.post(
        "/projects/active/create",
        json={"project": "Blocked Project"},
    )

    assert response.status_code == 403
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "role_denied"
    assert events[-1]["payload"]["gate"] == "projects.admin_or_manager"
=======
>>>>>>> Stashed changes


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


<<<<<<< Updated upstream
def test_project_budget_create_requires_csrf_for_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    response = client.post(
        "/projects/active/12/budget/create",
        data={"total_amount": "1000", "currency": "SEK"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"invalid csrf token" in response.data


=======
>>>>>>> Stashed changes
def test_project_cost_estimate_create_requires_admin_or_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/projects/active/12/cost-estimate/create",
        data={"total_amount": "1000", "currency": "SEK"},
        follow_redirects=False,
    )

    assert response.status_code == 403
<<<<<<< Updated upstream


def test_project_cost_estimate_create_requires_csrf_for_manager(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    response = client.post(
        "/projects/active/12/cost-estimate/create",
        data={"total_amount": "1000", "currency": "SEK"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"invalid csrf token" in response.data


def test_project_details_requires_project_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)

    response = client.get("/projects/active/12/details")

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "projects.details.view"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 12


def test_project_schedule_task_update_requires_project_scope_for_manager(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["MANAGER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)
    monkeypatch.setattr(
        project_views.ProjectService,
        "get_task",
        lambda self, task_id: {"id": task_id, "project_id": 77, "name": "Scoped Task"},
    )

    response = client.put(
        "/projects/active/schedule/tasks/9",
        json={"name": "Blocked by scope"},
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "projects.schedule.tasks.update"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 77


def test_gantt_api_update_requires_project_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views
    import views.api.gantt_views as gantt_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)
    monkeypatch.setattr(
        gantt_views.GanttService,
        "get_task",
        lambda self, task_id: {"id": task_id, "project_id": 55, "name": "Task"},
    )

    response = client.put(
        "/api/gantt/task/3",
        json={"name": "Blocked by scope"},
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "projects.gantt.task.update"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 55


def test_outgoing_invoice_view_requires_project_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)
    monkeypatch.setattr(project_views, "_project_id_for_outgoing_invoice", lambda invoice_id: 42)

    response = client.get("/invoices/outgoing/7")

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "outgoing.invoice.view"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 42


def test_outgoing_invoice_create_requires_project_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)

    response = client.post(
        "/invoices/outgoing/create",
        data={"project_id": "12", "customer_name": "Blocked by scope"},
        follow_redirects=False,
    )

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "outgoing.invoice.create"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 12


def test_outgoing_pdf_current_requires_project_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views
    import invoices.views.files_views as invoice_files_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)
    monkeypatch.setattr(
        invoice_files_views.OutgoingInvoiceStore,
        "get",
        lambda self, invoice_id: {"invoice_id": invoice_id, "project_id": 91, "pdf_relpath": "outgoing/demo.pdf"},
    )

    response = client.get("/invoices/files/outgoing/3/current")

    assert response.status_code == 403
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "outgoing.invoice.pdf.current"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 91


def test_ppp_project_bound_command_requires_explicit_project_context(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    response = client.post(
        "/api/ppp/message",
        json={
            "message": "Review docs",
            "command": "review_project_documents",
            "page": "/settings/economy/incoming-workflow",
            "ui_context": {},
            "selected_task_ids": [],
        },
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "project_scope_required"


def test_ppp_project_bound_command_requires_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views.ProjectService, "get_project", lambda self, pid: {"id": pid, "project_id": pid, "project": "Scoped"})
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)

    response = client.post(
        "/api/ppp/message",
        json={
            "message": "Review docs",
            "command": "review_project_documents",
            "page": "/project/12/documents",
            "ui_context": {"project_id": 12},
            "selected_task_ids": [],
        },
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 403
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "forbidden"
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "ppp.command.review_project_documents"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 12


def test_ppp_suggestions_with_project_context_requires_scope_and_logs_denial(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"])

    import views.projects.project_views as project_views

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
    monkeypatch.setattr(project_views.ProjectService, "get_project", lambda self, pid: {"id": pid, "project_id": pid, "project": "Scoped"})
    monkeypatch.setattr(project_views, "_can_access_project", lambda pid: False)

    response = client.post(
        "/api/ppp/suggestions",
        json={
            "page": "/project/12/documents",
            "ui_context": {"project_id": 12},
            "selected_task_ids": [],
        },
        headers={"X-CSRF-Token": "security-csrf-token"},
    )

    assert response.status_code == 403
    payload = response.get_json()
    assert payload is not None
    assert payload["error"] == "forbidden"
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "resource_scope_denied"
    assert events[-1]["payload"]["gate"] == "ppp.suggestions.scope"
    assert events[-1]["payload"]["resource"] == "project"
    assert events[-1]["payload"]["resource_id"] == 12
=======
>>>>>>> Stashed changes
