from __future__ import annotations

from flask import Blueprint, abort, current_app, g, redirect, render_template, request, url_for

from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.storage import get_invoice_mode
from scaffold.permissions import user_roles
from services.incoming_invoice_mutation_service import IncomingInvoiceMutationService
from services.incoming_invoice_query_service import IncomingInvoiceQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
<<<<<<< Updated upstream
from utils.request_throttle import consume_request_throttle
=======
>>>>>>> Stashed changes


incoming_invoices_bp = Blueprint(
    "incoming_invoices",
    __name__,
    url_prefix="/invoices/incoming",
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


def _ensure_invoice_viewer():
    roles = user_roles()
    if not ({"USER", "ADMIN"} & roles):
        abort(403)


def _ensure_admin():
    if "ADMIN" not in user_roles():
        abort(403)


def _ensure_can_view_incoming(incoming_id: int):
    roles = user_roles()
    wf_store = IncomingWorkflowStore(g.db)
    if not wf_store.can_view_incoming(incoming_id, user_id=_user_id(), roles=roles):
        abort(403)


def _ensure_can_act_on_incoming(incoming_id: int):
    roles = user_roles()
    wf_store = IncomingWorkflowStore(g.db)
    if not wf_store.can_act_on_incoming(incoming_id, user_id=_user_id(), roles=roles):
        abort(403)


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _query_service() -> IncomingInvoiceQueryService:
    return IncomingInvoiceQueryService(g.db)


def _mutation_service() -> IncomingInvoiceMutationService:
    return IncomingInvoiceMutationService(g.db, actor_user_id=_user_id(), logger=_app_logger())
<<<<<<< Updated upstream


def _check_throttle(bucket: str) -> None:
    actor = str(_user_id() or "anonymous")
    outcome = consume_request_throttle(
        current_app,
        bucket=bucket,
        actor=actor,
        remote_addr=request.remote_addr,
        max_attempts=int(current_app.config.get("REQUEST_THROTTLE_MAX_ATTEMPTS") or 10),
        window_seconds=int(current_app.config.get("REQUEST_THROTTLE_WINDOW_SECONDS") or 60),
        lockout_seconds=int(current_app.config.get("REQUEST_THROTTLE_LOCKOUT_SECONDS") or 120),
    )
    if not outcome["allowed"]:
        logger = _app_logger()
        if logger:
            logger.log_event(
                event_type="security.request_throttled",
                level="warning",
                actor_user_id=_user_id(),
                request_id=None,
                route=request.path,
                method=request.method,
                status_code=429,
                duration_ms=None,
                ip=request.remote_addr,
                user_agent=request.headers.get("User-Agent"),
                message="rate_limit_exceeded",
                payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
            )
        abort(429, f"rate limit exceeded ({outcome['retry_after']}s)")
=======
>>>>>>> Stashed changes


@incoming_invoices_bp.get("")
@incoming_invoices_bp.get("/")
@login_required
def list_incoming():
    _ensure_invoice_viewer()
    bundle = _query_service().get_list_bundle(roles=user_roles(), user_id=_user_id())
    return render_template("incoming/list.html", **bundle)


@incoming_invoices_bp.post("/poll")
@login_required
def poll_inbox():
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    if get_invoice_mode() != "prod":
        abort(404)
    stats = _mutation_service().poll_inbox(invoice_mode=get_invoice_mode())
    if not stats:
        return list_incoming()
    bundle = _query_service().get_list_bundle(roles=user_roles(), user_id=_user_id(), poll_stats=stats)
    return render_template("incoming/list.html", **bundle)


@incoming_invoices_bp.get("/upload")
@login_required
def upload_form():
    _ensure_invoice_viewer()
    return render_template("incoming/upload.html", invoice_mode=get_invoice_mode())


@incoming_invoices_bp.post("/upload")
@login_required
def upload_submit():
    _ensure_invoice_viewer()
<<<<<<< Updated upstream
    _check_throttle("incoming.upload")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    incoming_id = _mutation_service().create_uploaded_invoice(
        request.files.get("pdf"),
        request.form,
        max_upload_bytes=int(current_app.config.get("INVOICE_MAX_UPLOAD_BYTES", 20 * 1024 * 1024)),
    )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/simulate")
@login_required
def simulate_incoming():
    _ensure_invoice_viewer()
<<<<<<< Updated upstream
    _check_throttle("incoming.simulate")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    if get_invoice_mode() != "dev" or not current_app.config.get("INVOICE_ENABLE_DEV_SIMULATIONS", True):
        abort(404)
    incoming_id = _mutation_service().simulate_incoming()
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.get("/<int:incoming_id>")
@login_required
def view_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    roles = user_roles()
    uid = _user_id()
    query_service = _query_service()
    inv = query_service.prepare_invoice_for_view(incoming_id, roles=roles, user_id=uid)
    if not inv:
        abort(404)

    _ensure_can_view_incoming(incoming_id)
    bundle = query_service.get_detail_bundle(incoming_id, invoice=inv, roles=roles, user_id=uid)
    return render_template("incoming/detail.html", **bundle)


@incoming_invoices_bp.post("/<int:incoming_id>/update")
@login_required
def update_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    _ensure_can_view_incoming(incoming_id)
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().update_incoming(incoming_id, request.form)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/approve")
@login_required
def approve_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    _ensure_can_act_on_incoming(incoming_id)
<<<<<<< Updated upstream
    _check_throttle("incoming.approve")
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().approve_incoming(incoming_id, request.form)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/reject")
@login_required
def reject_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    _ensure_can_act_on_incoming(incoming_id)
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().reject_incoming(incoming_id)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/archive")
@login_required
def archive_incoming(incoming_id: int):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().archive_incoming(incoming_id)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/workflow/refresh")
@login_required
def refresh_workflow(incoming_id: int):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().refresh_workflow(incoming_id)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/workflow/override")
@login_required
def override_workflow(incoming_id: int):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().override_workflow(incoming_id, request.form)
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))
