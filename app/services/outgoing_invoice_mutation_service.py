from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from flask import abort

from invoices.models.outgoing_invoice import OutgoingInvoiceStore
from invoices.services.email_sender import EmailSender
from invoices.services.invoice_generator import compute_totals
from invoices.services.pdf_service import render_outgoing_invoice_pdf, write_pdf
from invoices.services.storage import outgoing_current_pdf, outgoing_version_pdf, relpath_for
from services.outgoing_invoice_query_service import OutgoingInvoiceQueryService
from services.project_service import ProjectService

try:
    from logging_system.services.audit_service import safe_log_invoice_event
except Exception:  # pragma: no cover
    safe_log_invoice_event = None  # type: ignore[assignment]


class OutgoingInvoiceMutationService:
    def __init__(self, db: Any, *, actor_user_id: int | None, logger: Any = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id
        self.logger = logger
        self.projects = ProjectService(db)
        self.queries = OutgoingInvoiceQueryService(db)

    def create_from_project(self, form: Any) -> int:
        project_id = form.get("project_id", type=int)
        if not project_id:
            abort(400, "project_id is required")

        project = self.projects.get_project(project_id)
        if not project:
            abort(404, "Project not found")

        customer_defaults = self.queries._project_customer_defaults(project)
        customer_name = (
            form.get("customer_name") or customer_defaults.get("customer_name") or project.get("name") or "Customer"
        ).strip()
        customer_email = ((form.get("customer_email") or customer_defaults.get("customer_email") or "").strip() or None)
        customer_address = ((form.get("customer_address") or customer_defaults.get("customer_address") or "").strip() or None)
        currency = (form.get("currency") or "SEK").strip().upper()
        vat_rate = float(form.get("vat_rate") or 25)
        discount_rate = float(form.get("discount_rate") or 0)
        notes = (form.get("notes") or "").strip() or None
        issue_date = (form.get("issue_date") or datetime.now(UTC).date().isoformat()).strip()
        due_date = (form.get("due_date") or "").strip() or None

        selected_time_ids = set((form.getlist("time_entry_id") or []))
        time_entries = self.projects.get_time_entries(project_id) or []
        user_ids = sorted({int(te.get("user_id")) for te in time_entries if te.get("user_id") is not None})
        user_rate_map = self.queries._role_rate_by_user(user_ids) if user_ids else {}

        lines = []
        for time_entry in time_entries:
            entry_id = str(time_entry.get("id"))
            if entry_id not in selected_time_ids:
                continue
            description = (time_entry.get("task_name") or "Time entry").strip()
            if time_entry.get("notes"):
                description = f"{description} - {time_entry.get('notes')}"
            uid = time_entry.get("user_id")
            try:
                uid = int(uid) if uid is not None else None
            except Exception:
                uid = None
            user_rate = float((user_rate_map.get(uid or -1, {}) or {}).get("hourly_rate") or 0)
            lines.append(
                {
                    "line_type": "time",
                    "source_id": int(time_entry.get("id")),
                    "description": description,
                    "quantity": float(time_entry.get("hours") or 0),
                    "unit": "h",
                    "unit_price": user_rate,
                    "vat_rate": vat_rate,
                }
            )

        store = OutgoingInvoiceStore(self.db)
        invoice_id = store.create(
            project_id=project_id,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_address=customer_address,
            currency=currency,
            vat_rate=vat_rate,
            discount_rate=discount_rate,
            notes=notes,
            issue_date=issue_date,
            due_date=due_date,
            created_by=self.actor_user_id,
        )
        store.replace_lines(invoice_id, lines)

        invoice = store.get(invoice_id) or {}
        totals = compute_totals(lines, vat_rate=vat_rate, discount_rate=discount_rate)
        invoice["total_net"] = float(totals.net)
        invoice["total_vat"] = float(totals.vat)
        invoice["total_gross"] = float(totals.gross)

        version = 1
        pdf_version_path = outgoing_version_pdf(invoice_id, version)
        pdf_current_path = outgoing_current_pdf(invoice_id)
        try:
            pdf = render_outgoing_invoice_pdf({**invoice, "status": "draft"}, lines)
        except RuntimeError as exc:
            abort(503, str(exc))
        write_pdf(pdf_version_path, pdf)
        write_pdf(pdf_current_path, pdf)

        store.update_header(
            invoice_id,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_address=customer_address,
            currency=currency,
            vat_rate=vat_rate,
            discount_rate=discount_rate,
            notes=notes,
            issue_date=issue_date,
            due_date=due_date,
            total_net=float(totals.net),
            total_vat=float(totals.vat),
            total_gross=float(totals.gross),
            pdf_relpath=relpath_for(pdf_current_path),
            current_version=version,
        )
        store.add_version(
            invoice_id,
            version=version,
            snapshot={"invoice": store.get(invoice_id), "lines": lines},
            pdf_relpath=relpath_for(pdf_version_path),
            pdf_sha256=pdf.sha256,
            created_by=self.actor_user_id,
        )

        self._log_invoice_event(
            invoice_id,
            action="outgoing.created",
            before=None,
            after={"status": "draft", "current_version": version, "total_gross": float(totals.gross)},
            meta={"project_id": int(project_id), "pdf_sha256": pdf.sha256},
        )
        return invoice_id

    def update_outgoing(self, invoice_id: int, form: Any) -> dict[str, Any]:
        store = OutgoingInvoiceStore(self.db)
        current = store.get(invoice_id)
        if not current:
            abort(404)
        if current.get("locked_at"):
            abort(409, "Invoice is locked")

        customer_name = (form.get("customer_name") or "").strip() or "Customer"
        customer_email = (form.get("customer_email") or "").strip() or None
        customer_address = (form.get("customer_address") or "").strip() or None
        currency = (form.get("currency") or (current.get("currency") or "SEK")).strip().upper()
        vat_rate = float(form.get("vat_rate") or (current.get("vat_rate") or 25))
        discount_rate = float(form.get("discount_rate") or (current.get("discount_rate") or 0))
        notes = (form.get("notes") or "").strip() or None
        issue_date = (form.get("issue_date") or "").strip() or None
        due_date = (form.get("due_date") or "").strip() or None

        descriptions = form.getlist("line_description")
        quantities = form.getlist("line_quantity")
        units = form.getlist("line_unit")
        prices = form.getlist("line_unit_price")
        types = form.getlist("line_type")
        source_ids = form.getlist("line_source_id")

        lines = []
        for idx in range(max(len(descriptions), len(quantities), len(prices))):
            description = (descriptions[idx] if idx < len(descriptions) else "").strip()
            if not description:
                continue
            try:
                quantity = float(quantities[idx]) if idx < len(quantities) and quantities[idx] not in ("", None) else 0.0
            except Exception:
                quantity = 0.0
            try:
                price = float(prices[idx]) if idx < len(prices) and prices[idx] not in ("", None) else 0.0
            except Exception:
                price = 0.0
            unit = (units[idx] if idx < len(units) else "").strip()
            line_type = (types[idx] if idx < len(types) else "manual").strip() or "manual"
            raw_source_id = source_ids[idx] if idx < len(source_ids) else ""
            try:
                source_id = int(raw_source_id) if raw_source_id not in ("", None) else None
            except Exception:
                source_id = None
            lines.append(
                {
                    "line_type": line_type,
                    "source_id": source_id,
                    "description": description,
                    "quantity": quantity,
                    "unit": unit,
                    "unit_price": price,
                    "vat_rate": vat_rate,
                }
            )

        totals = compute_totals(lines, vat_rate=vat_rate, discount_rate=discount_rate)
        version = int(current.get("current_version") or 0) + 1
        invoice_snapshot = {
            **{k: v for k, v in current.items() if k not in {"lines", "versions"}},
            "customer_name": customer_name,
            "customer_email": customer_email,
            "customer_address": customer_address,
            "currency": currency,
            "vat_rate": vat_rate,
            "discount_rate": discount_rate,
            "notes": notes,
            "issue_date": issue_date,
            "due_date": due_date,
            "total_net": float(totals.net),
            "total_vat": float(totals.vat),
            "total_gross": float(totals.gross),
            "status": current.get("status"),
        }

        pdf_version_path = outgoing_version_pdf(invoice_id, version)
        pdf_current_path = outgoing_current_pdf(invoice_id)
        try:
            pdf = render_outgoing_invoice_pdf(invoice_snapshot, lines)
        except RuntimeError as exc:
            abort(503, str(exc))
        write_pdf(pdf_version_path, pdf)
        write_pdf(pdf_current_path, pdf)

        store.replace_lines(invoice_id, lines)
        store.update_header(
            invoice_id,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_address=customer_address,
            currency=currency,
            vat_rate=vat_rate,
            discount_rate=discount_rate,
            notes=notes,
            issue_date=issue_date,
            due_date=due_date,
            total_net=float(totals.net),
            total_vat=float(totals.vat),
            total_gross=float(totals.gross),
            pdf_relpath=relpath_for(pdf_current_path),
            current_version=version,
        )
        store.add_version(
            invoice_id,
            version=version,
            snapshot={"invoice": invoice_snapshot, "lines": lines},
            pdf_relpath=relpath_for(pdf_version_path),
            pdf_sha256=pdf.sha256,
            created_by=self.actor_user_id,
        )

        self._log_invoice_event(
            invoice_id,
            action="outgoing.updated",
            before={"status": current.get("status"), "current_version": int(current.get("current_version") or 0)},
            after={"status": current.get("status"), "current_version": version, "total_gross": float(totals.gross)},
            meta={"pdf_sha256": pdf.sha256},
        )
        return store.get(invoice_id) or {}

    def simulate_send(self, invoice_id: int) -> None:
        store = OutgoingInvoiceStore(self.db)
        current = store.get(invoice_id)
        if not current:
            abort(404)
        if current.get("locked_at"):
            return
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        store.set_status(invoice_id, status="sent", locked_at=now, sent_at=now)
        self._persist_pdf_version(store, invoice_id)
        self._log_invoice_event(
            invoice_id,
            action="outgoing.sent",
            before={"status": current.get("status")},
            after={"status": "sent", "sent_at": now},
            meta={"mode": "dev", "simulated": True},
        )

    def send_outgoing(self, invoice_id: int, *, invoice_mode: str) -> None:
        store = OutgoingInvoiceStore(self.db)
        current = store.get(invoice_id)
        if not current:
            abort(404)
        if current.get("locked_at"):
            abort(409, "Invoice is locked")

        to_email = (current.get("customer_email") or "").strip()
        if not to_email:
            abort(400, "Customer email is required to send")

        pdf_current_path = outgoing_current_pdf(invoice_id)
        if not pdf_current_path.exists():
            abort(409, "PDF missing; save invoice first")

        EmailSender(invoice_mode=invoice_mode).send_pdf(
            to_email=to_email,
            subject=f"Invoice {current.get('invoice_number') or invoice_id}",
            body="Please find your invoice attached.",
            pdf_path=pdf_current_path,
            filename=f"invoice-{current.get('invoice_number') or invoice_id}.pdf",
        )

        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        store.set_status(invoice_id, status="sent", locked_at=now, sent_at=now)
        self._persist_pdf_version(store, invoice_id)
        self._log_invoice_event(
            invoice_id,
            action="outgoing.sent",
            before={"status": current.get("status")},
            after={"status": "sent", "sent_at": now},
            meta={"mode": "prod", "simulated": False},
        )

    def mark_paid(self, invoice_id: int) -> None:
        store = OutgoingInvoiceStore(self.db)
        current = store.get(invoice_id)
        if not current:
            abort(404)
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        store.set_status(
            invoice_id,
            status="paid",
            locked_at=current.get("locked_at") or now,
            sent_at=current.get("sent_at"),
            paid_at=now,
            cancelled_at=None,
        )
        self._persist_pdf_version(store, invoice_id)
        self._log_invoice_event(
            invoice_id,
            action="outgoing.paid",
            before={"status": current.get("status")},
            after={"status": "paid", "paid_at": now},
        )

    def cancel(self, invoice_id: int) -> None:
        store = OutgoingInvoiceStore(self.db)
        current = store.get(invoice_id)
        if not current:
            abort(404)
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        store.set_status(
            invoice_id,
            status="cancelled",
            locked_at=current.get("locked_at") or now,
            sent_at=current.get("sent_at"),
            paid_at=current.get("paid_at"),
            cancelled_at=now,
        )
        self._persist_pdf_version(store, invoice_id)
        self._log_invoice_event(
            invoice_id,
            action="outgoing.cancelled",
            before={"status": current.get("status")},
            after={"status": "cancelled", "cancelled_at": now},
        )

    def _persist_pdf_version(self, store: OutgoingInvoiceStore, invoice_id: int) -> None:
        current = store.get(invoice_id)
        if not current:
            abort(404)
        lines = current.get("lines") or []
        vat_rate = float(current.get("vat_rate") or 0)
        discount_rate = float(current.get("discount_rate") or 0)
        totals = compute_totals(lines, vat_rate=vat_rate, discount_rate=discount_rate)

        version = int(current.get("current_version") or 0) + 1
        invoice_snapshot = {
            **{k: v for k, v in current.items() if k not in {"lines", "versions"}},
            "total_net": float(totals.net),
            "total_vat": float(totals.vat),
            "total_gross": float(totals.gross),
        }

        pdf_version_path = outgoing_version_pdf(invoice_id, version)
        pdf_current_path = outgoing_current_pdf(invoice_id)
        try:
            pdf = render_outgoing_invoice_pdf(invoice_snapshot, lines)
        except RuntimeError as exc:
            abort(503, str(exc))
        write_pdf(pdf_version_path, pdf)
        write_pdf(pdf_current_path, pdf)

        store.update_header(
            invoice_id,
            customer_name=str(current.get("customer_name") or "Customer"),
            customer_email=current.get("customer_email"),
            customer_address=current.get("customer_address"),
            currency=str(current.get("currency") or "SEK"),
            vat_rate=vat_rate,
            discount_rate=discount_rate,
            notes=current.get("notes"),
            issue_date=current.get("issue_date"),
            due_date=current.get("due_date"),
            total_net=float(totals.net),
            total_vat=float(totals.vat),
            total_gross=float(totals.gross),
            pdf_relpath=relpath_for(pdf_current_path),
            current_version=version,
        )
        store.add_version(
            invoice_id,
            version=version,
            snapshot={"invoice": invoice_snapshot, "lines": lines},
            pdf_relpath=relpath_for(pdf_version_path),
            pdf_sha256=pdf.sha256,
            created_by=self.actor_user_id,
        )
        self._log_invoice_event(
            invoice_id,
            action="outgoing.pdf_generated",
            before={"status": current.get("status"), "current_version": int(current.get("current_version") or 0)},
            after={"status": current.get("status"), "current_version": version},
            meta={"pdf_sha256": pdf.sha256, "total_gross": float(totals.gross)},
        )

    def _log_invoice_event(
        self,
        invoice_id: int,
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
            invoice_kind="outgoing",
            invoice_id=invoice_id,
            action=action,
            actor_user_id=self.actor_user_id,
            before=before,
            after=after,
            meta=meta,
        )
