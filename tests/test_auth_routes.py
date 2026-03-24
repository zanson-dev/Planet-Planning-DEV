from __future__ import annotations


def test_register_page_and_invalid_register_error(app_instance, monkeypatch, auth_form_post):
    client = app_instance.test_client()
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes

    page = client.get("/auth/register")
    assert page.status_code == 200

    import views.auth.auth_views as auth_views

    monkeypatch.setattr(
        auth_views.AuthService,
        "register",
        lambda self, username, password, email_address, role_id=None: (_ for _ in ()).throw(ValueError("invalid registration")),
    )

    invalid = auth_form_post(
        client,
        "/auth/register",
        {"username": "demo", "password": "short", "email_address": "demo@example.com"},
        follow_redirects=False,
    )
    assert invalid.status_code == 200
    assert b"invalid registration" in invalid.data
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "auth.register_failed"
    assert events[-1]["message"] == "invalid_registration"
=======
>>>>>>> Stashed changes


def test_logout_clears_session_and_redirects(app_instance):
    client = app_instance.test_client()
<<<<<<< Updated upstream
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()
=======
>>>>>>> Stashed changes
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "demo_admin", "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]

    response = client.get("/auth/logout", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")

    with client.session_transaction() as session:
        assert "user" not in session
<<<<<<< Updated upstream
    assert events[-1]["event_type"] == "auth.logout"


def test_successful_login_logs_session_started(app_instance, monkeypatch, auth_form_post):
    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    import views.auth.auth_views as auth_views

    monkeypatch.setattr(
        auth_views.AuthService,
        "login",
        lambda self, username, password: {"user_id": 7, "username": username, "roles": ["ADMIN"]},
    )

    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert any(event["event_type"] == "auth.login_success" for event in events)
    assert any(event["event_type"] == "auth.session_started" for event in events)


def test_login_invalid_csrf_is_security_logged(app_instance):
    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    response = client.post(
        "/auth/login",
        data={"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert events[-1]["event_type"] == "security.csrf_rejected"
    assert events[-1]["message"] == "invalid_csrf_token"
    assert events[-1]["payload"]["scope"] == "auth.login"


def test_register_invalid_csrf_is_security_logged(app_instance):
    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    response = client.post(
        "/auth/register",
        data={"username": "demo", "password": "password123", "email_address": "demo@example.com"},
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert events[-1]["event_type"] == "security.csrf_rejected"
    assert events[-1]["message"] == "invalid_csrf_token"
    assert events[-1]["payload"]["scope"] == "auth.register"
=======
>>>>>>> Stashed changes
