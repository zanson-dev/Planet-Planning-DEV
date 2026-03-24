from __future__ import annotations

import time


def _login_session(client, *, roles: list[str], user_id: int = 1):
    with client.session_transaction() as session:
        session["user"] = {"user_id": user_id, "username": "system-admin", "roles": roles}
        session["roles"] = roles
        session["_roles_checked_at"] = time.time()
        session["_csrf_token"] = "test-csrf-token"


def test_system_timers_api_requires_admin_but_renders_for_admin(app_instance):
    client = app_instance.test_client()
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    _login_session(client, roles=["USER"])
    forbidden = client.get("/system/api/timers")
    assert forbidden.status_code == 403
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "security.authorization_denied"
    assert events[-1]["message"] == "role_denied"
    assert events[-1]["payload"]["gate"] == "system.admin"
=======
>>>>>>> Stashed changes

    _login_session(client, roles=["ADMIN"])
    ok = client.get("/system/api/timers")
    assert ok.status_code == 200
    payload = ok.get_json()
    assert "timers" in payload
    assert isinstance(payload["timers"], list)


def test_user_settings_api_get_and_update(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"], user_id=42)

    get_response = client.get("/api/settings")
    assert get_response.status_code == 200
    payload = get_response.get_json()
    assert payload["status"] == "success"
    assert isinstance(payload["settings"], dict)

    update_response = client.post(
        "/api/settings",
        json={"theme_preset": "dark", "workspace_default_route": "/dashboard", "workspace_max_panels": 3},
        headers={"X-CSRF-Token": "test-csrf-token"},
    )
    assert update_response.status_code == 200
    payload = update_response.get_json()
    assert payload["status"] == "success"
    assert payload["settings"]["theme_preset"] == "dark"
    assert payload["settings"]["workspace_default_route"] == "/dashboard"
    assert payload["settings"]["workspace_max_panels"] == 3


def test_user_settings_api_rejects_missing_csrf(app_instance):
    client = app_instance.test_client()
    _login_session(client, roles=["USER"], user_id=42)

    update_response = client.post(
        "/api/settings",
        json={"theme_preset": "dark"},
    )
    assert update_response.status_code == 400
    payload = update_response.get_json()
    assert payload["status"] == "error"
    assert payload["message"] == "invalid csrf token"


def test_system_timers_update_requires_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import views.system.system_views as system_views

    monkeypatch.setattr(system_views.SystemMutationService, "update_timer", lambda self, job_key, payload: {"job_key": job_key, **payload})

    response = client.patch(
        "/system/api/timers/demo-job",
        json={"is_enabled": True},
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"


def test_system_timers_update_allows_valid_csrf(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_session(client, roles=["ADMIN"])

    import views.system.system_views as system_views

    monkeypatch.setattr(
        system_views.SystemMutationService,
        "update_timer",
        lambda self, job_key, payload: {
            "job_key": job_key,
            "is_enabled": bool(payload.get("is_enabled")),
            "allowed_now": bool(payload.get("is_enabled")),
            "window_start": payload.get("window_start"),
            "window_end": payload.get("window_end"),
            "days_list": payload.get("days", []),
        },
    )

    response = client.patch(
        "/system/api/timers/demo-job",
        json={"is_enabled": True, "days": [1, 2]},
        headers={"X-CSRF-Token": "test-csrf-token"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload is not None
    assert payload["status"] == "success"
    assert payload["timer"]["job_key"] == "demo-job"
    assert payload["timer"]["is_enabled"] is True
