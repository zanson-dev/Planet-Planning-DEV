from __future__ import annotations

import sqlite3


def test_app_uses_explicit_session_security_defaults(app_instance):
    assert app_instance.config["SESSION_COOKIE_NAME"] == "planet_planner_session"
    assert app_instance.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app_instance.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app_instance.config["SESSION_COOKIE_SECURE"] is False
    assert app_instance.config["SECURITY_HEADERS_ENABLED"] is True
<<<<<<< Updated upstream
    assert app_instance.config["CSP_ENABLED"] is True
=======
>>>>>>> Stashed changes
    assert app_instance.config["CSRF_ENABLED"] is True
    assert app_instance.config["SESSION_REFRESH_EACH_REQUEST"] is False
    assert app_instance.config["LOGIN_MAX_ATTEMPTS"] == 5
    assert app_instance.config["LOGIN_WINDOW_SECONDS"] == 300
    assert app_instance.config["LOGIN_LOCKOUT_SECONDS"] == 300
<<<<<<< Updated upstream
    assert app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] == 10
    assert app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] == 60
    assert app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] == 120
    assert app_instance.config["MAX_CONTENT_LENGTH"] == 16 * 1024 * 1024
=======
>>>>>>> Stashed changes


def test_login_page_sets_security_headers(app_instance):
    client = app_instance.test_client()
    response = client.get("/auth/login")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "SAMEORIGIN"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response.headers["Permissions-Policy"] == "camera=(), microphone=(), geolocation=()"
    assert response.headers["Cross-Origin-Opener-Policy"] == "same-origin"
<<<<<<< Updated upstream
    assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert response.headers["Origin-Agent-Cluster"] == "?1"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert "script-src 'self' 'unsafe-inline' https://cdn.socket.io" in response.headers["Content-Security-Policy"]
=======
>>>>>>> Stashed changes
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["Pragma"] == "no-cache"


<<<<<<< Updated upstream
def test_authenticated_app_routes_inherit_security_headers(app_instance, demo_seeded, auth_form_post):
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
    assert dashboard.headers["X-Content-Type-Options"] == "nosniff"
    assert dashboard.headers["X-Frame-Options"] == "SAMEORIGIN"
    assert dashboard.headers["Cross-Origin-Opener-Policy"] == "same-origin"
    assert dashboard.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert dashboard.headers["Origin-Agent-Cluster"] == "?1"
    assert "default-src 'self'" in dashboard.headers["Content-Security-Policy"]


=======
>>>>>>> Stashed changes
def test_login_sets_session_cookie_with_security_attributes(app_instance, monkeypatch, auth_form_post):
    client = app_instance.test_client()

    import views.auth.auth_views as auth_views

    monkeypatch.setattr(
        auth_views.AuthService,
        "login",
        lambda self, username, password: {"user_id": 1, "username": username, "roles": ["ADMIN"]},
    )

    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    cookie_header = response.headers.get("Set-Cookie") or ""
    assert "planet_planner_session=" in cookie_header
    assert "HttpOnly" in cookie_header
    assert "SameSite=Lax" in cookie_header


def test_login_is_throttled_after_repeated_failed_attempts(app_instance, auth_form_post):
    client = app_instance.test_client()

    for _ in range(4):
        response = auth_form_post(
            client,
            "/auth/login",
            {"username": "demo_admin", "password": "wrong-password"},
            follow_redirects=False,
        )
        assert response.status_code == 200

    blocked = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "wrong-password"},
        follow_redirects=False,
    )
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"].isdigit()
    assert "För många inloggningsförsök" in blocked.get_data(as_text=True)


def test_auth_form_requires_valid_csrf_token(app_instance):
    client = app_instance.test_client()

    missing_token = client.post(
        "/auth/login",
        data={"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )

    assert missing_token.status_code == 400
    assert "Ogiltig säkerhetstoken.".encode("utf-8") in missing_token.data

    page = client.get("/auth/login")
    assert page.status_code == 200
    assert b'name="csrf_token"' in page.data


def test_display_pin_form_requires_valid_csrf(app_instance):
    db_file = app_instance.config["DB_FILE"]
    with sqlite3.connect(db_file) as db:
        db.row_factory = sqlite3.Row
        existing_dashboard = db.execute(
            "SELECT dashboard_id FROM dashboards WHERE slug = ?",
            ("csrf-display",),
        ).fetchone()
        if existing_dashboard is not None:
            db.execute("DELETE FROM display_routes WHERE route_slug = ?", ("csrf-display",))
            db.execute("DELETE FROM dashboards WHERE dashboard_id = ?", (existing_dashboard["dashboard_id"],))
        db.execute(
            """
            INSERT INTO dashboards (
                owner_user_id, name, description, slug, layout_version, theme_variant, is_archived, created_at, updated_at
            ) VALUES (1, 'CSRF Display', '', 'csrf-display', 1, 'dark-blue', 0, '2026-03-20T00:00:00+00:00', '2026-03-20T00:00:00+00:00')
            """
        )
        dashboard_id = db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        db.execute(
            """
            INSERT INTO display_routes (
                dashboard_id, route_slug, title, description, requires_pin, pin_hash, created_by_user_id, created_at, updated_at
            ) VALUES (?, 'csrf-display', 'CSRF Display', '', 1, ?, 1, '2026-03-20T00:00:00+00:00', '2026-03-20T00:00:00+00:00')
            """,
            (dashboard_id, "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"),
        )
        db.commit()

    client = app_instance.test_client()
    missing = client.post("/display/csrf-display", data={"pin": "1234"}, follow_redirects=False)
    assert missing.status_code == 400
    assert b"invalid csrf token" in missing.data


def test_hr_documents_form_requires_valid_csrf(app_instance):
    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "hr_admin"}
        session["roles"] = ["ADMIN"]
        session["_csrf_token"] = "documents-csrf-token"

    missing = client.post(
        "/hr/documents",
        data={
            "employee_id": "1",
            "file_name": "Policy.pdf",
            "file_path": "/docs/policy.pdf",
        },
        follow_redirects=False,
    )

    assert missing.status_code == 400
    assert b"invalid csrf token" in missing.data
<<<<<<< Updated upstream


def test_html_routes_render_safe_error_page(app_instance):
    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 2, "username": "user"}
        session["roles"] = ["USER"]

    response = client.get("/system/timers")

    assert response.status_code == 403
    body = response.get_data(as_text=True)
    assert "403 - Access denied" in body
    assert "You do not have permission to access this resource." in body


def test_api_routes_render_json_errors(app_instance):
    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 2, "username": "user"}
        session["roles"] = ["USER"]

    response = client.get("/system/api/timers", headers={"Accept": "application/json"})

    assert response.status_code == 403
    assert response.is_json is True
    assert response.get_json() == {
        "status": "error",
        "error": "access_denied",
        "message": "You do not have permission to access this resource.",
    }
=======
>>>>>>> Stashed changes
