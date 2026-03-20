from __future__ import annotations

import sqlite3

from scripts import demo_data


def _session_csrf_token(client) -> str:
    with client.session_transaction() as session:
        return str(session.get("_csrf_token") or "")


def test_demo_admin_can_apply_cost_category_mapping_to_seeded_incoming_approval(app_instance, demo_seeded, auth_form_post):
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
        conn.row_factory = sqlite3.Row
        pending_row = conn.execute(
            "SELECT incoming_id FROM incoming_invoice WHERE supplier_name = ?",
            ("DEMO Incoming Pending Leverantor AB",),
        ).fetchone()
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1 OFFSET 1"
        ).fetchone()
        cost_category_row = conn.execute(
            """
            SELECT category_id, name
              FROM cost_category
             WHERE name = ?
             ORDER BY category_id ASC
             LIMIT 1
            """,
            ("VVS - Ventilation",),
        ).fetchone()
        account_row = conn.execute(
            "SELECT account_number, name FROM account WHERE is_active = 1 ORDER BY account_number ASC LIMIT 1"
        ).fetchone()

    assert pending_row is not None
    assert project_row is not None
    assert cost_category_row is not None
    assert account_row is not None

    incoming_id = int(pending_row["incoming_id"])
    project_id = int(project_row["project_id"])
    cost_category_id = int(cost_category_row["category_id"])
    cost_category_name = str(cost_category_row["name"])
    account_number = str(account_row["account_number"])
    csrf_token = _session_csrf_token(client)

    mapping_response = client.post(
        f"/settings/economy/cost-categories/{cost_category_id}/map?tab=project_mapping",
        data={"account_number": account_number, "csrf_token": csrf_token},
        follow_redirects=True,
    )
    assert mapping_response.status_code == 200
    assert b"Cost category account mapping" in mapping_response.data
    assert cost_category_name.encode("utf-8") in mapping_response.data
    assert account_number.encode("utf-8") in mapping_response.data

    approve_payload = {
        "project_id": str(project_id),
        "alloc_cost_category_id": str(cost_category_id),
        "alloc_account_number": "",
        "alloc_amount": "35000",
        "alloc_note": "Seeded cost-category mapping allocation",
        "approved_note": "Seeded mapped approval step",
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
    assert b"Active allocation" in second_approve.data
    assert cost_category_name.encode("utf-8") in second_approve.data
    assert account_number.encode("utf-8") in second_approve.data
    assert b"35000.00 SEK" in second_approve.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        allocation_row = conn.execute(
            """
            SELECT cost_category_id, account_number, amount, note
              FROM incoming_invoice_allocation
             WHERE incoming_id = ? AND is_active = 1
             ORDER BY allocation_id DESC
             LIMIT 1
            """,
            (incoming_id,),
        ).fetchone()

    assert allocation_row is not None
    assert int(allocation_row["cost_category_id"]) == cost_category_id
    assert str(allocation_row["account_number"]) == account_number
    assert float(allocation_row["amount"]) == 35000.0
    assert str(allocation_row["note"]) == "Seeded cost-category mapping allocation"
