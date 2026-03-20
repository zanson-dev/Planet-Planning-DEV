from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_use_refactored_project_mutation_routes(app_instance, demo_seeded, auth_form_post, session_csrf_headers):
    assert demo_seeded["projects"] >= 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302
    csrf_headers = session_csrf_headers(client)

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
        deviation_row = conn.execute(
            "SELECT deviation_id FROM project_deviation WHERE title = ?",
            (demo_data.DEMO_PROJECT_DEVIATION["title"],),
        ).fetchone()

    assert project_row is not None
    assert deviation_row is not None
    project_id = int(project_row[0])
    deviation_id = int(deviation_row[0])

    issue_title = "Route Refactor Issue"
    issue_create = client.post(
        f"/projects/active/{project_id}/issues/data",
        json={"title": issue_title, "description": "Created through refactored route"},
        headers=csrf_headers,
    )
    assert issue_create.status_code == 200
    assert issue_create.get_json()["status"] == "success"

    issues_data = client.get(f"/projects/active/{project_id}/issues/data")
    assert issues_data.status_code == 200
    issues_payload = issues_data.get_json()
    assert issues_payload is not None
    assert any(issue["issue_title"] == issue_title for issue in issues_payload["issues"])

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        issue_row = conn.execute(
            "SELECT issue_id FROM issues WHERE issue_title = ? ORDER BY issue_id DESC LIMIT 1",
            (issue_title,),
        ).fetchone()
    assert issue_row is not None
    issue_id = int(issue_row[0])

    issue_delete = client.delete(f"/projects/active/{project_id}/issues/{issue_id}", headers=csrf_headers)
    assert issue_delete.status_code == 200
    assert issue_delete.get_json()["deleted_id"] == issue_id

    note_create = client.post(
        f"/projects/active/{project_id}/deviations/{deviation_id}/notes",
        json={"note": "Route Refactor Note"},
        headers=csrf_headers,
    )
    assert note_create.status_code == 201
    note_payload = note_create.get_json()
    assert note_payload is not None
    note_id = int(note_payload["note"]["note_id"])

    note_delete = client.delete(
        f"/projects/active/{project_id}/deviations/{deviation_id}/notes/{note_id}",
        headers=csrf_headers,
    )
    assert note_delete.status_code == 200
    assert note_delete.get_json()["deleted_id"] == note_id

    time_create = client.post(
        f"/projects/active/{project_id}/time-entries",
        json={"entry_date": "2026-03-20", "hours": 2.5, "notes": "Route Refactor Time"},
        headers=csrf_headers,
    )
    assert time_create.status_code == 201
    time_payload = time_create.get_json()
    assert time_payload is not None
    time_entry_id = int(time_payload["entry"]["id"])
    assert time_payload["entry"]["notes"] == "Route Refactor Time"

    time_delete = client.delete(f"/projects/active/time-entries/{time_entry_id}", headers=csrf_headers)
    assert time_delete.status_code == 200
    assert time_delete.get_json()["deleted_id"] == time_entry_id

    diary_create = client.post(
        f"/projects/active/{project_id}/diary",
        json={
            "entry_date": "2026-03-20",
            "headline": "Route Refactor Diary",
            "progress_notes": "Progress via refactored route",
            "blockers": "None",
        },
        headers=csrf_headers,
    )
    assert diary_create.status_code == 201
    diary_payload = diary_create.get_json()
    assert diary_payload is not None
    diary_id = int(diary_payload["entry"]["id"])
    assert diary_payload["entry"]["headline"] == "Route Refactor Diary"

    diary_delete = client.delete(f"/projects/active/diary/{diary_id}", headers=csrf_headers)
    assert diary_delete.status_code == 200
    assert diary_delete.get_json()["deleted_id"] == diary_id

    schedule_create = client.post(
        f"/projects/active/{project_id}/schedule/tasks",
        json={
            "name": "Route Refactor Task",
            "start": "2026-03-20",
            "end": "2026-03-22",
            "progress": 10,
        },
        headers=csrf_headers,
    )
    assert schedule_create.status_code == 201
    schedule_payload = schedule_create.get_json()
    assert schedule_payload is not None
    task_id = int(schedule_payload["task"]["id"])

    schedule_update = client.put(
        f"/projects/active/schedule/tasks/{task_id}",
        json={"name": "Route Refactor Task Updated", "progress": 40},
        headers=csrf_headers,
    )
    assert schedule_update.status_code == 200
    assert schedule_update.get_json()["task"]["name"] == "Route Refactor Task Updated"

    schedule_delete = client.delete(
        f"/projects/active/schedule/tasks/{task_id}",
        headers=csrf_headers,
    )
    assert schedule_delete.status_code == 200
