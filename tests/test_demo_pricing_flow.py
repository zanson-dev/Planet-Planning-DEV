from __future__ import annotations

import sqlite3

from scripts import demo_data


def _session_csrf_token(client) -> str:
    with client.session_transaction() as session:
        return str(session.get("_csrf_token") or "")


def test_demo_admin_pricing_affects_outgoing_invoice_from_project(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["project_time_entries"] == 1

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
        role_row = conn.execute(
            "SELECT role_id FROM role WHERE role_name = ?",
            (demo_data.DEMO_ROLE,),
        ).fetchone()
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
        time_row = conn.execute(
            "SELECT time_entry_id FROM time_entry WHERE notes = ?",
            (demo_data.DEMO_PROJECT_TIME_ENTRY["notes"],),
        ).fetchone()

    assert role_row is not None
    assert project_row is not None
    assert time_row is not None

    role_id = int(role_row["role_id"])
    project_id = int(project_row["project_id"])
    time_entry_id = int(time_row["time_entry_id"])
    csrf_token = _session_csrf_token(client)

    pricing_response = client.post(
        "/settings/economy/pricing/hourly?tab=pricing",
        data={f"hourly_rate_{role_id}": "950", "csrf_token": csrf_token},
        follow_redirects=True,
    )
    assert pricing_response.status_code == 200
    assert b"Economic settings: Pricing" in pricing_response.data
    assert b"950.00" in pricing_response.data

    create_page = client.get(f"/invoices/outgoing/create?project_id={project_id}")
    assert create_page.status_code == 200
    assert b"Create outgoing invoice" in create_page.data
    assert b"demo_admin (ADMIN)" in create_page.data
    assert b"3.5h" in create_page.data
    assert b"950.00" in create_page.data
    assert b"3325.00" in create_page.data

    create_invoice = client.post(
        "/invoices/outgoing/create",
        data={
            "project_id": str(project_id),
            "customer_name": "DEMO Pricing Customer",
            "customer_email": "pricing.demo@kalkyl.local",
            "customer_address": "Prisgatan 1",
            "currency": "SEK",
            "vat_rate": "25",
            "discount_rate": "0",
            "issue_date": "2026-03-20",
            "due_date": "2026-04-19",
            "notes": "Seeded pricing flow invoice",
            "time_entry_id": str(time_entry_id),
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )
    assert create_invoice.status_code == 200
    assert b"DEMO Pricing Customer" in create_invoice.data
    assert b"950.0" in create_invoice.data
    assert b"3.5" in create_invoice.data
    assert demo_data.DEMO_PROJECT_TIME_ENTRY["notes"].encode("utf-8") in create_invoice.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        invoice_row = conn.execute(
            """
            SELECT invoice_id, total_net, total_vat, total_gross
              FROM outgoing_invoice
             WHERE notes = ?
             ORDER BY invoice_id DESC
             LIMIT 1
            """,
            ("Seeded pricing flow invoice",),
        ).fetchone()

        assert invoice_row is not None
        invoice_id = int(invoice_row["invoice_id"])
        assert float(invoice_row["total_net"]) == 3325.0
        assert float(invoice_row["total_vat"]) == 831.25
        assert float(invoice_row["total_gross"]) == 4156.25

        line_row = conn.execute(
            """
            SELECT description, quantity, unit, unit_price, line_type
              FROM outgoing_invoice_line
             WHERE invoice_id = ?
             ORDER BY line_id ASC
             LIMIT 1
            """,
            (invoice_id,),
        ).fetchone()
        assert line_row is not None
        assert str(line_row["description"]).endswith(demo_data.DEMO_PROJECT_TIME_ENTRY["notes"])
        assert float(line_row["quantity"]) == 3.5
        assert str(line_row["unit"]) == "h"
        assert float(line_row["unit_price"]) == 950.0
        assert str(line_row["line_type"]) == "time"

        conn.execute("DELETE FROM outgoing_invoice_version WHERE invoice_id = ?", (invoice_id,))
        conn.execute("DELETE FROM outgoing_invoice_line WHERE invoice_id = ?", (invoice_id,))
        conn.execute("DELETE FROM outgoing_invoice WHERE invoice_id = ?", (invoice_id,))
        conn.commit()
