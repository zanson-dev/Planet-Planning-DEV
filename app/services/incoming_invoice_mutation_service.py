from __future__ import annotations

import hashlib
import re
from datetime import UTC, datetime
from typing import Any

from flask import abort
from werkzeug.utils import secure_filename

from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore, IncomingAllocationStore
from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.dummy_inbox import generate_dummy_incoming_pdf
from invoices.services.inbox_receiver import receive_incoming_invoices
from invoices.services.pdf_parser import extract_pdf_metadata
from invoices.services.storage import incoming_current_pdf, incoming_version_pdf, relpath_for
<<<<<<< Updated upstream
from invoices.services.upload_scan import (
    UploadScanBlocked,
    UploadScanFailed,
    discard_quarantine_file,
    quarantine_and_scan_incoming_pdf,
)
=======
>>>>>>> Stashed changes
from services.incoming_invoice_query_service import IncomingInvoiceQueryService

try:
    from logging_system.services.audit_service import safe_log_invoice_event
except Exception:  # pragma: no cover
    safe_log_invoice_event = None  # type: ignore[assignment]


class IncomingInvoiceMutationService:
    def __init__(self, db: Any, *, actor_user_id: int | None, logger: Any = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id
        self.logger = logger

    def poll_inbox(self, *, invoice_mode: str) -> dict[str, Any]:
<<<<<<< Updated upstream
        stats = receive_incoming_invoices(
            self.db,
            invoice_mode=invoice_mode,
            created_by=self.actor_user_id,
            scanner_logger=self.logger,
        )
=======
        stats = receive_incoming_invoices(self.db, invoice_mode=invoice_mode, created_by=self.actor_user_id)
>>>>>>> Stashed changes
        if self.logger:
            self.logger.log_event(
                event_type="incoming.poll",
                level="info",
                actor_user_id=self.actor_user_id,
                request_id=None,
                route=None,
                method=None,
                status_code=200,
                duration_ms=None,
                ip=None,
                user_agent=None,
                message=None,
                payload={"stats": stats},
            )
            if safe_log_invoice_event:
                incoming_ids = stats.get("incoming_ids") if isinstance(stats, dict) else []
                if isinstance(incoming_ids, list):
                    for incoming_id in incoming_ids[:100]:
                        try:
                            invoice_id = int(incoming_id)
                        except Exception:
                            continue
                        safe_log_invoice_event(
                            logger=self.logger,
                            invoice_kind="incoming",
                            invoice_id=invoice_id,
                            action="incoming.received",
                            actor_user_id=self.actor_user_id,
                            before=None,
                            after={"status": "received"},
                            meta={"source": "imap"},
                        )
        return stats

    def create_uploaded_invoice(self, file_storage: Any, form: Any, *, max_upload_bytes: int) -> int:
        pdf_bytes, original_filename = self._validate_pdf_upload(file_storage, max_upload_bytes=max_upload_bytes)
<<<<<<< Updated upstream
        quarantine_path = None
        try:
            quarantine_path = quarantine_and_scan_incoming_pdf(
                pdf_bytes,
                source="upload",
                original_filename=original_filename,
                actor_user_id=self.actor_user_id,
                logger=self.logger,
            )
        except UploadScanBlocked as exc:
            abort(400, str(exc))
        except UploadScanFailed as exc:
            abort(503, str(exc))

        if quarantine_path is not None:
            try:
                pdf_bytes = quarantine_path.read_bytes()
            except Exception:
                abort(503, "Upload scan failed")

        sha256 = hashlib.sha256(pdf_bytes).hexdigest()
        pdf_meta = extract_pdf_metadata(pdf_bytes)

        try:
            store = IncomingInvoiceStore(self.db)
            now = datetime.now(UTC).replace(microsecond=0).isoformat()

            validated = self._validate_upload_form(form)
            supplier_name = validated["supplier_name"]
            supplier_email = validated["supplier_email"]
            amount_val = validated["amount"]
            currency = validated["currency"]
            due_date = validated["due_date"]

            incoming_id = store.create(
                status="received",
                supplier_name=supplier_name,
                supplier_email=supplier_email,
                amount=amount_val,
                currency=currency,
                due_date=due_date,
                received_at=now,
                pdf_relpath="",
                created_by=self.actor_user_id,
            )

            version = 1
            pdf_version_path = incoming_version_pdf(incoming_id, version)
            pdf_current_path = incoming_current_pdf(incoming_id)
            pdf_version_path.parent.mkdir(parents=True, exist_ok=True)
            pdf_current_path.parent.mkdir(parents=True, exist_ok=True)
            pdf_version_path.write_bytes(pdf_bytes)
            pdf_current_path.write_bytes(pdf_bytes)

            store.update(
                incoming_id,
                supplier_name=supplier_name,
                supplier_email=supplier_email,
                amount=amount_val,
                currency=currency,
                due_date=due_date,
                current_version=version,
                status="received",
                pdf_relpath=relpath_for(pdf_current_path),
            )
            store.add_version(
                incoming_id,
                version=version,
                snapshot={
                    "supplier_name": supplier_name,
                    "supplier_email": supplier_email,
                    "amount": amount_val,
                    "currency": currency,
                    "due_date": due_date,
                    "received_at": now,
                    "sha256": sha256,
                    "original_filename": original_filename,
                    "pdf_meta": pdf_meta,
                },
                pdf_relpath=relpath_for(pdf_version_path),
                pdf_sha256=sha256,
                created_by=self.actor_user_id,
            )

            IncomingWorkflowStore(self.db).ensure_workflow_for_incoming(
                incoming_id,
                source_texts=[str((pdf_meta or {}).get("text_preview") or "")],
                source_filename=original_filename,
                actor_user_id=self.actor_user_id,
            )

            self._log_invoice_event(
                incoming_id,
                action="incoming.received",
                before=None,
                after={"status": "received", "current_version": version, "amount": amount_val, "currency": currency},
                meta={
                    "source": "upload",
                    "pdf_sha256": sha256,
                    "attachment_ext": original_filename.rsplit(".", 1)[-1].lower() if "." in (original_filename or "") else None,
                },
            )
            return incoming_id
        finally:
            discard_quarantine_file(quarantine_path)
=======
        sha256 = hashlib.sha256(pdf_bytes).hexdigest()
        pdf_meta = extract_pdf_metadata(pdf_bytes)

        store = IncomingInvoiceStore(self.db)
        now = datetime.now(UTC).replace(microsecond=0).isoformat()

        validated = self._validate_upload_form(form)
        supplier_name = validated["supplier_name"]
        supplier_email = validated["supplier_email"]
        amount_val = validated["amount"]
        currency = validated["currency"]
        due_date = validated["due_date"]

        incoming_id = store.create(
            status="received",
            supplier_name=supplier_name,
            supplier_email=supplier_email,
            amount=amount_val,
            currency=currency,
            due_date=due_date,
            received_at=now,
            pdf_relpath="",
            created_by=self.actor_user_id,
        )

        version = 1
        pdf_version_path = incoming_version_pdf(incoming_id, version)
        pdf_current_path = incoming_current_pdf(incoming_id)
        pdf_version_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_current_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_version_path.write_bytes(pdf_bytes)
        pdf_current_path.write_bytes(pdf_bytes)

        store.update(
            incoming_id,
            supplier_name=supplier_name,
            supplier_email=supplier_email,
            amount=amount_val,
            currency=currency,
            due_date=due_date,
            current_version=version,
            status="received",
            pdf_relpath=relpath_for(pdf_current_path),
        )
        store.add_version(
            incoming_id,
            version=version,
            snapshot={
                "supplier_name": supplier_name,
                "supplier_email": supplier_email,
                "amount": amount_val,
                "currency": currency,
                "due_date": due_date,
                "received_at": now,
                "sha256": sha256,
                "original_filename": original_filename,
                "pdf_meta": pdf_meta,
            },
            pdf_relpath=relpath_for(pdf_version_path),
            pdf_sha256=sha256,
            created_by=self.actor_user_id,
        )

        IncomingWorkflowStore(self.db).ensure_workflow_for_incoming(
            incoming_id,
            source_texts=[str((pdf_meta or {}).get("text_preview") or "")],
            source_filename=original_filename,
            actor_user_id=self.actor_user_id,
        )

        self._log_invoice_event(
            incoming_id,
            action="incoming.received",
            before=None,
            after={"status": "received", "current_version": version, "amount": amount_val, "currency": currency},
            meta={
                "source": "upload",
                "pdf_sha256": sha256,
                "attachment_ext": original_filename.rsplit(".", 1)[-1].lower() if "." in (original_filename or "") else None,
            },
        )
        return incoming_id
>>>>>>> Stashed changes

    def simulate_incoming(self) -> int:
        try:
            meta, pdf_bytes, sha256 = generate_dummy_incoming_pdf()
        except RuntimeError as exc:
            abort(503, str(exc))

        pdf_meta = extract_pdf_metadata(pdf_bytes)
        store = IncomingInvoiceStore(self.db)
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        incoming_id = store.create(
            status="received",
            supplier_name=meta.get("supplier_name"),
            supplier_email=meta.get("supplier_email"),
            amount=float(meta.get("amount") or 0),
            currency=meta.get("currency") or "SEK",
            due_date=meta.get("due_date"),
            received_at=now,
            pdf_relpath="",
            created_by=self.actor_user_id,
        )

        version = 1
        pdf_version_path = incoming_version_pdf(incoming_id, version)
        pdf_current_path = incoming_current_pdf(incoming_id)
        pdf_version_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_current_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_version_path.write_bytes(pdf_bytes)
        pdf_current_path.write_bytes(pdf_bytes)

        store.update(
            incoming_id,
            supplier_name=meta.get("supplier_name"),
            supplier_email=meta.get("supplier_email"),
            amount=float(meta.get("amount") or 0),
            currency=meta.get("currency") or "SEK",
            due_date=meta.get("due_date"),
            current_version=version,
            status="received",
            pdf_relpath=relpath_for(pdf_current_path),
        )
        store.add_version(
            incoming_id,
            version=version,
            snapshot={**meta, "received_at": now, "sha256": sha256, "pdf_meta": pdf_meta},
            pdf_relpath=relpath_for(pdf_version_path),
            pdf_sha256=sha256,
            created_by=self.actor_user_id,
        )

        IncomingWorkflowStore(self.db).ensure_workflow_for_incoming(
            incoming_id,
            source_texts=[str((pdf_meta or {}).get("text_preview") or ""), str(meta.get("reference") or "")],
            source_filename="dummy-incoming.pdf",
            actor_user_id=self.actor_user_id,
        )

        self._log_invoice_event(
            incoming_id,
            action="incoming.received",
            before=None,
            after={"status": "received", "current_version": version, "amount": float(meta.get("amount") or 0)},
            meta={"source": "simulated", "pdf_sha256": sha256},
        )
        return incoming_id

    def update_incoming(self, incoming_id: int, form: Any) -> None:
        store = IncomingInvoiceStore(self.db)
        current = store.get(incoming_id)
        if not current:
            abort(404)

        supplier_name = (form.get("supplier_name") or "").strip() or None
        supplier_email = (form.get("supplier_email") or "").strip() or None
        amount = form.get("amount")
        try:
            amount_val = float(amount) if amount not in ("", None) else None
        except Exception:
            amount_val = None
        currency = (form.get("currency") or (current.get("currency") or "SEK")).strip().upper()
        due_date = (form.get("due_date") or "").strip() or None

        status = current.get("status") or "received"
        version = int(current.get("current_version") or 0) + 1
        pdf_relpath = current.get("pdf_relpath") or ""

        store.update(
            incoming_id,
            supplier_name=supplier_name,
            supplier_email=supplier_email,
            amount=amount_val,
            currency=currency,
            due_date=due_date,
            current_version=version,
            status=status,
            pdf_relpath=pdf_relpath,
        )

        pdf_sha = ""
        if current.get("versions"):
            try:
                pdf_sha = (current["versions"][0] or {}).get("pdf_sha256") or ""
            except Exception:
                pdf_sha = ""

        store.add_version(
            incoming_id,
            version=version,
            snapshot={
                "supplier_name": supplier_name,
                "supplier_email": supplier_email,
                "amount": amount_val,
                "currency": currency,
                "due_date": due_date,
                "status": status,
            },
            pdf_relpath=pdf_relpath,
            pdf_sha256=pdf_sha,
            created_by=self.actor_user_id,
        )
        self._log_invoice_event(
            incoming_id,
            action="incoming.updated",
            before={
                "amount": current.get("amount"),
                "currency": current.get("currency"),
                "due_date": current.get("due_date"),
                "status": current.get("status"),
            },
            after={
                "amount": amount_val,
                "currency": currency,
                "due_date": due_date,
                "status": status,
                "current_version": version,
            },
        )

    def approve_incoming(self, incoming_id: int, form: Any) -> dict[str, Any]:
        store = IncomingInvoiceStore(self.db)
        invoice = store.get(incoming_id)
        if not invoice:
            abort(404)
        if (invoice.get("status") or "").lower() in {"approved", "rejected", "archived"}:
            abort(400, "Invoice is not actionable")

        note = (form.get("approved_note") or "").strip() or None
        self._save_accounting_selection(incoming_id, form=form)
        workflow = IncomingWorkflowStore(self.db).advance_step(incoming_id, actor_user_id=self.actor_user_id, note=note)
        self._log_invoice_event(
            incoming_id,
            action="incoming.reviewed",
            before={"status": invoice.get("status")},
            after={"status": invoice.get("status")},
            meta={"current_step": workflow.get("current_step"), "state": workflow.get("state")},
        )

        if (workflow.get("state") or "").lower() == "approved":
            now = datetime.now(UTC).replace(microsecond=0).isoformat()
            self.db.execute(
                "UPDATE incoming_invoice SET approved_at=?, approved_by=?, updated_at=? WHERE incoming_id=?",
                (now, self.actor_user_id, now, incoming_id),
            )
            self.db.commit()
            self._set_status_with_version(store, incoming_id, status="approved")
            self._log_invoice_event(
                incoming_id,
                action="incoming.approved",
                before={"status": invoice.get("status")},
                after={"status": "approved", "approved_at": now},
            )

        return workflow

    def reject_incoming(self, incoming_id: int) -> None:
        store = IncomingInvoiceStore(self.db)
        current = store.get(incoming_id) or {}
        IncomingWorkflowStore(self.db).reject(incoming_id, actor_user_id=self.actor_user_id, note=None)
        self._set_status_with_version(store, incoming_id, status="rejected")
        self._log_invoice_event(
            incoming_id,
            action="incoming.rejected",
            before={"status": current.get("status")},
            after={"status": "rejected"},
        )

    def archive_incoming(self, incoming_id: int) -> None:
        store = IncomingInvoiceStore(self.db)
        current = store.get(incoming_id) or {}
        IncomingWorkflowStore(self.db).archive(incoming_id, actor_user_id=self.actor_user_id, note=None)
        self._set_status_with_version(store, incoming_id, status="archived")
        self._log_invoice_event(
            incoming_id,
            action="incoming.archived",
            before={"status": current.get("status")},
            after={"status": "archived"},
        )

    def refresh_workflow(self, incoming_id: int) -> None:
        store = IncomingInvoiceStore(self.db)
        invoice = store.get(incoming_id)
        if not invoice:
            abort(404)

        source_texts, source_subject, source_filename = IncomingInvoiceQueryService(self.db).get_workflow_sources(incoming_id)
        IncomingWorkflowStore(self.db).refresh_workflow_from_sources(
            incoming_id,
            source_texts=source_texts,
            source_email_subject=source_subject,
            source_filename=source_filename,
            actor_user_id=self.actor_user_id,
            note="admin_refresh",
        )

    def override_workflow(self, incoming_id: int, form: Any) -> None:
        def int_or_none(key: str) -> int | None:
            raw = (form.get(key) or "").strip()
            if not raw:
                return None
            try:
                return int(raw)
            except Exception:
                abort(400, f"Invalid {key}")

        step_raw = (form.get("wf_current_step") or "").strip()
        try:
            current_step = int(step_raw or "1")
        except Exception:
            abort(400, "Invalid wf_current_step")

        IncomingWorkflowStore(self.db).override_workflow(
            incoming_id,
            project_id=int_or_none("wf_project_id"),
            team_leader_user_id=int_or_none("wf_team_leader_user_id"),
            project_manager_user_id=int_or_none("wf_project_manager_user_id"),
            ceo_user_id=int_or_none("wf_ceo_user_id"),
            current_step=current_step,
            assigned_to_user_id=int_or_none("wf_assigned_to_user_id"),
            actor_user_id=self.actor_user_id,
            note="admin_override",
        )

    @staticmethod
    def _validate_pdf_upload(file_storage: Any, *, max_upload_bytes: int) -> tuple[bytes, str]:
        if not file_storage:
            abort(400, "No file uploaded")
        filename = secure_filename(file_storage.filename or "")
        if not filename:
            abort(400, "Missing filename")
        if len(filename) > 180:
            abort(400, "Filename too long")
        if not filename.lower().endswith(".pdf"):
            abort(400, "Only .pdf files are allowed")
        mimetype = str(getattr(file_storage, "mimetype", "") or "").lower()
        if mimetype and mimetype not in {"application/pdf", "application/x-pdf"}:
            abort(400, "Invalid PDF content type")
        data = file_storage.read() or b""
        if len(data) < 5 or not data.startswith(b"%PDF"):
            abort(400, "Invalid PDF")
        if len(data) > max_upload_bytes:
            abort(413, "PDF too large")
        return data, filename

    @staticmethod
    def _validate_upload_form(form: Any) -> dict[str, object | None]:
        supplier_name = (form.get("supplier_name") or "").strip() or None
        if supplier_name and len(supplier_name) > 160:
            abort(400, "Supplier name too long")

        supplier_email = (form.get("supplier_email") or "").strip().lower() or None
        if supplier_email:
            if len(supplier_email) > 254:
                abort(400, "Supplier email too long")
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", supplier_email):
                abort(400, "Invalid supplier email")

        amount_raw = (form.get("amount") or "").strip()
        amount_val: float | None = None
        if amount_raw:
            try:
                amount_val = float(amount_raw.replace(",", "."))
            except Exception:
                abort(400, "Invalid amount")
            if amount_val < 0:
                abort(400, "Amount must be >= 0")
            if amount_val > 1_000_000_000:
                abort(400, "Amount too large")

        currency = (form.get("currency") or "SEK").strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", currency):
            abort(400, "Invalid currency")

        due_date = (form.get("due_date") or "").strip() or None
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                abort(400, "Invalid due date")

        return {
            "supplier_name": supplier_name,
            "supplier_email": supplier_email,
            "amount": amount_val,
            "currency": currency,
            "due_date": due_date,
        }

    def _set_status_with_version(self, store: IncomingInvoiceStore, incoming_id: int, *, status: str) -> None:
        current = store.get(incoming_id)
        if not current:
            abort(404)
        new_version = int(current.get("current_version") or 0) + 1
        pdf_relpath = current.get("pdf_relpath") or ""

        pdf_sha = ""
        if current.get("versions"):
            try:
                pdf_sha = (current["versions"][0] or {}).get("pdf_sha256") or ""
            except Exception:
                pdf_sha = ""

        store.update(
            incoming_id,
            supplier_name=current.get("supplier_name"),
            supplier_email=current.get("supplier_email"),
            amount=current.get("amount"),
            currency=current.get("currency") or "SEK",
            due_date=current.get("due_date"),
            current_version=new_version,
            status=status,
            pdf_relpath=pdf_relpath,
        )
        store.add_version(
            incoming_id,
            version=new_version,
            snapshot={
                "supplier_name": current.get("supplier_name"),
                "supplier_email": current.get("supplier_email"),
                "amount": current.get("amount"),
                "currency": current.get("currency") or "SEK",
                "due_date": current.get("due_date"),
                "status": status,
                "approved_account_number": current.get("approved_account_number"),
                "approved_project_id": current.get("approved_project_id"),
                "approved_at": current.get("approved_at"),
                "approved_by": current.get("approved_by"),
                "approved_note": current.get("approved_note"),
            },
            pdf_relpath=pdf_relpath,
            pdf_sha256=pdf_sha or "unknown",
            created_by=self.actor_user_id,
        )

    def _save_accounting_selection(self, incoming_id: int, *, form: Any) -> None:
        store = IncomingInvoiceStore(self.db)
        current = store.get(incoming_id)
        if not current:
            abort(404)

        project_id_raw = (form.get("project_id") or "").strip()
        note = (form.get("approved_note") or "").strip() or None

        project_id = None
        if project_id_raw:
            try:
                project_id = int(project_id_raw)
            except Exception:
                abort(400, "Invalid project_id")

        accounts_store = AccountsStore(self.db)
        cat_map_store = CostCategoryAccountMapStore(self.db)
        settings = accounts_store.get_settings()
        currency = current.get("currency") or "SEK"

        cost_category_ids = form.getlist("alloc_cost_category_id")
        account_numbers = form.getlist("alloc_account_number")
        amounts = form.getlist("alloc_amount")
        notes = form.getlist("alloc_note")

        allocations: list[dict[str, object]] = []
        for idx in range(max(len(cost_category_ids), len(account_numbers), len(amounts), len(notes))):
            cost_category_id_raw = (cost_category_ids[idx] if idx < len(cost_category_ids) else "") or ""
            account_number_raw = (account_numbers[idx] if idx < len(account_numbers) else "") or ""
            amount_raw = (amounts[idx] if idx < len(amounts) else "") or ""
            row_note = (notes[idx] if idx < len(notes) else "") or ""

            cost_category_id = None
            if str(cost_category_id_raw).strip():
                try:
                    cost_category_id = int(str(cost_category_id_raw).strip())
                except Exception:
                    abort(400, "Invalid cost category")

            amount_val = None
            if str(amount_raw).strip():
                try:
                    amount_val = float(str(amount_raw).replace(",", ".").strip())
                except Exception:
                    abort(400, "Invalid allocation amount")

            account_number = str(account_number_raw).strip() or None
            if not account_number and cost_category_id is not None:
                account_number = cat_map_store.get_account_for_cost_category(cost_category_id)
            if not account_number and project_id is not None:
                account_number = accounts_store.get_project_account(project_id)
            if not account_number:
                account_number = settings.get("default_misc_account") or settings.get("default_main_account")

            if cost_category_id is None and amount_val is None and not row_note and not account_number_raw:
                continue

            if amount_val is None:
                abort(400, "Each allocation row must have an amount")
            if amount_val < 0:
                abort(400, "Allocation amount must be >= 0")
            if not account_number:
                abort(400, "No account selected and no defaults configured")

            row = self.db.execute(
                "SELECT account_number FROM account WHERE account_number=? AND is_active=1",
                (account_number,),
            ).fetchone()
            if not row:
                abort(400, "Selected account is not configured or inactive")

            allocations.append(
                {
                    "project_id": project_id,
                    "cost_category_id": cost_category_id,
                    "account_number": account_number,
                    "amount": float(amount_val),
                    "currency": currency,
                    "note": (row_note.strip() or None),
                }
            )

        if not allocations:
            abort(400, "Add at least one allocation row")

        invoice_amount = current.get("amount")
        if invoice_amount is None:
            abort(400, "Set invoice amount before approving splits")
        try:
            expected = float(invoice_amount)
        except Exception:
            expected = None
        if expected is not None:
            total = sum(float(a.get("amount") or 0) for a in allocations)
            if abs(total - expected) > 0.01:
                abort(400, f"Split total ({total:.2f}) must equal invoice amount ({expected:.2f})")

        IncomingAllocationStore(self.db).replace_many(incoming_id, allocations=allocations, created_by=self.actor_user_id)

        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        approved_account_number = allocations[0]["account_number"] if len(allocations) == 1 else None
        self.db.execute(
            """
            UPDATE incoming_invoice
               SET approved_account_number=?,
                   approved_project_id=?,
                   approved_note=?,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (approved_account_number, project_id, note, now, incoming_id),
        )
        self.db.commit()
        try:
            total = sum(float(a.get("amount") or 0) for a in allocations)
        except Exception:
            total = None
        self._log_invoice_event(
            incoming_id,
            action="incoming.accounting_selected",
            before={"status": current.get("status")},
            after={"approved_project_id": project_id, "approved_account_number": approved_account_number},
            meta={"allocations": len(allocations), "total": total},
        )

    def _log_invoice_event(
        self,
        incoming_id: int,
        *,
        action: str,
        before: dict[str, Any] | None,
        after: dict[str, Any] | None,
        meta: dict[str, Any] | None = None,
    ) -> None:
        if not (safe_log_invoice_event and self.logger):
            return
        safe_log_invoice_event(
            logger=self.logger,
            invoice_kind="incoming",
            invoice_id=incoming_id,
            action=action,
            actor_user_id=self.actor_user_id,
            before=before,
            after=after,
            meta=meta,
        )
