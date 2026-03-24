from __future__ import annotations

from pathlib import Path

from flask import Blueprint, Response, abort, current_app, g, request, send_file

from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.outgoing_invoice import OutgoingInvoiceStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.storage import storage_root
from scaffold.permissions import user_roles
from utils.auth import login_required
from utils.request_throttle import consume_request_throttle
from views.projects import project_views as project_base


invoice_files_bp = Blueprint("invoice_files", __name__, url_prefix="/invoices/files")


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


def _safe_path_from_rel(rel: str) -> Path:
    root = storage_root().resolve()
    p = root.joinpath(rel).resolve()
    try:
        p.relative_to(root)
    except Exception as exc:
        raise ValueError("Unsafe PDF path") from exc
    return p


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _check_download_throttle(bucket: str) -> Response | None:
    try:
        from flask import session

        user = session.get("user") or {}
    except Exception:
        user = {}
    actor = str((user or {}).get("username") or _user_id() or "anonymous")
    outcome = consume_request_throttle(
        current_app,
        bucket=bucket,
        actor=actor,
        remote_addr=request.remote_addr,
        max_attempts=int(current_app.config.get("REQUEST_THROTTLE_MAX_ATTEMPTS") or 10),
        window_seconds=int(current_app.config.get("REQUEST_THROTTLE_WINDOW_SECONDS") or 60),
        lockout_seconds=int(current_app.config.get("REQUEST_THROTTLE_LOCKOUT_SECONDS") or 120),
    )
    if outcome["allowed"]:
        return None
    logger = _app_logger()
    if logger:
        logger.log_event(
            event_type="security.request_throttled",
            level="warning",
            actor_user_id=_user_id(),
            request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            route=request.path,
            method=request.method,
            status_code=429,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message="rate_limit_exceeded",
            payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
        )
    return Response("rate limit exceeded", status=429, headers={"Retry-After": str(outcome["retry_after"])})


def _ensure_outgoing_project_scope(invoice: dict, *, gate: str) -> None:
    try:
        pid = int(invoice.get("project_id"))
    except Exception:
        abort(404)
    project_base._ensure_project_scope(pid, gate=gate)


@invoice_files_bp.get("/outgoing/<int:invoice_id>/current")
@login_required
def outgoing_current(invoice_id: int):
    throttled = _check_download_throttle("outgoing.pdf.current")
    if throttled is not None:
        return throttled
    store = OutgoingInvoiceStore(g.db)
    inv = store.get(invoice_id)
    if not inv:
        abort(404)
    _ensure_outgoing_project_scope(inv, gate="outgoing.invoice.pdf.current")
    if not inv.get("pdf_relpath"):
        abort(404)
    try:
        p = _safe_path_from_rel(inv["pdf_relpath"])
    except ValueError:
        abort(404)
    if not p.exists():
        abort(404)
    return send_file(p, mimetype="application/pdf", as_attachment=False, download_name=f"invoice-{invoice_id}.pdf")


@invoice_files_bp.get("/outgoing/<int:invoice_id>/version/<int:version>")
@login_required
def outgoing_version(invoice_id: int, version: int):
    throttled = _check_download_throttle("outgoing.pdf.version")
    if throttled is not None:
        return throttled
    store = OutgoingInvoiceStore(g.db)
    inv = store.get(invoice_id)
    if not inv:
        abort(404)
    _ensure_outgoing_project_scope(inv, gate="outgoing.invoice.pdf.version")
    match = None
    for v in inv.get("versions") or []:
        if int(v.get("version") or 0) == int(version):
            match = v
            break
    if not match or not match.get("pdf_relpath"):
        abort(404)
    try:
        p = _safe_path_from_rel(match["pdf_relpath"])
    except ValueError:
        abort(404)
    if not p.exists():
        abort(404)
    return send_file(p, mimetype="application/pdf", as_attachment=False, download_name=f"invoice-{invoice_id}-v{version}.pdf")


@invoice_files_bp.get("/incoming/<int:incoming_id>/current")
@login_required
def incoming_current(incoming_id: int):
    throttled = _check_download_throttle("incoming.pdf.current")
    if throttled is not None:
        return throttled
    wf_store = IncomingWorkflowStore(g.db)
    if not wf_store.can_view_incoming(incoming_id, user_id=_user_id(), roles=user_roles()):
        abort(403)
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv or not inv.get("pdf_relpath"):
        abort(404)
    try:
        p = _safe_path_from_rel(inv["pdf_relpath"])
    except ValueError:
        abort(404)
    if not p.exists():
        abort(404)
    return send_file(p, mimetype="application/pdf", as_attachment=False, download_name=f"incoming-{incoming_id}.pdf")


@invoice_files_bp.get("/incoming/<int:incoming_id>/version/<int:version>")
@login_required
def incoming_version(incoming_id: int, version: int):
    throttled = _check_download_throttle("incoming.pdf.version")
    if throttled is not None:
        return throttled
    wf_store = IncomingWorkflowStore(g.db)
    if not wf_store.can_view_incoming(incoming_id, user_id=_user_id(), roles=user_roles()):
        abort(403)
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv:
        abort(404)
    match = None
    for v in inv.get("versions") or []:
        if int(v.get("version") or 0) == int(version):
            match = v
            break
    if not match or not match.get("pdf_relpath"):
        abort(404)
    try:
        p = _safe_path_from_rel(match["pdf_relpath"])
    except ValueError:
        abort(404)
    if not p.exists():
        abort(404)
    return send_file(
        p,
        mimetype="application/pdf",
        as_attachment=False,
        download_name=f"incoming-{incoming_id}-v{version}.pdf",
    )


@invoice_files_bp.get("/incoming/<int:incoming_id>/download")
@login_required
def incoming_download(incoming_id: int):
    throttled = _check_download_throttle("incoming.pdf.download")
    if throttled is not None:
        return throttled
    wf_store = IncomingWorkflowStore(g.db)
    if not wf_store.can_view_incoming(incoming_id, user_id=_user_id(), roles=user_roles()):
        abort(403)
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv or not inv.get("pdf_relpath"):
        abort(404)
    try:
        p = _safe_path_from_rel(inv["pdf_relpath"])
    except ValueError:
        abort(404)
    if not p.exists():
        abort(404)
    return send_file(p, mimetype="application/pdf", as_attachment=True, download_name=f"incoming-{incoming_id}.pdf")
