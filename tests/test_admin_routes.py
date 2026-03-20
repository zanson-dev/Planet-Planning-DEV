from __future__ import annotations

import sqlite3

from scripts import demo_data


def _login_admin(client, auth_form_post) -> None:
    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert response.status_code == 302


def test_admin_roles_fetch_create_and_users_page(app_instance, demo_seeded, auth_form_post, page_csrf_headers):
    client = app_instance.test_client()
    _login_admin(client, auth_form_post)

    roles_page = client.get("/admin/roles")
    assert roles_page.status_code == 200
    assert "Role Command Matrix".encode("utf-8") in roles_page.data
    assert "Role Control Surface".encode("utf-8") in roles_page.data
    fetch_headers = {"X-Requested-With": "fetch", **page_csrf_headers(client, "/admin/roles")}

    create_role = client.post(
        "/admin/roles/create",
        data={"role_name": "DEMO_TEST_ROLE", "role_description": "Refactor route regression"},
        headers=fetch_headers,
    )
    assert create_role.status_code == 200
    payload = create_role.get_json()
    assert payload["status"] == "success"
    assert payload["role"]["role_name"] == "DEMO_TEST_ROLE"

    missing_csrf = client.post(
        "/admin/roles/create",
        data={"role_name": "DEMO_TEST_ROLE_2", "role_description": "Missing csrf"},
        headers={"X-Requested-With": "fetch"},
    )
    assert missing_csrf.status_code == 400
    assert missing_csrf.get_json()["message"] == "invalid csrf token"

    users_page = client.get("/admin/users")
    assert users_page.status_code == 200
    assert b"demo_admin" in users_page.data

    perms_page = client.get("/admin/perms")
    assert perms_page.status_code == 200
    assert "Permission Command Matrix".encode("utf-8") in perms_page.data
    assert "Permission Control Surface".encode("utf-8") in perms_page.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.execute("DELETE FROM role WHERE role_name = ?", ("DEMO_TEST_ROLE",))
        conn.commit()


def test_admin_users_fetch_update_rejects_short_password(app_instance, demo_seeded, auth_form_post, page_csrf_headers):
    client = app_instance.test_client()
    _login_admin(client, auth_form_post)

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute("SELECT user_id FROM user WHERE username = ?", ("demo_admin",)).fetchone()
    assert row is not None
    user_id = int(row[0])

    fetch_headers = {"X-Requested-With": "fetch", **page_csrf_headers(client, "/admin/users")}

    update_user = client.post(
        f"/admin/users/{user_id}/update",
        data={"username": "demo_admin", "email_address": "demo_admin@example.com"},
        headers=fetch_headers,
    )
    assert update_user.status_code == 200
    payload = update_user.get_json()
    assert payload["status"] == "success"
    assert payload["username"] == "demo_admin"

    short_password = client.post(
        f"/admin/users/{user_id}/password",
        data={"new_password": "123"},
        headers=fetch_headers,
    )
    assert short_password.status_code == 400
    payload = short_password.get_json()
    assert payload["status"] == "error"
    assert payload["message"] == "password too short"
