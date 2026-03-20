from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_outgoing_create_requires_csrf(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    response = client.post(
        "/invoices/outgoing/create",
        data={
            "project_id": "1",
            "customer_name": "Blocked Customer",
            "customer_email": "blocked@example.com",
            "customer_address": "Blocked Street 1",
            "currency": "SEK",
            "vat_rate": "25",
            "discount_rate": "0",
            "issue_date": "2026-03-20",
            "due_date": "2026-04-19",
            "notes": "Missing csrf should fail",
        },
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"invalid csrf token" in response.data


def test_incoming_approve_requires_csrf(app_instance, demo_seeded, auth_form_post):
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

    response = client.post(
        f"/invoices/incoming/{incoming_id}/approve",
        data={
            "project_id": str(project_id),
            "alloc_cost_category_id": "",
            "alloc_account_number": "1000",
            "alloc_amount": "35000",
            "alloc_note": "Blocked approval allocation",
            "approved_note": "Blocked approval step",
        },
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"invalid csrf token" in response.data
