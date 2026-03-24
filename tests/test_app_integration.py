from __future__ import annotations


def test_create_app_registers_core_routes(app_instance):
    rules = {rule.rule for rule in app_instance.url_map.iter_rules()}

    assert len(rules) >= 100
    assert "/__health.json" in rules
    assert "/auth/login" in rules
    assert "/config/navigation" in rules
    assert "/" in rules
    assert "/dashboard" in rules
<<<<<<< Updated upstream
    assert "/settings/integrations" in rules
=======
>>>>>>> Stashed changes


def test_core_routes_respond_with_expected_statuses(app_instance):
    client = app_instance.test_client()

    responses = {
        "/auth/login": client.get("/auth/login"),
        "/config/navigation": client.get("/config/navigation"),
        "/": client.get("/"),
        "/dashboard": client.get("/dashboard"),
        "/__health.json": client.get("/__health.json"),
    }

    assert responses["/auth/login"].status_code == 200
    assert responses["/config/navigation"].status_code == 200
    assert responses["/"].status_code == 302
    assert responses["/dashboard"].status_code == 302
    assert responses["/__health.json"].status_code == 200

    payload = responses["/__health.json"].get_json()
    assert payload is not None
    assert payload["ok"] is True
    assert "summary" in payload
    assert payload["summary"]["warning_count"] == len(payload.get("warnings") or [])
    assert isinstance(payload.get("warnings"), list)


<<<<<<< Updated upstream
def test_login_required_redirects_are_security_logged(app_instance):
    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    response = client.get("/system/timers")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
    assert events[-1]["event_type"] == "security.authentication_required"
    assert events[-1]["message"] == "login_required_redirect"
    assert events[-1]["payload"]["redirect_to"].endswith("/auth/login")


=======
>>>>>>> Stashed changes
def test_scaffold_shell_renders_legendary_workspace_navigation(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert response.status_code == 302

    shell = client.get("/")
    assert shell.status_code == 200
    assert "Workspace Command".encode("utf-8") in shell.data
    assert "Operativ Navigation".encode("utf-8") in shell.data
    assert "Legendary Workspace".encode("utf-8") in shell.data
    assert "Workspace Overview".encode("utf-8") in shell.data
    assert "Välj en operativ yta".encode("utf-8") in shell.data
    assert "Active Focus".encode("utf-8") in shell.data
    assert "Ny panel".encode("utf-8") in shell.data
    assert "How to use PPP".encode("utf-8") in shell.data
    assert "Approval-gated actions".encode("utf-8") in shell.data
<<<<<<< Updated upstream
    assert b'data-ppp-mode="compact"' in shell.data
    assert b"ppp--compact" in shell.data
    assert "Read-only by default. Expand for full context.".encode("utf-8") in shell.data
    assert "Operational safeguards".encode("utf-8") in shell.data
    assert "Next safe steps".encode("utf-8") in shell.data
    assert "Approval lane".encode("utf-8") in shell.data
    assert "Broker lane".encode("utf-8") in shell.data
    assert "Latest broker tickets".encode("utf-8") in shell.data
    assert "Broker audit trail".encode("utf-8") in shell.data
    assert b"archive_project" in shell.data
    assert b"submit_change_order" in shell.data
    assert b"PPP-ARCHIVE_PROJECT-2" in shell.data
    assert b"broker_hold" in shell.data
    assert b"operator_confirmation" in shell.data
=======
>>>>>>> Stashed changes


def test_settings_and_admin_shells_render_legendary_ops_surface(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert response.status_code == 302

    settings = client.get("/settings")
    assert settings.status_code == 200
    assert "Settings Command Deck".encode("utf-8") in settings.data
    assert "Personal Control Surface".encode("utf-8") in settings.data

<<<<<<< Updated upstream
    integrations = client.get("/settings/integrations")
    assert integrations.status_code == 200
    assert "Integration Registry Command Deck".encode("utf-8") in integrations.data
    assert "Plattformar och adapterroller".encode("utf-8") in integrations.data
    assert "Source Of Truth".encode("utf-8") in integrations.data
    assert "Adapterstatus och bryggor".encode("utf-8") in integrations.data
    assert "Delade kontrakt för fältläget".encode("utf-8") in integrations.data
    assert b"mobile_work_order_contract" in integrations.data
    assert b"mobile_time_entry_contract" in integrations.data
    assert "Arbetsorder till webbuppföljning".encode("utf-8") in integrations.data
    assert b"Work order assigned" in integrations.data
    assert b"Time entry created" in integrations.data
    assert "Integrationshändelser".encode("utf-8") in integrations.data
    assert b"finance.project_structure" in integrations.data

=======
>>>>>>> Stashed changes
    admin_users = client.get("/admin/users")
    assert admin_users.status_code == 200
    assert "User Command Registry".encode("utf-8") in admin_users.data
    assert "Admin Control Surface".encode("utf-8") in admin_users.data


def test_dashboard_and_home_surfaces_render_guided_start_ui(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert response.status_code == 302

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Kalkyl Command Center".encode("utf-8") in dashboard.data
    assert "Welcome to Kalkyl Command Center".encode("utf-8") in dashboard.data
    assert "Rekommenderad riktning".encode("utf-8") in dashboard.data
<<<<<<< Updated upstream
    assert "Från ERP till produktion och BI".encode("utf-8") in dashboard.data
    assert "SAP-motsvarighet".encode("utf-8") in dashboard.data
    assert "ACC-motsvarighet".encode("utf-8") in dashboard.data
    assert "Primavera-motsvarighet".encode("utf-8") in dashboard.data
    assert "Power BI-motsvarighet".encode("utf-8") in dashboard.data
=======
>>>>>>> Stashed changes

    homepage = client.get("/homepage")
    assert homepage.status_code == 200
    assert "Bygg ditt arbetsflöde panel för panel".encode("utf-8") in homepage.data
    assert "Best next step".encode("utf-8") in homepage.data
