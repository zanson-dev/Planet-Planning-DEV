from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_seeded_invoice_routes_show_seeded_invoice(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["invoices"] == 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    invoice_list = client.get("/invoices/outgoing")
    assert invoice_list.status_code == 200
    assert "Outgoing invoices".encode("utf-8") in invoice_list.data
    assert demo_data.DEMO_INVOICE_NUMBER.encode("utf-8") in invoice_list.data
    assert "DEMO Bygg Nord AB".encode("utf-8") in invoice_list.data
    assert "Visa fakturaflödet".encode("utf-8") in invoice_list.data
    assert "utgående demofaktura".encode("utf-8") in invoice_list.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute(
            "SELECT invoice_id FROM outgoing_invoice WHERE invoice_number = ?",
            (demo_data.DEMO_INVOICE_NUMBER,),
        ).fetchone()

    assert row is not None
    invoice_id = int(row[0])

    invoice_detail = client.get(f"/invoices/outgoing/{invoice_id}")
    assert invoice_detail.status_code == 200
    assert demo_data.DEMO_INVOICE_NUMBER.encode("utf-8") in invoice_detail.data
    assert "Projektering och planering".encode("utf-8") in invoice_detail.data
    assert "Material och inkop".encode("utf-8") in invoice_detail.data
    assert "Visa den färdiga kundfakturan".encode("utf-8") in invoice_detail.data
    assert "PDF-previewen".encode("utf-8") in invoice_detail.data
