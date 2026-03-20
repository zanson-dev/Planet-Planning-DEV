from __future__ import annotations


def test_register_page_and_invalid_register_error(app_instance, monkeypatch, auth_form_post):
    client = app_instance.test_client()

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


def test_logout_clears_session_and_redirects(app_instance):
    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "demo_admin", "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]

    response = client.get("/auth/logout", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")

    with client.session_transaction() as session:
        assert "user" not in session
