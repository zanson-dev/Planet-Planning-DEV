from __future__ import annotations

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, url_for

from invoices.services.storage import get_invoice_mode
from scaffold.permissions import user_roles
from services.outgoing_invoice_mutation_service import OutgoingInvoiceMutationService
from services.outgoing_invoice_query_service import OutgoingInvoiceQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf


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


<<<<<<< Updated upstream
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
=======
def _query_service() -> OutgoingInvoiceQueryService:
    return OutgoingInvoiceQueryService(g.db)


def _mutation_service() -> OutgoingInvoiceMutationService:
    return OutgoingInvoiceMutationService(g.db, actor_user_id=_user_id(), logger=_app_logger())
>>>>>>> Stashed changes


@outgoing_invoices_bp.get("")
@outgoing_invoices_bp.get("/")
@login_required
def list_outgoing():
    _ensure_invoice_creator()
    return render_template("outgoing/list.html", **_query_service().list_outgoing_bundle())


@outgoing_invoices_bp.get("/create")
@login_required
def create_from_project_form():
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    project_id = request.args.get("project_id", type=int)
    svc = ProjectService(g.db)

    projects = g.db.execute(
        "SELECT project_id, project, customer_id, client_id FROM project ORDER BY project_id DESC"
    ).fetchall()
    projects = [dict(r) for r in projects]

    project = svc.get_project(project_id) if project_id else None
    tasks = svc.get_tasks(project_id) if project_id else []
    time_entries = svc.get_time_entries(project_id) if project_id else []

    return render_template(
        "outgoing/create_from_project.html",
        projects=projects,
        project=project,
        tasks=tasks,
        time_entries=time_entries,
        today=datetime.utcnow().date().isoformat(),
        invoice_mode=get_invoice_mode(),
    )
=======
    bundle = _query_service().get_create_from_project_bundle(request.args.get("project_id", type=int))
    return render_template("outgoing/create_from_project.html", **bundle)
>>>>>>> Stashed changes


@outgoing_invoices_bp.post("/create")
@login_required
def create_from_project_submit():
    _ensure_invoice_creator()
<<<<<<< Updated upstream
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

    selected_task_ids = set((request.form.getlist("task_id") or []))
    selected_time_ids = set((request.form.getlist("time_entry_id") or []))
    hourly_rate = float(request.form.get("hourly_rate") or 0)

    lines = []
    for t in svc.get_tasks(project_id) or []:
        tid = str(t.get("id"))
        if tid not in selected_task_ids:
            continue
        lines.append(
            {
                "line_type": "task",
                "source_id": int(t.get("id")),
                "description": t.get("name") or "Task",
                "quantity": 1,
                "unit": "st",
                "unit_price": 0,
                "vat_rate": vat_rate,
            }
        )

    for te in svc.get_time_entries(project_id) or []:
        teid = str(te.get("id"))
        if teid not in selected_time_ids:
            continue
        desc = (te.get("task_name") or "Time entry").strip()
        if te.get("notes"):
            desc = f"{desc} - {te.get('notes')}"
        lines.append(
            {
                "line_type": "time",
                "source_id": int(te.get("id")),
                "description": desc,
                "quantity": float(te.get("hours") or 0),
                "unit": "h",
                "unit_price": hourly_rate,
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

=======
    if not validate_csrf():
        abort(400, "invalid csrf token")
    invoice_id = _mutation_service().create_from_project(request.form)
>>>>>>> Stashed changes
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.get("/<int:invoice_id>")
@login_required
def view_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    bundle = _query_service().get_outgoing_detail_bundle(invoice_id)
    if not bundle:
        abort(404)
    return render_template("outgoing/detail.html", **bundle)


@outgoing_invoices_bp.post("/<int:invoice_id>/update")
@login_required
def update_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    updated = _mutation_service().update_outgoing(invoice_id, request.form)
    if request.headers.get("X-Requested-With") == "fetch":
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
    if not validate_csrf():
        abort(400, "invalid csrf token")
    if get_invoice_mode() != "dev" or not current_app.config.get("INVOICE_ENABLE_DEV_SIMULATIONS", True):
        abort(404)
    _mutation_service().simulate_send(invoice_id)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/send")
@login_required
def send_outgoing(invoice_id: int):
    _ensure_invoice_creator()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    if get_invoice_mode() != "prod":
        abort(404)
    _mutation_service().send_outgoing(invoice_id, invoice_mode=get_invoice_mode())
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/mark_paid")
@login_required
def mark_paid(invoice_id: int):
    _ensure_invoice_creator()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().mark_paid(invoice_id)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/cancel")
@login_required
def cancel(invoice_id: int):
    _ensure_invoice_creator()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().cancel(invoice_id)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))
