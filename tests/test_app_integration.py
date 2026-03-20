from __future__ import annotations


def test_create_app_registers_core_routes(app_instance):
    rules = {rule.rule for rule in app_instance.url_map.iter_rules()}

    assert len(rules) >= 100
    assert "/__health.json" in rules
    assert "/auth/login" in rules
    assert "/config/navigation" in rules
    assert "/" in rules
    assert "/dashboard" in rules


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

    homepage = client.get("/homepage")
    assert homepage.status_code == 200
    assert "Bygg ditt arbetsflöde panel för panel".encode("utf-8") in homepage.data
    assert "Best next step".encode("utf-8") in homepage.data
