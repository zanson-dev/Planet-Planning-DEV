from __future__ import annotations

import sqlite3
<<<<<<< Updated upstream
from pathlib import Path

from invoices.services.storage import incoming_current_pdf, outgoing_current_pdf, relpath_for, storage_root
from scripts import demo_data


def _write_minimal_pdf(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")


def _ensure_pdf_relpath(app_instance, *, table: str, id_column: str, row_id: int, pdf_relpath: str) -> str:
    if pdf_relpath:
        return pdf_relpath
    with app_instance.app_context():
        if table == "incoming_invoice":
            pdf_path = incoming_current_pdf(row_id)
        else:
            pdf_path = outgoing_current_pdf(row_id)
        generated_relpath = relpath_for(pdf_path)
    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.execute(
            f"UPDATE {table} SET pdf_relpath = ? WHERE {id_column} = ?",
            (generated_relpath, row_id),
        )
        conn.commit()
    return generated_relpath


=======

from scripts import demo_data


>>>>>>> Stashed changes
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
<<<<<<< Updated upstream


def test_incoming_simulate_is_rate_limited(app_instance, demo_seeded, auth_form_post):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60

    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    first = client.get("/invoices/incoming")
    assert first.status_code == 200
    with client.session_transaction() as session:
        token = str(session.get("_csrf_token") or "")
    assert token

    ok = client.post("/invoices/incoming/simulate", data={"csrf_token": token}, follow_redirects=False)
    assert ok.status_code == 302

    blocked = client.post("/invoices/incoming/simulate", data={"csrf_token": token}, follow_redirects=False)
    assert blocked.status_code == 429
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "incoming.simulate"


def test_incoming_pdf_download_is_rate_limited(app_instance, demo_seeded, auth_form_post):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60

    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        pending_row = conn.execute(
            "SELECT incoming_id, pdf_relpath FROM incoming_invoice WHERE supplier_name = ?",
            ("DEMO Incoming Pending Leverantor AB",),
        ).fetchone()

    assert pending_row is not None
    incoming_id = int(pending_row[0])
    pdf_relpath = _ensure_pdf_relpath(
        app_instance,
        table="incoming_invoice",
        id_column="incoming_id",
        row_id=incoming_id,
        pdf_relpath=str(pending_row[1] or ""),
    )

    with app_instance.app_context():
        _write_minimal_pdf(storage_root() / pdf_relpath)

    ok = client.get(f"/invoices/files/incoming/{incoming_id}/download")
    assert ok.status_code == 200

    blocked = client.get(f"/invoices/files/incoming/{incoming_id}/download")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "incoming.pdf.download"


def test_outgoing_pdf_current_is_rate_limited(app_instance, demo_seeded, auth_form_post):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60

    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute(
            "SELECT invoice_id, pdf_relpath FROM outgoing_invoice WHERE invoice_number = ?",
            (demo_data.DEMO_INVOICE_NUMBER,),
        ).fetchone()

    assert row is not None
    invoice_id = int(row[0])
    pdf_relpath = _ensure_pdf_relpath(
        app_instance,
        table="outgoing_invoice",
        id_column="invoice_id",
        row_id=invoice_id,
        pdf_relpath=str(row[1] or ""),
    )

    with app_instance.app_context():
        _write_minimal_pdf(storage_root() / pdf_relpath)

    ok = client.get(f"/invoices/files/outgoing/{invoice_id}/current")
    assert ok.status_code == 200

    blocked = client.get(f"/invoices/files/outgoing/{invoice_id}/current")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "outgoing.pdf.current"
=======
>>>>>>> Stashed changes
