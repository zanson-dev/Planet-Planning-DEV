from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_reach_seeded_schedule_flow(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["projects"] >= 1
    assert demo_seeded["project_gantt_tasks"] == 3

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()

    assert row is not None
    project_id = int(row[0])

    schedule_page = client.get(f"/project/{project_id}/schedule")
    assert schedule_page.status_code == 200
    assert "Gantt-schema".encode("utf-8") in schedule_page.data
    assert b'id="summary-total">3<' in schedule_page.data
    assert b'id="summary-done">1<' in schedule_page.data
    assert b'id="summary-progress">1<' in schedule_page.data
    assert b'id="summary-not-started">1<' in schedule_page.data
    assert b'id="summary-delayed">0<' in schedule_page.data
<<<<<<< Updated upstream
    assert "Work breakdown i tidsplanen".encode("utf-8") in schedule_page.data
    assert b"WP-01" in schedule_page.data
    assert b"WP-02" in schedule_page.data
    assert "Dokumentberedskap i tidsplanen".encode("utf-8") in schedule_page.data
    assert "Production release".encode("utf-8") in schedule_page.data
    assert "A-101 Plan 01 Samordning".encode("utf-8") in schedule_page.data
    assert "Ventilation zon B".encode("utf-8") in schedule_page.data
=======
>>>>>>> Stashed changes

    schedule_tasks = client.get(f"/project/{project_id}/schedule/tasks")
    assert schedule_tasks.status_code == 200
    payload = schedule_tasks.get_json()
    assert payload is not None
    assert payload["summary"] == {
        "total": 3,
        "done": 1,
        "in_progress": 1,
        "not_started": 1,
        "delayed": 0,
    }

    task_names = [task["name"] for task in payload["tasks"]]
    assert [task["name"] for task in demo_data.DEMO_GANTT_TASKS] == task_names
    assert payload["tasks"][0]["progress"] == 100.0
    assert payload["tasks"][1]["progress"] == 45.0
    assert payload["tasks"][2]["progress"] == 0.0
