from __future__ import annotations

import time


def _login_admin(client):
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "demo_admin", "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]
        session["_roles_checked_at"] = time.time()
        session["_csrf_token"] = "team-task-csrf-token"


def test_team_page_and_add_route_work(app_instance):
    client = app_instance.test_client()
    _login_admin(client)

    page = client.get("/team")
    assert page.status_code == 200
    assert b"Team" in page.data

    team_name = f"DEMO Route Team {int(time.time() * 1000)}"
    create = client.post(
        "/team/add",
        data={"team_name": team_name, "description": "Created in route test", "area_id": "", "csrf_token": "team-task-csrf-token"},
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert team_name.encode("utf-8") in create.data


def test_team_add_route_requires_csrf(app_instance):
    client = app_instance.test_client()
    _login_admin(client)

    create = client.post(
        "/team/add",
        data={"team_name": "Blocked Team", "description": "Missing token", "area_id": ""},
        follow_redirects=False,
    )
    assert create.status_code == 302
    assert create.headers["Location"].endswith("/team/")


def test_task_route_rejects_invalid_dates_and_allows_create(app_instance):
    client = app_instance.test_client()
    _login_admin(client)
    task_name = f"DEMO Route Task {int(time.time() * 1000)}"

    invalid = client.post(
        "/task/",
        json={"name": "Broken", "start_date": "2026-03-10", "end_date": "2026-03-01"},
        headers={"X-CSRF-Token": "team-task-csrf-token"},
    )
    assert invalid.status_code == 400
    assert invalid.get_json()["error"] == "start_date must be <= end_date"

    created = client.post(
        "/task/",
        json={
            "project_id": 1,
            "name": task_name,
            "description": "Legacy API route coverage",
            "status": "planned",
            "start_date": "2026-03-01",
            "end_date": "2026-03-10",
        },
        headers={"X-CSRF-Token": "team-task-csrf-token"},
    )
    assert created.status_code == 201
    payload = created.get_json()
    assert payload["name"] == task_name

    listing = client.get("/task/")
    assert listing.status_code == 200
    names = [row["name"] for row in listing.get_json() if row.get("name") == task_name]
    assert names == [task_name]


def test_task_route_requires_login_and_csrf(app_instance):
    client = app_instance.test_client()

    unauthorized = client.get("/task/")
    assert unauthorized.status_code == 302
    assert "/auth/login" in unauthorized.headers["Location"]

    _login_admin(client)
    missing_csrf = client.post(
        "/task/",
        json={"name": "No token", "start_date": "2026-03-01", "end_date": "2026-03-02"},
    )
    assert missing_csrf.status_code == 400
    payload = missing_csrf.get_json()
    assert payload is not None
    assert payload["message"] == "invalid csrf token"
