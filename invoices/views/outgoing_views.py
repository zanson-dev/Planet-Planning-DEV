from __future__ import annotations

from datetime import datetime

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, url_for

from invoices.models.outgoing_invoice import OutgoingInvoiceStore
from invoices.services.email_sender import EmailSender
from invoices.services.invoice_generator import compute_totals
from invoices.services.pdf_service import render_outgoing_invoice_pdf, write_pdf
from invoices.services.storage import get_invoice_mode, outgoing_current_pdf, outgoing_version_pdf, relpath_for
from scaffold.permissions import user_roles
from services.project_service import ProjectService
from utils.auth import login_required

try:
    from logging_system.services.audit_service import safe_log_invoice_event
except Exception:  # pragma: no cover
    safe_log_invoice_event = None  # type: ignore[assignment]


outgoing_invoices_bp = Blueprint(
    "outgoing_invoices",
    __name__,
    url_prefix="/invoices/outgoing",
    template_folder="../templates",
)


def _user_id() -> int | None:
    try:
        from flask import session

        user = session.get("user") or {}
    except Exception:
        user = {}
    uid = user.get("user_id") or user.get("id")
    try:
        return int(uid)
    except Exception:
        return None


def _ensure_invoice_creator():
    roles = user_roles()
    if not ({"USER", "ADMIN"} & roles):
        abort(403)


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _ensure_role_pricing_table():
    g.db.execute(
        """
        CREATE TABLE IF NOT EXISTS economy_role_pricing (
            role_id INTEGER PRIMARY KEY,
            hourly_rate REAL NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL,
            updated_by INTEGER
        )
        """
    )


def _role_rate_by_user(user_ids: list[int]) -> dict[int, dict[str, object]]:
    if not user_ids:
        return {}
    _ensure_role_pricing_table()
    placeholders = ",".join("?" for _ in user_ids)
    try:
        rows = g.db.execute(
            f"""
            SELECT urm.user_id AS user_id,
                   COALESCE(MAX(erp.hourly_rate), 0) AS hourly_rate,
                   GROUP_CONCAT(DISTINCT r.role_name) AS role_names
              FROM user_role_map urm
              LEFT JOIN role r ON r.role_id = urm.role_id
              LEFT JOIN economy_role_pricing erp ON erp.role_id = urm.role_id
             WHERE urm.user_id IN ({placeholders})
             GROUP BY urm.user_id
            """,
            tuple(int(uid) for uid in user_ids),
        ).fetchall()
    except Exception:
        return {}
    out: dict[int, dict[str, object]] = {}
    for r in rows:
        uid = int(r["user_id"])
        out[uid] = {
            "hourly_rate": float(r["hourly_rate"] or 0),
            "role_names": str(r["role_names"] or ""),
        }
    return out


def _persist_pdf_version(store: OutgoingInvoiceStore, invoice_id: int, created_by: int | None):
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
        created_by=created_by,
    )
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.pdf_generated",
                actor_user_id=created_by,
                before={"status": current.get("status"), "current_version": int(current.get("current_version") or 0)},
                after={"status": current.get("status"), "current_version": version},
                meta={"pdf_sha256": pdf.sha256, "total_gross": float(totals.gross)},
            )


@outgoing_invoices_bp.get("")
@outgoing_invoices_bp.get("/")
@login_required
def list_outgoing():
    _ensure_invoice_creator()
    store = OutgoingInvoiceStore(g.db)
    invoices = store.list()
    return render_template("outgoing/list.html", invoices=invoices, invoice_mode=get_invoice_mode())


@outgoing_invoices_bp.get("/create")
@login_required
def create_from_project_form():
    _ensure_invoice_creator()
    project_id = request.args.get("project_id", type=int)
    svc = ProjectService(g.db)

    projects = g.db.execute(
        "SELECT project_id, project, customer_id, client_id FROM project ORDER BY project_id DESC"
    ).fetchall()
    projects = [dict(r) for r in projects]

    project = svc.get_project(project_id) if project_id else None
    time_entries = svc.get_time_entries(project_id) if project_id else []
    user_ids = sorted({int(te.get("user_id")) for te in time_entries if te.get("user_id") is not None})
    user_rate_map = _role_rate_by_user(user_ids) if user_ids else {}
    for te in time_entries:
        uid = te.get("user_id")
        try:
            uid = int(uid) if uid is not None else None
        except Exception:
            uid = None
        info = user_rate_map.get(uid or -1, {"hourly_rate": 0.0, "role_names": ""})
        te["hourly_rate"] = float(info.get("hourly_rate") or 0)
        te["role_names"] = str(info.get("role_names") or "")
        te["line_total"] = float(te.get("hours") or 0) * te["hourly_rate"]

    return render_template(
        "outgoing/create_from_project.html",
        projects=projects,
        project=project,
        time_entries=time_entries,
        today=datetime.utcnow().date().isoformat(),
        invoice_mode=get_invoice_mode(),
    )


@outgoing_invoices_bp.post("/create")
@login_required
def create_from_project_submit():
    _ensure_invoice_creator()
    project_id = request.form.get("project_id", type=int)
    if not project_id:
        abort(400, "project_id is required")

    svc = ProjectService(g.db)
    project = svc.get_project(project_id)
    if not project:
        abort(404, "Project not found")

    customer_name = (request.form.get("customer_name") or project.get("name") or "Customer").strip()
    customer_email = (request.form.get("customer_email") or "").strip() or None
    customer_address = (request.form.get("customer_address") or "").strip() or None
    currency = (request.form.get("currency") or "SEK").strip().upper()
    vat_rate = float(request.form.get("vat_rate") or 25)
    discount_rate = float(request.form.get("discount_rate") or 0)
    notes = (request.form.get("notes") or "").strip() or None
    issue_date = (request.form.get("issue_date") or datetime.utcnow().date().isoformat()).strip()
    due_date = (request.form.get("due_date") or "").strip() or None

    selected_time_ids = set((request.form.getlist("time_entry_id") or []))
    time_entries = svc.get_time_entries(project_id) or []
    user_ids = sorted({int(te.get("user_id")) for te in time_entries if te.get("user_id") is not None})
    user_rate_map = _role_rate_by_user(user_ids) if user_ids else {}

    lines = []
    for te in time_entries:
        teid = str(te.get("id"))
        if teid not in selected_time_ids:
            continue
        desc = (te.get("task_name") or "Time entry").strip()
        if te.get("notes"):
            desc = f"{desc} - {te.get('notes')}"
        uid = te.get("user_id")
        try:
            uid = int(uid) if uid is not None else None
        except Exception:
            uid = None
        user_rate = float((user_rate_map.get(uid or -1, {}) or {}).get("hourly_rate") or 0)
        lines.append(
            {
                "line_type": "time",
                "source_id": int(te.get("id")),
                "description": desc,
                "quantity": float(te.get("hours") or 0),
                "unit": "h",
                "unit_price": user_rate,
                "vat_rate": vat_rate,
            }
        )

    store = OutgoingInvoiceStore(g.db)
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
        created_by=_user_id(),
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
    pdf_rel_current = relpath_for(pdf_current_path)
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
        pdf_relpath=pdf_rel_current,
        current_version=version,
    )
    store.add_version(
        invoice_id,
        version=version,
        snapshot={"invoice": store.get(invoice_id), "lines": lines},
        pdf_relpath=relpath_for(pdf_version_path),
        pdf_sha256=pdf.sha256,
        created_by=_user_id(),
    )
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.created",
                actor_user_id=_user_id(),
                before=None,
                after={"status": "draft", "current_version": version, "total_gross": float(totals.gross)},
                meta={"project_id": int(project_id), "pdf_sha256": pdf.sha256},
            )

    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.get("/<int:invoice_id>")
@login_required
def view_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    store = OutgoingInvoiceStore(g.db)
    invoice = store.get(invoice_id)
    if not invoice:
        abort(404)
    return render_template("outgoing/detail.html", invoice=invoice, invoice_mode=get_invoice_mode())


@outgoing_invoices_bp.post("/<int:invoice_id>/update")
@login_required
def update_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    store = OutgoingInvoiceStore(g.db)
    current = store.get(invoice_id)
    if not current:
        abort(404)
    if current.get("locked_at"):
        abort(409, "Invoice is locked")

    customer_name = (request.form.get("customer_name") or "").strip() or "Customer"
    customer_email = (request.form.get("customer_email") or "").strip() or None
    customer_address = (request.form.get("customer_address") or "").strip() or None
    currency = (request.form.get("currency") or (current.get("currency") or "SEK")).strip().upper()
    vat_rate = float(request.form.get("vat_rate") or (current.get("vat_rate") or 25))
    discount_rate = float(request.form.get("discount_rate") or (current.get("discount_rate") or 0))
    notes = (request.form.get("notes") or "").strip() or None
    issue_date = (request.form.get("issue_date") or "").strip() or None
    due_date = (request.form.get("due_date") or "").strip() or None

    descs = request.form.getlist("line_description")
    qtys = request.form.getlist("line_quantity")
    units = request.form.getlist("line_unit")
    prices = request.form.getlist("line_unit_price")
    types = request.form.getlist("line_type")
    source_ids = request.form.getlist("line_source_id")

    lines = []
    for i in range(max(len(descs), len(qtys), len(prices))):
        desc = (descs[i] if i < len(descs) else "").strip()
        if not desc:
            continue
        try:
            qty = float(qtys[i]) if i < len(qtys) and qtys[i] not in ("", None) else 0.0
        except Exception:
            qty = 0.0
        try:
            price = float(prices[i]) if i < len(prices) and prices[i] not in ("", None) else 0.0
        except Exception:
            price = 0.0
        unit = (units[i] if i < len(units) else "").strip()
        ltype = (types[i] if i < len(types) else "manual").strip() or "manual"
        sid_raw = source_ids[i] if i < len(source_ids) else ""
        try:
            sid = int(sid_raw) if sid_raw not in ("", None) else None
        except Exception:
            sid = None
        lines.append(
            {
                "line_type": ltype,
                "source_id": sid,
                "description": desc,
                "quantity": qty,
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
        created_by=_user_id(),
    )
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.updated",
                actor_user_id=_user_id(),
                before={"status": current.get("status"), "current_version": int(current.get("current_version") or 0)},
                after={"status": current.get("status"), "current_version": version, "total_gross": float(totals.gross)},
                meta={"pdf_sha256": pdf.sha256},
            )

    if request.headers.get("X-Requested-With") == "fetch":
        updated = store.get(invoice_id) or {}
        return jsonify(
            {
                "status": "success",
                "invoice": updated,
                "pdf_url": url_for("invoice_files.outgoing_current", invoice_id=invoice_id),
            }
        )

    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/simulate_send")
@login_required
def simulate_send(invoice_id: int):
    _ensure_invoice_creator()
    if get_invoice_mode() != "dev" or not current_app.config.get("INVOICE_ENABLE_DEV_SIMULATIONS", True):
        abort(404)
    store = OutgoingInvoiceStore(g.db)
    current = store.get(invoice_id)
    if not current:
        abort(404)
    if current.get("locked_at"):
        return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    store.set_status(invoice_id, status="sent", locked_at=now, sent_at=now)
    _persist_pdf_version(store, invoice_id, _user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.sent",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "sent", "sent_at": now},
                meta={"mode": "dev", "simulated": True},
            )
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/send")
@login_required
def send_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    if get_invoice_mode() != "prod":
        abort(404)

    store = OutgoingInvoiceStore(g.db)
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

    EmailSender(invoice_mode=get_invoice_mode()).send_pdf(
        to_email=to_email,
        subject=f"Invoice {current.get('invoice_number') or invoice_id}",
        body="Please find your invoice attached.",
        pdf_path=pdf_current_path,
        filename=f"invoice-{current.get('invoice_number') or invoice_id}.pdf",
    )

    now = datetime.utcnow().replace(microsecond=0).isoformat()
    store.set_status(invoice_id, status="sent", locked_at=now, sent_at=now)
    _persist_pdf_version(store, invoice_id, _user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.sent",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "sent", "sent_at": now},
                meta={"mode": "prod", "simulated": False},
            )
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/mark_paid")
@login_required
def mark_paid(invoice_id: int):
    _ensure_invoice_creator()
    store = OutgoingInvoiceStore(g.db)
    current = store.get(invoice_id)
    if not current:
        abort(404)
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    store.set_status(
        invoice_id,
        status="paid",
        locked_at=current.get("locked_at") or now,
        sent_at=current.get("sent_at"),
        paid_at=now,
        cancelled_at=None,
    )
    _persist_pdf_version(store, invoice_id, _user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.paid",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "paid", "paid_at": now},
            )
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/cancel")
@login_required
def cancel(invoice_id: int):
    _ensure_invoice_creator()
    store = OutgoingInvoiceStore(g.db)
    current = store.get(invoice_id)
    if not current:
        abort(404)
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    store.set_status(
        invoice_id,
        status="cancelled",
        locked_at=current.get("locked_at") or now,
        sent_at=current.get("sent_at"),
        paid_at=current.get("paid_at"),
        cancelled_at=now,
    )
    _persist_pdf_version(store, invoice_id, _user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="outgoing",
                invoice_id=invoice_id,
                action="outgoing.cancelled",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "cancelled", "cancelled_at": now},
            )
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))
