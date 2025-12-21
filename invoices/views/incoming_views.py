from __future__ import annotations

import hashlib
import json
from datetime import datetime

from flask import Blueprint, abort, current_app, g, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore, IncomingAllocationStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.dummy_inbox import generate_dummy_incoming_pdf
from invoices.services.inbox_receiver import receive_incoming_invoices
from invoices.services.pdf_parser import extract_pdf_metadata
from invoices.services.storage import get_invoice_mode, incoming_current_pdf, incoming_version_pdf, relpath_for
from scaffold.permissions import user_roles
from utils.auth import login_required

try:
    from logging_system.services.audit_service import safe_log_invoice_event
except Exception:  # pragma: no cover
    safe_log_invoice_event = None  # type: ignore[assignment]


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


def _set_status_with_version(store: IncomingInvoiceStore, incoming_id: int, *, status: str, created_by: int | None):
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
        created_by=created_by,
    )


def _save_accounting_selection(incoming_id: int, *, created_by: int | None):
    store = IncomingInvoiceStore(g.db)
    current = store.get(incoming_id)
    if not current:
        abort(404)

    project_id_raw = (request.form.get("project_id") or "").strip()
    note = (request.form.get("approved_note") or "").strip() or None

    project_id = None
    if project_id_raw:
        try:
            project_id = int(project_id_raw)
        except Exception:
            abort(400, "Invalid project_id")

    accounts_store = AccountsStore(g.db)
    cat_map_store = CostCategoryAccountMapStore(g.db)
    settings = accounts_store.get_settings()

    currency = current.get("currency") or "SEK"

    cost_category_ids = request.form.getlist("alloc_cost_category_id")
    account_numbers = request.form.getlist("alloc_account_number")
    amounts = request.form.getlist("alloc_amount")
    notes = request.form.getlist("alloc_note")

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

        # Skip completely empty rows
        if cost_category_id is None and amount_val is None and not row_note and not account_number_raw:
            continue

        if amount_val is None:
            abort(400, "Each allocation row must have an amount")
        if amount_val < 0:
            abort(400, "Allocation amount must be >= 0")

        if not account_number:
            abort(400, "No account selected and no defaults configured")

        row = g.db.execute(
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

    inv_amount = current.get("amount")
    if inv_amount is None:
        abort(400, "Set invoice amount before approving splits")
    try:
        expected = float(inv_amount)
    except Exception:
        expected = None
    if expected is not None:
        total = sum(float(a.get("amount") or 0) for a in allocations)
        if abs(total - expected) > 0.01:
            abort(400, f"Split total ({total:.2f}) must equal invoice amount ({expected:.2f})")

    IncomingAllocationStore(g.db).replace_many(incoming_id, allocations=allocations, created_by=created_by)

    now = datetime.utcnow().replace(microsecond=0).isoformat()
    approved_account_number = allocations[0]["account_number"] if len(allocations) == 1 else None
    g.db.execute(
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
    g.db.commit()
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            try:
                total = sum(float(a.get("amount") or 0) for a in allocations)
            except Exception:
                total = None
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.accounting_selected",
                actor_user_id=created_by,
                before={"status": current.get("status")},
                after={"approved_project_id": project_id, "approved_account_number": approved_account_number},
                meta={"allocations": len(allocations), "total": total},
            )


def _validate_pdf_upload(file_storage) -> tuple[bytes, str]:
    if not file_storage:
        abort(400, "No file uploaded")
    filename = secure_filename(file_storage.filename or "")
    if not filename.lower().endswith(".pdf"):
        abort(400, "Only .pdf files are allowed")
    data = file_storage.read() or b""
    if len(data) < 5 or not data.startswith(b"%PDF"):
        abort(400, "Invalid PDF")
    max_bytes = int(current_app.config.get("INVOICE_MAX_UPLOAD_BYTES", 20 * 1024 * 1024))
    if len(data) > max_bytes:
        abort(413, "PDF too large")
    return data, filename


@incoming_invoices_bp.get("")
@incoming_invoices_bp.get("/")
@login_required
def list_incoming():
    _ensure_invoice_viewer()
    roles = user_roles()
    uid = _user_id()

    IncomingWorkflowStore(g.db)  # schema guard

    sql = """
        SELECT i.*,
               w.project_id AS wf_project_id,
               w.detected_project_id AS wf_detected_project_id,
               w.current_step AS wf_current_step,
               w.state AS wf_state,
               w.assigned_to_user_id AS wf_assigned_to_user_id,
               au.username AS wf_assigned_username
          FROM incoming_invoice i
          LEFT JOIN incoming_invoice_workflow w ON w.incoming_id = i.incoming_id
          LEFT JOIN user au ON au.user_id = w.assigned_to_user_id
    """
    params: list[object] = []
    if "ADMIN" not in roles:
        sql += """
         WHERE i.created_by=?
            OR w.assigned_to_user_id=?
            OR w.team_leader_user_id=?
            OR w.project_manager_user_id=?
            OR w.ceo_user_id=?
        """
        params.extend([uid, uid, uid, uid, uid])
    sql += " ORDER BY i.incoming_id DESC"

    rows = g.db.execute(sql, params).fetchall()
    invoices = [dict(r) for r in rows]
    return render_template(
        "incoming/list.html",
        invoices=invoices,
        invoice_mode=get_invoice_mode(),
        poll_stats=None,
        is_admin=("ADMIN" in roles),
        user_id=uid,
    )


@incoming_invoices_bp.post("/poll")
@login_required
def poll_inbox():
    _ensure_admin()
    if get_invoice_mode() != "prod":
        abort(404)
    stats = receive_incoming_invoices(g.db, invoice_mode=get_invoice_mode(), created_by=_user_id())
    lg = _app_logger()
    if lg:
        lg.log_event(
            event_type="incoming.poll",
            level="info",
            actor_user_id=_user_id(),
            request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            route=request.path,
            method=request.method,
            status_code=200,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message=None,
            payload={"stats": stats},
        )
        if safe_log_invoice_event:
            incoming_ids = stats.get("incoming_ids") if isinstance(stats, dict) else []
            if isinstance(incoming_ids, list):
                for incoming_id in incoming_ids[:100]:
                    try:
                        iid = int(incoming_id)
                    except Exception:
                        continue
                    safe_log_invoice_event(
                        logger=lg,
                        invoice_kind="incoming",
                        invoice_id=iid,
                        action="incoming.received",
                        actor_user_id=_user_id(),
                        before=None,
                        after={"status": "received"},
                        meta={"source": "imap"},
                    )
    return list_incoming() if not stats else render_template(
        "incoming/list.html",
        invoices=[dict(r) for r in g.db.execute(
            """
            SELECT i.*,
                   w.project_id AS wf_project_id,
                   w.detected_project_id AS wf_detected_project_id,
                   w.current_step AS wf_current_step,
                   w.state AS wf_state,
                   w.assigned_to_user_id AS wf_assigned_to_user_id,
                   au.username AS wf_assigned_username
              FROM incoming_invoice i
              LEFT JOIN incoming_invoice_workflow w ON w.incoming_id = i.incoming_id
              LEFT JOIN user au ON au.user_id = w.assigned_to_user_id
             ORDER BY i.incoming_id DESC
            """
        ).fetchall()],
        invoice_mode=get_invoice_mode(),
        poll_stats=stats,
        is_admin=True,
        user_id=_user_id(),
    )


@incoming_invoices_bp.get("/upload")
@login_required
def upload_form():
    _ensure_invoice_viewer()
    return render_template("incoming/upload.html", invoice_mode=get_invoice_mode())


@incoming_invoices_bp.post("/upload")
@login_required
def upload_submit():
    _ensure_invoice_viewer()
    pdf_bytes, original_filename = _validate_pdf_upload(request.files.get("pdf"))
    sha256 = hashlib.sha256(pdf_bytes).hexdigest()
    pdf_meta = extract_pdf_metadata(pdf_bytes)

    store = IncomingInvoiceStore(g.db)
    now = datetime.utcnow().replace(microsecond=0).isoformat()

    supplier_name = (request.form.get("supplier_name") or "").strip() or None
    supplier_email = (request.form.get("supplier_email") or "").strip() or None
    amount_raw = (request.form.get("amount") or "").strip()
    try:
        amount_val = float(amount_raw) if amount_raw else None
    except Exception:
        amount_val = None
    currency = (request.form.get("currency") or "SEK").strip().upper()
    due_date = (request.form.get("due_date") or "").strip() or None

    incoming_id = store.create(
        status="received",
        supplier_name=supplier_name,
        supplier_email=supplier_email,
        amount=amount_val,
        currency=currency,
        due_date=due_date,
        received_at=now,
        pdf_relpath="",
        created_by=_user_id(),
    )

    v = 1
    pdf_v_path = incoming_version_pdf(incoming_id, v)
    pdf_c_path = incoming_current_pdf(incoming_id)
    pdf_v_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_c_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_v_path.write_bytes(pdf_bytes)
    pdf_c_path.write_bytes(pdf_bytes)

    store.update(
        incoming_id,
        supplier_name=supplier_name,
        supplier_email=supplier_email,
        amount=amount_val,
        currency=currency,
        due_date=due_date,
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
            "amount": amount_val,
            "currency": currency,
            "due_date": due_date,
            "received_at": now,
            "sha256": sha256,
            "original_filename": original_filename,
            "pdf_meta": pdf_meta,
        },
        pdf_relpath=relpath_for(pdf_v_path),
        pdf_sha256=sha256,
        created_by=_user_id(),
    )

    IncomingWorkflowStore(g.db).ensure_workflow_for_incoming(
        incoming_id,
        source_texts=[str((pdf_meta or {}).get("text_preview") or "")],
        source_filename=original_filename,
        actor_user_id=_user_id(),
    )

    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            ext = ""
            if "." in (original_filename or ""):
                ext = original_filename.rsplit(".", 1)[-1].lower()
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.received",
                actor_user_id=_user_id(),
                before=None,
                after={"status": "received", "current_version": v, "amount": amount_val, "currency": currency},
                meta={"source": "upload", "pdf_sha256": sha256, "attachment_ext": ext or None},
            )

    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/simulate")
@login_required
def simulate_incoming():
    _ensure_invoice_viewer()
    if get_invoice_mode() != "dev" or not current_app.config.get("INVOICE_ENABLE_DEV_SIMULATIONS", True):
        abort(404)
    try:
        meta, pdf_bytes, sha256 = generate_dummy_incoming_pdf()
    except RuntimeError as exc:
        abort(503, str(exc))

    pdf_meta = extract_pdf_metadata(pdf_bytes)

    store = IncomingInvoiceStore(g.db)
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    incoming_id = store.create(
        status="received",
        supplier_name=meta.get("supplier_name"),
        supplier_email=meta.get("supplier_email"),
        amount=float(meta.get("amount") or 0),
        currency=meta.get("currency") or "SEK",
        due_date=meta.get("due_date"),
        received_at=now,
        pdf_relpath="",
        created_by=_user_id(),
    )

    v = 1
    pdf_v_path = incoming_version_pdf(incoming_id, v)
    pdf_c_path = incoming_current_pdf(incoming_id)
    pdf_v_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_c_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_v_path.write_bytes(pdf_bytes)
    pdf_c_path.write_bytes(pdf_bytes)

    store.update(
        incoming_id,
        supplier_name=meta.get("supplier_name"),
        supplier_email=meta.get("supplier_email"),
        amount=float(meta.get("amount") or 0),
        currency=meta.get("currency") or "SEK",
        due_date=meta.get("due_date"),
        current_version=v,
        status="received",
        pdf_relpath=relpath_for(pdf_c_path),
    )
    store.add_version(
        incoming_id,
        version=v,
        snapshot={**meta, "received_at": now, "sha256": sha256, "pdf_meta": pdf_meta},
        pdf_relpath=relpath_for(pdf_v_path),
        pdf_sha256=sha256,
        created_by=_user_id(),
    )

    IncomingWorkflowStore(g.db).ensure_workflow_for_incoming(
        incoming_id,
        source_texts=[str((pdf_meta or {}).get("text_preview") or ""), str(meta.get("reference") or "")],
        source_filename="dummy-incoming.pdf",
        actor_user_id=_user_id(),
    )

    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.received",
                actor_user_id=_user_id(),
                before=None,
                after={"status": "received", "current_version": v, "amount": float(meta.get("amount") or 0)},
                meta={"source": "simulated", "pdf_sha256": sha256},
            )

    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.get("/<int:incoming_id>")
@login_required
def view_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv:
        abort(404)

    roles = user_roles()
    uid = _user_id()
    wf_store = IncomingWorkflowStore(g.db)

    if not inv.get("workflow") and ("ADMIN" in roles or (inv.get("created_by") is not None and int(inv["created_by"]) == int(uid or -1))):
        source_texts: list[str] = []
        source_subject = None
        source_filename = None
        try:
            versions = inv.get("versions") or []
            if versions:
                snap = json.loads((versions[0] or {}).get("snapshot_json") or "{}")
                pdf_meta = snap.get("pdf_meta") or {}
                if isinstance(pdf_meta, dict):
                    source_texts.append(str(pdf_meta.get("text_preview") or ""))
                source_subject = snap.get("email_subject") or None
                source_filename = snap.get("original_filename") or snap.get("attachment_filename") or None
        except Exception:
            pass
        wf_store.ensure_workflow_for_incoming(
            incoming_id,
            source_texts=source_texts,
            source_email_subject=source_subject,
            source_filename=source_filename,
            actor_user_id=uid,
        )
        inv = store.get(incoming_id) or inv

    _ensure_can_view_incoming(incoming_id)

    # If we already have a numeric detected token (often a project account number) and the project mapping
    # now exists, auto-attach the workflow to the project so the approval UI can preselect the project.
    try:
        wf = inv.get("workflow") if isinstance(inv.get("workflow"), dict) else None
        if wf and wf.get("project_id") is None and wf.get("detected_project_id") is not None:
            detected_num = wf.get("detected_project_id")
            IncomingWorkflowStore(g.db).refresh_workflow_from_sources(
                incoming_id,
                source_texts=[f"Project: {detected_num}"],
                actor_user_id=uid,
                note="auto_attach_from_detected",
            )
            inv = store.get(incoming_id) or inv
    except Exception:
        pass

    accounts_store = AccountsStore(g.db)
    accounts = accounts_store.list_accounts(active_only=True)
    settings = accounts_store.get_settings()
    projects = g.db.execute("SELECT project_id, project FROM project ORDER BY project_id DESC").fetchall()
    projects = [dict(r) for r in projects]
    cost_categories = [dict(r) for r in g.db.execute("SELECT category_id, name FROM cost_category ORDER BY name").fetchall()]
    cost_cat_map = {
        int(r["cost_category_id"]): (r["account_number"] or "")
        for r in CostCategoryAccountMapStore(g.db).list_mappings()
        if r.get("cost_category_id") is not None
    }

    project_default_account = None
    try:
        wf = (inv.get("workflow") or {}) if isinstance(inv.get("workflow"), dict) else None
        wf_project_id = wf.get("project_id") if wf else None
        if wf_project_id is not None:
            project_default_account = accounts_store.get_project_account(int(wf_project_id))
    except Exception:
        project_default_account = None

    users = []
    if "ADMIN" in roles:
        users = [dict(r) for r in g.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()]

    return render_template(
        "incoming/detail.html",
        invoice=inv,
        invoice_mode=get_invoice_mode(),
        accounts=accounts,
        projects=projects,
        acct_settings=settings,
        cost_categories=cost_categories,
        cost_cat_account_map=cost_cat_map,
        project_default_account=project_default_account,
        can_act=wf_store.can_act_on_incoming(incoming_id, user_id=uid, roles=roles),
        is_admin=("ADMIN" in roles),
        users=users,
    )


@incoming_invoices_bp.post("/<int:incoming_id>/update")
@login_required
def update_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    _ensure_can_view_incoming(incoming_id)
    store = IncomingInvoiceStore(g.db)
    current = store.get(incoming_id)
    if not current:
        abort(404)

    supplier_name = (request.form.get("supplier_name") or "").strip() or None
    supplier_email = (request.form.get("supplier_email") or "").strip() or None
    amount = request.form.get("amount")
    try:
        amount_val = float(amount) if amount not in ("", None) else None
    except Exception:
        amount_val = None
    currency = (request.form.get("currency") or (current.get("currency") or "SEK")).strip().upper()
    due_date = (request.form.get("due_date") or "").strip() or None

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
        created_by=_user_id(),
    )
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.updated",
                actor_user_id=_user_id(),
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

    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/approve")
@login_required
def approve_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv:
        abort(404)

    wf_store = IncomingWorkflowStore(g.db)
    _ensure_can_act_on_incoming(incoming_id)

    if (inv.get("status") or "").lower() in {"approved", "rejected", "archived"}:
        abort(400, "Invoice is not actionable")

    note = (request.form.get("approved_note") or "").strip() or None
    _save_accounting_selection(incoming_id, created_by=_user_id())
    wf = wf_store.advance_step(incoming_id, actor_user_id=_user_id(), note=note)
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.reviewed",
                actor_user_id=_user_id(),
                before={"status": inv.get("status")},
                after={"status": inv.get("status")},
                meta={"current_step": wf.get("current_step"), "state": wf.get("state")},
            )

    if (wf.get("state") or "").lower() == "approved":
        now = datetime.utcnow().replace(microsecond=0).isoformat()
        g.db.execute(
            "UPDATE incoming_invoice SET approved_at=?, approved_by=?, updated_at=? WHERE incoming_id=?",
            (now, _user_id(), now, incoming_id),
        )
        g.db.commit()
        _set_status_with_version(store, incoming_id, status="approved", created_by=_user_id())
        if safe_log_invoice_event:
            lg = _app_logger()
            if lg:
                safe_log_invoice_event(
                    logger=lg,
                    invoice_kind="incoming",
                    invoice_id=incoming_id,
                    action="incoming.approved",
                    actor_user_id=_user_id(),
                    before={"status": inv.get("status")},
                    after={"status": "approved", "approved_at": now},
                )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/reject")
@login_required
def reject_incoming(incoming_id: int):
    _ensure_invoice_viewer()
    _ensure_can_act_on_incoming(incoming_id)
    store = IncomingInvoiceStore(g.db)
    current = store.get(incoming_id) or {}
    wf_store = IncomingWorkflowStore(g.db)
    wf_store.reject(incoming_id, actor_user_id=_user_id(), note=None)
    _set_status_with_version(store, incoming_id, status="rejected", created_by=_user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.rejected",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "rejected"},
            )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/archive")
@login_required
def archive_incoming(incoming_id: int):
    _ensure_admin()
    store = IncomingInvoiceStore(g.db)
    current = store.get(incoming_id) or {}
    wf_store = IncomingWorkflowStore(g.db)
    wf_store.archive(incoming_id, actor_user_id=_user_id(), note=None)
    _set_status_with_version(store, incoming_id, status="archived", created_by=_user_id())
    if safe_log_invoice_event:
        lg = _app_logger()
        if lg:
            safe_log_invoice_event(
                logger=lg,
                invoice_kind="incoming",
                invoice_id=incoming_id,
                action="incoming.archived",
                actor_user_id=_user_id(),
                before={"status": current.get("status")},
                after={"status": "archived"},
            )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/workflow/refresh")
@login_required
def refresh_workflow(incoming_id: int):
    _ensure_admin()
    store = IncomingInvoiceStore(g.db)
    inv = store.get(incoming_id)
    if not inv:
        abort(404)

    source_texts: list[str] = []
    source_subject = None
    source_filename = None
    try:
        versions = inv.get("versions") or []
        if versions:
            snap = json.loads((versions[0] or {}).get("snapshot_json") or "{}")
            pdf_meta = snap.get("pdf_meta") or {}
            if isinstance(pdf_meta, dict):
                source_texts.append(str(pdf_meta.get("text_preview") or ""))
            source_subject = snap.get("email_subject") or None
            source_filename = snap.get("original_filename") or snap.get("attachment_filename") or None
    except Exception:
        pass

    IncomingWorkflowStore(g.db).refresh_workflow_from_sources(
        incoming_id,
        source_texts=source_texts,
        source_email_subject=source_subject,
        source_filename=source_filename,
        actor_user_id=_user_id(),
        note="admin_refresh",
    )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))


@incoming_invoices_bp.post("/<int:incoming_id>/workflow/override")
@login_required
def override_workflow(incoming_id: int):
    _ensure_admin()

    def _int_or_none(key: str) -> int | None:
        raw = (request.form.get(key) or "").strip()
        if not raw:
            return None
        try:
            return int(raw)
        except Exception:
            abort(400, f"Invalid {key}")

    project_id = _int_or_none("wf_project_id")
    team_leader_user_id = _int_or_none("wf_team_leader_user_id")
    project_manager_user_id = _int_or_none("wf_project_manager_user_id")
    ceo_user_id = _int_or_none("wf_ceo_user_id")
    assigned_to_user_id = _int_or_none("wf_assigned_to_user_id")
    step_raw = (request.form.get("wf_current_step") or "").strip()
    try:
        current_step = int(step_raw or "1")
    except Exception:
        abort(400, "Invalid wf_current_step")

    IncomingWorkflowStore(g.db).override_workflow(
        incoming_id,
        project_id=project_id,
        team_leader_user_id=team_leader_user_id,
        project_manager_user_id=project_manager_user_id,
        ceo_user_id=ceo_user_id,
        current_step=current_step,
        assigned_to_user_id=assigned_to_user_id,
        actor_user_id=_user_id(),
        note="admin_override",
    )
    return redirect(url_for("incoming_invoices.view_incoming", incoming_id=incoming_id))
