from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_reach_seeded_incoming_invoice_flow(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["incoming_invoices"] == 2
    assert demo_seeded["incoming_pending_workflows"] >= 1
    assert demo_seeded["incoming_allocations"] == 1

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

    incoming_list = client.get("/invoices/incoming")
    assert incoming_list.status_code == 200
    assert b"Incoming invoices" in incoming_list.data
    assert b"DEMO Incoming Pending Leverantor AB" in incoming_list.data
    assert b"DEMO Incoming Approved Leverantor AB" in incoming_list.data
    assert b"pending" in incoming_list.data
    assert b"approved" in incoming_list.data
    assert f"#{project_id}".encode("utf-8") in incoming_list.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        incoming_row = conn.execute(
            "SELECT incoming_id FROM incoming_invoice WHERE supplier_name = ?",
            ("DEMO Incoming Approved Leverantor AB",),
        ).fetchone()

    assert incoming_row is not None
    incoming_id = int(incoming_row[0])

    incoming_detail = client.get(f"/invoices/incoming/{incoming_id}")
    assert incoming_detail.status_code == 200
    assert "Visa approval-flödet i detalj".encode("utf-8") in incoming_detail.data
    assert "aktiv accounting allocation".encode("utf-8") in incoming_detail.data

    economy_page = client.get("/projects/active/economy")
    assert economy_page.status_code == 200
    assert b"35000.00" in economy_page.data
    assert b"50000.00" in economy_page.data
    assert b"415000.00" in economy_page.data
    assert b"DEMO - Nyproduktion Radhus" in economy_page.data
    assert "Visa den ekonomiska projektstrukturen".encode("utf-8") in economy_page.data
