from __future__ import annotations


def _login_session(client, roles=None):
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "dashboard_admin"}
        session["roles"] = list(roles or ["ADMIN"])
        session["_csrf_token"] = "dashboard-csrf-token"


def test_dashboard_create_requires_csrf(app_instance):
    client = app_instance.test_client()
    _login_session(client)

    response = client.post("/api/dashboards", json={"name": "CSRF blocked"})

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_dashboard_create_allows_valid_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client)

    import routes.dashboards_api as dashboards_api

    monkeypatch.setattr(
        dashboards_api.DashboardsService,
        "create_dashboard",
        lambda self, user_id, payload: {
            "dashboard_id": 55,
            "name": payload["name"],
            "description": payload.get("description", ""),
        },
    )

    response = client.post(
        "/api/dashboards",
        json={"name": "Allowed dashboard"},
        headers={"X-CSRF-Token": "dashboard-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["dashboard"]["dashboard_id"] == 55


def test_dashboard_widget_create_requires_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client)

    import routes.dashboards_api as dashboards_api

    monkeypatch.setattr(dashboards_api.PermissionsService, "can_edit", lambda self, dashboard_id, user_id=None, roles=None: True)
    monkeypatch.setattr(dashboards_api.PermissionsService, "roles", lambda self: {"ADMIN"})

    response = client.post(
        "/api/dashboards/10/widgets",
        json={"widget_type": "metric", "position": {"x": 0, "y": 0, "w": 3, "h": 2}},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_dashboard_widget_create_allows_valid_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client)

    import routes.dashboards_api as dashboards_api

    monkeypatch.setattr(dashboards_api.PermissionsService, "can_edit", lambda self, dashboard_id, user_id=None, roles=None: True)
    monkeypatch.setattr(dashboards_api.PermissionsService, "roles", lambda self: {"ADMIN"})
    monkeypatch.setattr(
        dashboards_api.WidgetsService,
        "create_widget",
        lambda self, dashboard_id, payload: {"widget_id": 77, "dashboard_id": dashboard_id, **payload},
    )

    response = client.post(
        "/api/dashboards/10/widgets",
        json={"widget_type": "metric", "position": {"x": 0, "y": 0, "w": 3, "h": 2}},
        headers={"X-CSRF-Token": "dashboard-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["widget"]["widget_id"] == 77


def test_display_route_create_requires_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client)

    import routes.dashboards_api as dashboards_api

    monkeypatch.setattr(dashboards_api.PermissionsService, "can_share", lambda self, dashboard_id, user_id=None, roles=None: True)
    monkeypatch.setattr(dashboards_api.PermissionsService, "roles", lambda self: {"ADMIN"})

    response = client.post("/api/display-routes", json={"dashboard_id": 10, "title": "Lobby"})

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_dashboard_permission_add_requires_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client)

    import routes.dashboards_api as dashboards_api

    monkeypatch.setattr(dashboards_api.PermissionsService, "can_share", lambda self, dashboard_id, user_id=None, roles=None: True)
    monkeypatch.setattr(dashboards_api.PermissionsService, "roles", lambda self: {"ADMIN"})

    response = client.post(
        "/api/dashboards/10/permissions",
        json={"subject_type": "USER", "subject_id": 2, "can_view": True},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"
