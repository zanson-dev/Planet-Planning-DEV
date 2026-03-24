from __future__ import annotations

from io import BytesIO


def _session_csrf_token(client) -> str:
    with client.session_transaction() as session:
        return str(session.get("_csrf_token") or "")


def test_incoming_upload_rejects_invalid_supplier_email(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    response = client.post(
        "/invoices/incoming/upload",
        data={
            "pdf": (BytesIO(b"%PDF-1.4\nfake pdf"), "incoming.pdf"),
            "supplier_name": "Validation Supplier",
            "supplier_email": "not-an-email",
            "amount": "1200.50",
            "currency": "SEK",
            "due_date": "2026-04-19",
            "csrf_token": _session_csrf_token(client),
        },
        content_type="multipart/form-data",
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"Invalid supplier email" in response.data


def test_incoming_upload_rejects_invalid_pdf_content_type(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    response = client.post(
        "/invoices/incoming/upload",
        data={
            "pdf": (BytesIO(b"%PDF-1.4\nfake pdf"), "incoming.pdf", "text/plain"),
            "supplier_name": "Validation Supplier",
            "supplier_email": "valid@example.com",
            "amount": "1200.50",
            "currency": "SEK",
            "due_date": "2026-04-19",
            "csrf_token": _session_csrf_token(client),
        },
        content_type="multipart/form-data",
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"Invalid PDF content type" in response.data


<<<<<<< Updated upstream
def test_incoming_upload_is_blocked_by_scanner(app_instance, demo_seeded, auth_form_post):
    app_instance.config["INVOICE_UPLOAD_SCAN_ENABLED"] = True
    app_instance.config["INVOICE_UPLOAD_SCAN_BLOCK_PATTERNS"] = "malware-sample-marker"

    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    response = client.post(
        "/invoices/incoming/upload",
        data={
            "pdf": (BytesIO(b"%PDF-1.4\ncontains malware-sample-marker"), "incoming.pdf"),
            "supplier_name": "Validation Supplier",
            "supplier_email": "valid@example.com",
            "amount": "1200.50",
            "currency": "SEK",
            "due_date": "2026-04-19",
            "csrf_token": _session_csrf_token(client),
        },
        content_type="multipart/form-data",
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"Upload blocked by malware scanner" in response.data
    assert events
    assert events[-1]["event_type"] == "security.upload_blocked"
    assert events[-1]["payload"]["source"] == "upload"


def test_incoming_upload_returns_503_when_scan_fails(app_instance, demo_seeded, auth_form_post):
    app_instance.config["INVOICE_UPLOAD_SCAN_ENABLED"] = True

    def _failing_scanner(**_kwargs):
        raise RuntimeError("scanner offline")

    app_instance.config["INVOICE_UPLOAD_SCAN_ADAPTER"] = _failing_scanner
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    response = client.post(
        "/invoices/incoming/upload",
        data={
            "pdf": (BytesIO(b"%PDF-1.4\nclean content"), "incoming.pdf"),
            "supplier_name": "Validation Supplier",
            "supplier_email": "valid@example.com",
            "amount": "1200.50",
            "currency": "SEK",
            "due_date": "2026-04-19",
            "csrf_token": _session_csrf_token(client),
        },
        content_type="multipart/form-data",
        follow_redirects=False,
    )

    assert response.status_code == 503
    assert b"Upload scan failed" in response.data
    assert events
    assert events[-1]["event_type"] == "security.upload_scan_failed"
    assert events[-1]["payload"]["source"] == "upload"


=======
>>>>>>> Stashed changes
def test_hr_documents_rejects_invalid_document_payload(app_instance):
    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "hr_admin"}
        session["roles"] = ["ADMIN"]
        session["_csrf_token"] = "documents-csrf-token"

    response = client.post(
        "/hr/documents",
        data={
            "employee_id": "1",
            "file_name": "../Policy.pdf",
            "file_path": "/docs/policy.pdf",
            "visibility": "secret",
            "csrf_token": "documents-csrf-token",
        },
        follow_redirects=False,
    )

    assert response.status_code == 400
    assert b"file_name must not contain path separators" in response.data
