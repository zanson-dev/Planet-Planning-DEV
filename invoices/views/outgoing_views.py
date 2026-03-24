from __future__ import annotations

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, url_for

from invoices.services.storage import get_invoice_mode
from scaffold.permissions import user_roles
from services.outgoing_invoice_mutation_service import OutgoingInvoiceMutationService
from services.outgoing_invoice_query_service import OutgoingInvoiceQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
<<<<<<< Updated upstream
from views.projects import project_views as project_base
=======
>>>>>>> Stashed changes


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


def _query_service() -> OutgoingInvoiceQueryService:
    return OutgoingInvoiceQueryService(g.db)


def _mutation_service() -> OutgoingInvoiceMutationService:
    return OutgoingInvoiceMutationService(g.db, actor_user_id=_user_id(), logger=_app_logger())
<<<<<<< Updated upstream


def _can_access_project(pid: int | None) -> bool:
    try:
        project_id = int(pid) if pid is not None else None
    except Exception:
        project_id = None
    if project_id is None:
        return False
    try:
        return bool(project_base._can_access_project(project_id))
    except Exception:
        return False


def _ensure_outgoing_invoice_scope(invoice_id: int, *, gate: str) -> None:
    pid = project_base._project_id_for_outgoing_invoice(invoice_id)
    if pid is None:
        abort(404)
    project_base._ensure_project_scope(pid, gate=gate)
=======
>>>>>>> Stashed changes


@outgoing_invoices_bp.get("")
@outgoing_invoices_bp.get("/")
@login_required
def list_outgoing():
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    bundle = _query_service().list_outgoing_bundle()
    invoices = bundle.get("invoices") or []
    bundle["invoices"] = [inv for inv in invoices if _can_access_project(inv.get("project_id"))]
    return render_template("outgoing/list.html", **bundle)
=======
    return render_template("outgoing/list.html", **_query_service().list_outgoing_bundle())
>>>>>>> Stashed changes


@outgoing_invoices_bp.get("/create")
@login_required
def create_from_project_form():
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    project_id = request.args.get("project_id", type=int)
    if project_id is not None:
        project_base._ensure_project_scope(project_id, gate="outgoing.invoice.create_form")
    bundle = _query_service().get_create_from_project_bundle(project_id)
    projects = bundle.get("projects") or []
    bundle["projects"] = [row for row in projects if _can_access_project(row.get("project_id"))]
=======
    bundle = _query_service().get_create_from_project_bundle(request.args.get("project_id", type=int))
>>>>>>> Stashed changes
    return render_template("outgoing/create_from_project.html", **bundle)


@outgoing_invoices_bp.post("/create")
@login_required
def create_from_project_submit():
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    project_id = request.form.get("project_id", type=int)
    if not project_id:
        abort(400, "project_id is required")
    project_base._ensure_project_scope(project_id, gate="outgoing.invoice.create")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    invoice_id = _mutation_service().create_from_project(request.form)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.get("/<int:invoice_id>")
@login_required
def view_outgoing(invoice_id: int):
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.view")
=======
>>>>>>> Stashed changes
    bundle = _query_service().get_outgoing_detail_bundle(invoice_id)
    if not bundle:
        abort(404)
    return render_template("outgoing/detail.html", **bundle)


@outgoing_invoices_bp.post("/<int:invoice_id>/update")
@login_required
def update_outgoing(invoice_id: int):
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.update")
=======
>>>>>>> Stashed changes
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
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.simulate_send")
=======
>>>>>>> Stashed changes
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
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.send")
=======
>>>>>>> Stashed changes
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
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.mark_paid")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().mark_paid(invoice_id)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))


@outgoing_invoices_bp.post("/<int:invoice_id>/cancel")
@login_required
def cancel(invoice_id: int):
    _ensure_invoice_creator()
<<<<<<< Updated upstream
    _ensure_outgoing_invoice_scope(invoice_id, gate="outgoing.invoice.cancel")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().cancel(invoice_id)
    return redirect(url_for("outgoing_invoices.view_outgoing", invoice_id=invoice_id))
