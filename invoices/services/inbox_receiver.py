from __future__ import annotations

import email
import hashlib
import imaplib
import os
from dataclasses import dataclass
from datetime import datetime
from email.message import Message
from email.policy import default
from email.utils import parseaddr
from typing import Iterable

from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.pdf_parser import extract_pdf_metadata
from invoices.services.storage import incoming_current_pdf, incoming_version_pdf, relpath_for
from invoices.services.upload_scan import (
    UploadScanBlocked,
    UploadScanFailed,
    discard_quarantine_file,
    quarantine_and_scan_incoming_pdf,
)


@dataclass(frozen=True)
class InboxMessage:
    uid: bytes
    subject: str


def _assert_prod(invoice_mode: str):
    if (invoice_mode or "dev").lower() != "prod":
        raise RuntimeError("Inbox polling is disabled unless INVOICE_MODE=prod")


def _iter_attachments(msg: Message) -> Iterable[tuple[str, bytes, str]]:
    for part in msg.walk():
        if part.get_content_maintype() == "multipart":
            continue
        disp = part.get("Content-Disposition") or ""
        if "attachment" not in disp.lower():
            continue
        filename = part.get_filename() or "attachment"
        content_type = part.get_content_type() or "application/octet-stream"
        payload = part.get_payload(decode=True) or b""
        yield filename, payload, content_type


def poll_inbox_once(*, invoice_mode: str) -> list[InboxMessage]:
    """
    Production-ready IMAP poller (one pass).

    Safety:
      - Must only be used when INVOICE_MODE=prod.
      - Credentials are read from environment variables only.
    """

    _assert_prod(invoice_mode)

    host = os.getenv("INVOICE_IMAP_HOST") or ""
    port = int(os.getenv("INVOICE_IMAP_PORT") or "993")
    username = os.getenv("INVOICE_IMAP_USERNAME") or ""
    password = os.getenv("INVOICE_IMAP_PASSWORD") or ""
    mailbox = os.getenv("INVOICE_IMAP_MAILBOX") or "INBOX"

    if not host or not username or not password:
        raise RuntimeError("Missing IMAP configuration env vars (INVOICE_IMAP_*)")

    found: list[InboxMessage] = []
    with imaplib.IMAP4_SSL(host, port) as M:
        M.login(username, password)
        M.select(mailbox)
        typ, data = M.search(None, "UNSEEN")
        if typ != "OK":
            return []
        for uid in data[0].split():
            typ, msg_data = M.fetch(uid, "(RFC822)")
            if typ != "OK" or not msg_data or not msg_data[0]:
                continue
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw, policy=default)
            found.append(InboxMessage(uid=uid, subject=str(msg.get("Subject") or "")))
        M.close()
        M.logout()

    return found


def extract_pdf_attachments(raw_email_bytes: bytes) -> list[tuple[str, bytes]]:
    msg = email.message_from_bytes(raw_email_bytes, policy=default)
    out: list[tuple[str, bytes]] = []
    for filename, payload, content_type in _iter_attachments(msg):
        name = (filename or "").lower()
        if content_type == "application/pdf" or name.endswith(".pdf"):
            out.append((filename, payload))
    return out


def receive_incoming_invoices(
    db,
    *,
    invoice_mode: str,
    created_by: int | None = None,
    scanner_logger=None,
) -> dict[str, object]:
    """
    Production-ready receiver that:
      - polls an IMAP inbox
      - extracts PDF attachments
      - stores each PDF as an incoming invoice (status=received)

    Safety:
      - no-op unless INVOICE_MODE=prod (raises otherwise)
      - credentials are env-var based only
    """

    _assert_prod(invoice_mode)

    host = os.getenv("INVOICE_IMAP_HOST") or ""
    port = int(os.getenv("INVOICE_IMAP_PORT") or "993")
    username = os.getenv("INVOICE_IMAP_USERNAME") or ""
    password = os.getenv("INVOICE_IMAP_PASSWORD") or ""
    mailbox = os.getenv("INVOICE_IMAP_MAILBOX") or "INBOX"

    if not host or not username or not password:
        raise RuntimeError("Missing IMAP configuration env vars (INVOICE_IMAP_*)")

    store = IncomingInvoiceStore(db)
    now = datetime.utcnow().replace(microsecond=0).isoformat()

    stats: dict[str, object] = {
        "messages": 0,
        "pdf_saved": 0,
        "non_pdf_skipped": 0,
        "scan_blocked": 0,
        "scan_failed": 0,
        "incoming_ids": [],
    }

    with imaplib.IMAP4_SSL(host, port) as M:
        M.login(username, password)
        M.select(mailbox)
        typ, data = M.search(None, "UNSEEN")
        if typ != "OK":
            return stats

        uids = data[0].split()
        for uid in uids:
            stats["messages"] += 1
            typ, msg_data = M.fetch(uid, "(RFC822)")
            if typ != "OK" or not msg_data or not msg_data[0]:
                continue
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw, policy=default)

            from_name, from_email = parseaddr(str(msg.get("From") or ""))
            supplier_name = (from_name or "").strip() or None
            supplier_email = (from_email or "").strip() or None
            subject = str(msg.get("Subject") or "")

            attachments = list(_iter_attachments(msg))
            for filename, payload, content_type in attachments:
                name = (filename or "").lower()
                is_pdf = content_type == "application/pdf" or name.endswith(".pdf")
                if not is_pdf:
                    stats["non_pdf_skipped"] += 1
                    continue
                if not payload or not payload.startswith(b"%PDF"):
                    stats["non_pdf_skipped"] += 1
                    continue
                quarantine_path = None
                try:
                    quarantine_path = quarantine_and_scan_incoming_pdf(
                        payload,
                        source="imap",
                        original_filename=filename,
                        actor_user_id=created_by,
                        logger=scanner_logger,
                    )
                except UploadScanBlocked:
                    stats["scan_blocked"] = int(stats.get("scan_blocked") or 0) + 1
                    continue
                except UploadScanFailed:
                    stats["scan_failed"] = int(stats.get("scan_failed") or 0) + 1
                    continue

                if quarantine_path is not None:
                    try:
                        payload = quarantine_path.read_bytes()
                    except Exception:
                        stats["scan_failed"] = int(stats.get("scan_failed") or 0) + 1
                        discard_quarantine_file(quarantine_path)
                        continue

                incoming_id = store.create(
                    status="received",
                    supplier_name=supplier_name,
                    supplier_email=supplier_email,
                    amount=None,
                    currency="SEK",
                    due_date=None,
                    received_at=now,
                    pdf_relpath="",
                    created_by=created_by,
                )

                v = 1
                pdf_v_path = incoming_version_pdf(incoming_id, v)
                pdf_c_path = incoming_current_pdf(incoming_id)
                pdf_v_path.parent.mkdir(parents=True, exist_ok=True)
                pdf_c_path.parent.mkdir(parents=True, exist_ok=True)
                pdf_v_path.write_bytes(payload)
                pdf_c_path.write_bytes(payload)
                discard_quarantine_file(quarantine_path)

                sha256 = hashlib.sha256(payload).hexdigest()
                pdf_meta = extract_pdf_metadata(payload)
                store.update(
                    incoming_id,
                    supplier_name=supplier_name,
                    supplier_email=supplier_email,
                    amount=None,
                    currency="SEK",
                    due_date=None,
                    current_version=v,
                    status="received",
                    pdf_relpath=relpath_for(pdf_c_path),
                )
                store.add_version(
                    incoming_id,
                    version=v,
                    snapshot={
                        "supplier_name": supplier_name,
                        "supplier_email": supplier_email,
                        "received_at": now,
                        "email_subject": subject,
                        "attachment_filename": filename,
                        "sha256": sha256,
                        "pdf_meta": pdf_meta,
                    },
                    pdf_relpath=relpath_for(pdf_v_path),
                    pdf_sha256=sha256,
                    created_by=created_by,
                )

                try:
                    IncomingWorkflowStore(db).ensure_workflow_for_incoming(
                        incoming_id,
                        source_texts=[str((pdf_meta or {}).get("text_preview") or "")],
                        source_email_subject=subject,
                        source_filename=filename,
                        actor_user_id=created_by,
                    )
                except Exception:
                    pass

                stats["pdf_saved"] = int(stats.get("pdf_saved") or 0) + 1
                try:
                    ids = stats.get("incoming_ids")
                    if isinstance(ids, list):
                        ids.append(int(incoming_id))
                except Exception:
                    pass

            M.store(uid, "+FLAGS", "\\Seen")

        M.close()
        M.logout()

    return stats
