from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_reach_seeded_project_operations_flow(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["projects"] >= 1
    assert demo_seeded["project_issues"] == 1
    assert demo_seeded["project_deviations"] == 1
    assert demo_seeded["deviation_notes"] == 1
    assert demo_seeded["project_time_entries"] == 1
    assert demo_seeded["project_diary_entries"] == 1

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
        deviation_row = conn.execute(
            "SELECT deviation_id FROM project_deviation WHERE title = ?",
            (demo_data.DEMO_PROJECT_DEVIATION["title"],),
        ).fetchone()

    assert row is not None
    assert deviation_row is not None
    project_id = int(row[0])
    deviation_id = int(deviation_row[0])

    details_page = client.get(f"/project/{project_id}/details")
    assert details_page.status_code == 200
    assert demo_data.DEMO_PROJECT_ISSUE["title"].encode("utf-8") in details_page.data
    assert demo_data.DEMO_PROJECT_DEVIATION["title"].encode("utf-8") in details_page.data
    assert demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"].encode("utf-8") in details_page.data

    issues_page = client.get(f"/project/{project_id}/issues")
    assert issues_page.status_code == 200
    assert demo_data.DEMO_PROJECT_ISSUE["title"].encode("utf-8") in issues_page.data
    assert demo_data.DEMO_PROJECT_ISSUE["description"].encode("utf-8") in issues_page.data

    deviations_page = client.get(f"/project/{project_id}/deviations")
    assert deviations_page.status_code == 200
    assert demo_data.DEMO_PROJECT_DEVIATION["title"].encode("utf-8") in deviations_page.data
    assert demo_data.DEMO_PROJECT_DEVIATION["impact"].encode("utf-8") in deviations_page.data

    deviation_detail_page = client.get(f"/project/{project_id}/deviations/{deviation_id}")
    assert deviation_detail_page.status_code == 200
    assert demo_data.DEMO_PROJECT_DEVIATION_NOTE.encode("utf-8") in deviation_detail_page.data
    assert demo_data.DEMO_PROJECT_TIME_ENTRY["notes"].encode("utf-8") in deviation_detail_page.data
    assert b"3.50" in deviation_detail_page.data

    time_page = client.get(f"/project/{project_id}/time")
    assert time_page.status_code == 200
    assert demo_data.DEMO_PROJECT_DEVIATION["title"].encode("utf-8") in time_page.data
    assert demo_data.DEMO_PROJECT_TIME_ENTRY["notes"].encode("utf-8") in time_page.data

    diary_page = client.get(f"/project/{project_id}/diary")
    assert diary_page.status_code == 200
    assert demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"].encode("utf-8") in diary_page.data
    assert demo_data.DEMO_PROJECT_DIARY_ENTRY["progress_notes"].encode("utf-8") in diary_page.data
    assert demo_data.DEMO_PROJECT_DIARY_ENTRY["blockers"].encode("utf-8") in diary_page.data
