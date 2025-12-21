from __future__ import annotations

from pathlib import Path

from flask import Blueprint, abort, g, send_file

from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.outgoing_invoice import OutgoingInvoiceStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.storage import storage_root
from scaffold.permissions import user_roles
from utils.auth import login_required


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


@invoice_files_bp.get("/outgoing/<int:invoice_id>/current")
@login_required
def outgoing_current(invoice_id: int):
    store = OutgoingInvoiceStore(g.db)
    inv = store.get(invoice_id)
    if not inv or not inv.get("pdf_relpath"):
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
    store = OutgoingInvoiceStore(g.db)
    inv = store.get(invoice_id)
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
    return send_file(p, mimetype="application/pdf", as_attachment=False, download_name=f"invoice-{invoice_id}-v{version}.pdf")


@invoice_files_bp.get("/incoming/<int:incoming_id>/current")
@login_required
def incoming_current(incoming_id: int):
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
