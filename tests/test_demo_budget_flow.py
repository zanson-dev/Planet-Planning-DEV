from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_reach_seeded_budget_and_project_economy_flow(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["project_budgets"] == 1
    assert demo_seeded["budget_items"] == 3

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
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1 OFFSET 1"
        ).fetchone()

    assert row is not None
    project_id = int(row[0])

    budget_page = client.get(f"/project/{project_id}/budget")
    assert budget_page.status_code == 200
    assert "Budget för".encode("utf-8") in budget_page.data
    assert "Budget and cost center logic".encode("utf-8") in budget_page.data
    assert "Visa hur budgeten blir projektets ekonomiska ram".encode("utf-8") in budget_page.data
    assert b"650,000 SEK" in budget_page.data
    assert b"500,000 SEK" in budget_page.data
    assert b"150,000 SEK" in budget_page.data
    assert "Projektering".encode("utf-8") in budget_page.data
    assert b"VVS" in budget_page.data
    assert b"El &amp; Tele" in budget_page.data

    economy_page = client.get("/projects/active/economy")
    assert economy_page.status_code == 200
    assert b"Project economy overview" in economy_page.data
    assert "Visa den ekonomiska projektstrukturen".encode("utf-8") in economy_page.data
    assert "intern SAP-motsvarighet".encode("utf-8") in economy_page.data
    assert b"500000.00" in economy_page.data
    assert b"DEMO - Nyproduktion Radhus" in economy_page.data
