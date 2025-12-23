from __future__ import annotations

from datetime import datetime

from flask import Blueprint, abort, g, redirect, render_template, request, url_for

from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore
from invoices.models.workflow import IncomingWorkflowStore
from scaffold.permissions import user_roles
from utils.auth import login_required


economy_bp = Blueprint("economy", __name__, url_prefix="/settings/economy")


def _ensure_admin():
    if "ADMIN" not in user_roles():
        abort(403)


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


@economy_bp.get("")
@economy_bp.get("/")
@login_required
def economy_settings():
    _ensure_admin()
    store = AccountsStore(g.db)
    accounts_all = store.list_accounts(active_only=False)
    accounts_active = [a for a in accounts_all if int(a.get("is_active") or 0) == 1]
    settings = store.get_settings()
    projects = g.db.execute("SELECT project_id, project FROM project ORDER BY project_id DESC").fetchall()
    projects = [dict(r) for r in projects]
    mappings = store.list_project_mappings()
    cost_category_mappings = CostCategoryAccountMapStore(g.db).list_mappings()

    wf_store = IncomingWorkflowStore(g.db)
    workflow_settings = wf_store.get_settings()
    users = g.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()
    users = [dict(r) for r in users]
    return render_template(
        "views/economy_settings.html",
        accounts=accounts_all,
        accounts_active=accounts_active,
        acct_settings=settings,
        projects=projects,
        mappings=mappings,
        workflow_settings=workflow_settings,
        users=users,
        cost_category_mappings=cost_category_mappings,
    )


@economy_bp.post("/defaults")
@login_required
def economy_defaults():
    _ensure_admin()
    store = AccountsStore(g.db)
    default_main = (request.form.get("default_main_account") or "").strip() or None
    default_misc = (request.form.get("default_misc_account") or "").strip() or None
    store.set_settings(default_main_account=default_main, default_misc_account=default_misc)
    return redirect(url_for("economy.economy_settings"))


@economy_bp.post("/accounts/upsert")
@login_required
def economy_accounts_upsert():
    _ensure_admin()
    store = AccountsStore(g.db)
    acct = (request.form.get("account_number") or "").strip()
    name = (request.form.get("name") or "").strip()
    kind = (request.form.get("kind") or "other").strip() or "other"
    if not acct or not name:
        abort(400, "account_number and name are required")
    store.upsert(account_number=acct, name=name, kind=kind, is_active=1)
    return redirect(url_for("economy.economy_settings"))


@economy_bp.post("/accounts/<account_number>/archive")
@login_required
def economy_account_archive(account_number: str):
    _ensure_admin()
    store = AccountsStore(g.db)
    store.set_active(account_number, is_active=False)
    return redirect(url_for("economy.economy_settings"))


@economy_bp.post("/projects/<int:project_id>/map")
@login_required
def economy_project_map(project_id: int):
    _ensure_admin()
    store = AccountsStore(g.db)
    acct = (request.form.get("account_number") or "").strip() or None
    store.set_project_account(project_id, account_number=acct, updated_by=_user_id())

    # If a project account number is used as a reference in incoming invoices (e.g. "Project: 5004"),
    # we may have workflows where detected_project_id stores that number. When mapping changes, try to
    # auto-attach pending workflows to this project so the correct approvers are assigned.
    try:
        detected_num = int(acct) if acct else None
    except Exception:
        detected_num = None

    if detected_num is not None:
        wf_store = IncomingWorkflowStore(g.db)
        approvers = wf_store.get_project_approvers(project_id) or {}
        team_leader_user_id = approvers.get("team_leader_user_id")
        project_manager_user_id = approvers.get("project_manager_user_id")
        try:
            ceo_user_id = int((wf_store.get_settings() or {}).get("incoming_ceo_user_id") or "")  # type: ignore[arg-type]
        except Exception:
            ceo_user_id = None

        now = datetime.utcnow().replace(microsecond=0).isoformat()
        g.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET project_id=?,
                   team_leader_user_id=?,
                   project_manager_user_id=?,
                   ceo_user_id=?,
                   assigned_to_user_id=CASE
                     WHEN state='pending' AND current_step=1 THEN ?
                     WHEN state='pending' AND current_step=2 THEN ?
                     WHEN state='pending' AND current_step=3 THEN ?
                     ELSE assigned_to_user_id
                   END,
                   updated_at=?
             WHERE project_id IS NULL
               AND state='pending'
               AND detected_project_id=?
            """,
            (
                int(project_id),
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                now,
                int(detected_num),
            ),
        )
        g.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            SELECT w.incoming_id, w.current_step, 'project_account_mapped', ?, ?, ?
              FROM incoming_invoice_workflow w
             WHERE w.project_id=?
               AND w.state='pending'
               AND w.detected_project_id=?
            """,
            (_user_id(), f"account_number={acct}", now, int(project_id), int(detected_num)),
        )
        g.db.commit()

    return redirect(url_for("economy.economy_settings"))


@economy_bp.post("/cost-categories/<int:cost_category_id>/map")
@login_required
def economy_cost_category_map(cost_category_id: int):
    _ensure_admin()
    acct = (request.form.get("account_number") or "").strip() or None
    CostCategoryAccountMapStore(g.db).set_mapping(cost_category_id, account_number=acct, updated_by=_user_id())
    return redirect(url_for("economy.economy_settings"))


@economy_bp.post("/incoming-workflow")
@login_required
def economy_incoming_workflow_settings():
    _ensure_admin()
    wf_store = IncomingWorkflowStore(g.db)

    regex = (request.form.get("incoming_project_id_regex") or "").strip() or None
    ceo_raw = (request.form.get("incoming_ceo_user_id") or "").strip()
    ceo_user_id = None
    if ceo_raw:
        try:
            ceo_user_id = int(ceo_raw)
        except Exception:
            abort(400, "Invalid CEO user id")

    wf_store.set_settings(incoming_project_id_regex=regex, incoming_ceo_user_id=ceo_user_id)
    wf_store.apply_ceo_to_pending_workflows(ceo_user_id, actor_user_id=_user_id())
    return redirect(url_for("economy.economy_settings"))
