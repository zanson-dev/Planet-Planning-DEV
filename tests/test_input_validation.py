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
