from __future__ import annotations

import sqlite3

from scripts import demo_data


def _session_csrf_token(client) -> str:
    with client.session_transaction() as session:
        return str(session.get("_csrf_token") or "")


def test_demo_admin_can_approve_seeded_pending_incoming_invoice(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["incoming_invoices"] == 2
    assert demo_seeded["incoming_pending_workflows"] == 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        pending_row = conn.execute(
            "SELECT incoming_id FROM incoming_invoice WHERE supplier_name = ?",
            ("DEMO Incoming Pending Leverantor AB",),
        ).fetchone()
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1 OFFSET 1"
        ).fetchone()

    assert pending_row is not None
    assert project_row is not None
    incoming_id = int(pending_row[0])
    project_id = int(project_row[0])
    csrf_token = _session_csrf_token(client)

    detail_page = client.get(f"/invoices/incoming/{incoming_id}")
    assert detail_page.status_code == 200
    assert b"Verification workflow" in detail_page.data
    assert b"pending" in detail_page.data
    assert b"step 2/3" in detail_page.data

    approve_payload = {
        "project_id": str(project_id),
        "alloc_cost_category_id": "",
        "alloc_account_number": "1000",
        "alloc_amount": "35000",
        "alloc_note": "Seeded approval allocation",
        "approved_note": "Seeded approval step",
        "csrf_token": csrf_token,
    }

    first_approve = client.post(
        f"/invoices/incoming/{incoming_id}/approve",
        data=approve_payload,
        follow_redirects=True,
    )
    assert first_approve.status_code == 200
    assert b"step 3/3" in first_approve.data
    assert b"pending" in first_approve.data

    second_approve = client.post(
        f"/invoices/incoming/{incoming_id}/approve",
        data=approve_payload,
        follow_redirects=True,
    )
    assert second_approve.status_code == 200
    assert b"approved" in second_approve.data
    assert b"step 3/3" in second_approve.data
    assert b"Active allocation" in second_approve.data
    assert b"35000.00 SEK" in second_approve.data

    incoming_list = client.get("/invoices/incoming")
    assert incoming_list.status_code == 200
    assert b"DEMO Incoming Pending Leverantor AB" in incoming_list.data
    assert b"approved" in incoming_list.data

    economy_page = client.get("/projects/active/economy")
    assert economy_page.status_code == 200
    assert b"85000.00" in economy_page.data
    assert b"0.00" in economy_page.data
    assert b"415000.00" in economy_page.data
