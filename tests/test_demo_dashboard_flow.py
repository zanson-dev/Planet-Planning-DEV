from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_seeded_dashboard_routes_show_seeded_dashboard(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["dashboards"] == 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    dashboard_list = client.get("/dashboards")
    assert dashboard_list.status_code == 200
    assert demo_data.DEMO_DASHBOARD_NAME.encode("utf-8") in dashboard_list.data
    assert "Rekommenderad ordning".encode("utf-8") in dashboard_list.data
    assert "Dashboard-steget i demon".encode("utf-8") in dashboard_list.data
    assert "widgetarna redan är seedade".encode("utf-8") in dashboard_list.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute(
            "SELECT dashboard_id FROM dashboards WHERE slug = ?",
            (demo_data.DEMO_DASHBOARD_SLUG,),
        ).fetchone()

    assert row is not None
    dashboard_id = int(row[0])

    dashboard_view = client.get(f"/dashboards/{dashboard_id}")
    assert dashboard_view.status_code == 200
    assert demo_data.DEMO_DASHBOARD_NAME.encode("utf-8") in dashboard_view.data
    assert "Projektoversikt".encode("utf-8") in dashboard_view.data
<<<<<<< Updated upstream
    assert "Enterprise signals från projektstyrningen".encode("utf-8") in dashboard_view.data
    assert "Document release".encode("utf-8") in dashboard_view.data
    assert "Production controls".encode("utf-8") in dashboard_view.data
    assert "Risk pressure".encode("utf-8") in dashboard_view.data
    assert "Mobile work order".encode("utf-8") in dashboard_view.data
    assert "Mobile time handoff".encode("utf-8") in dashboard_view.data
=======
>>>>>>> Stashed changes
