from __future__ import annotations

<<<<<<< Updated upstream
from flask import Blueprint, abort, g, redirect, render_template, request, url_for

=======
from datetime import UTC, datetime

from flask import Blueprint, abort, g, redirect, render_template, request, url_for

from services.economy_mutation_service import EconomyMutationService
from services.economy_query_service import EconomyQueryService
>>>>>>> Stashed changes
from scaffold.permissions import user_roles
from services.economy_mutation_service import EconomyMutationService
from services.economy_query_service import EconomyQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
<<<<<<< Updated upstream
from utils.decorators import log_role_denied
=======
>>>>>>> Stashed changes


economy_bp = Blueprint("economy", __name__, url_prefix="/settings/economy")

_ECONOMY_TABS = {"general", "accounts", "pricing", "project_mapping", "workflow"}


def _ensure_admin():
    if "ADMIN" not in user_roles():
        log_role_denied(required_roles=["ADMIN"], gate="economy.admin")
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


def _active_tab(default: str = "general") -> str:
    tab = (request.args.get("tab") or "").strip().lower()
    if tab in _ECONOMY_TABS:
        return tab
    return default


def _query_service() -> EconomyQueryService:
    return EconomyQueryService(g.db)


def _mutation_service() -> EconomyMutationService:
    return EconomyMutationService(g.db, actor_user_id=_user_id())


@economy_bp.get("")
@economy_bp.get("/")
@login_required
def economy_settings():
    _ensure_admin()
    active_tab = _active_tab()
    bundle = _query_service().get_economy_settings_bundle(active_tab=active_tab)
    if active_tab == "pricing":
        return render_template(
            "views/economy_pricing.html",
            active_tab=bundle["active_tab"],
            role_pricing=bundle["role_pricing"],
        )

    return render_template(
        "views/economy_settings.html",
        active_tab=bundle["active_tab"],
        accounts=bundle["accounts"],
        accounts_active=bundle["accounts_active"],
        acct_settings=bundle["acct_settings"],
        projects=bundle["projects"],
        mappings=bundle["mappings"],
        workflow_settings=bundle["workflow_settings"],
        users=bundle["users"],
        cost_category_mappings=bundle["cost_category_mappings"],
    )


@economy_bp.post("/defaults")
@login_required
def economy_defaults():
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    default_main = (request.form.get("default_main_account") or "").strip() or None
    default_misc = (request.form.get("default_misc_account") or "").strip() or None
    _mutation_service().set_defaults(default_main=default_main, default_misc=default_misc)
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))


@economy_bp.post("/accounts/upsert")
@login_required
def economy_accounts_upsert():
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    acct = (request.form.get("account_number") or "").strip()
    name = (request.form.get("name") or "").strip()
    kind = (request.form.get("kind") or "other").strip() or "other"
    if not acct or not name:
        abort(400, "account_number and name are required")
    _mutation_service().upsert_account(account_number=acct, name=name, kind=kind)
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))


@economy_bp.post("/accounts/<account_number>/archive")
@login_required
def economy_account_archive(account_number: str):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().archive_account(account_number)
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))


@economy_bp.post("/projects/<int:project_id>/map")
@login_required
def economy_project_map(project_id: int):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    acct = (request.form.get("account_number") or "").strip() or None
    _mutation_service().set_project_account_mapping(project_id, account_number=acct)
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))


@economy_bp.post("/cost-categories/<int:cost_category_id>/map")
@login_required
def economy_cost_category_map(cost_category_id: int):
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    acct = (request.form.get("account_number") or "").strip() or None
    _mutation_service().set_cost_category_mapping(cost_category_id, account_number=acct)
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))


@economy_bp.post("/pricing/hourly")
@login_required
def economy_pricing_hourly():
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    _mutation_service().save_role_pricing(request.form)
    return redirect(url_for("economy.economy_settings", tab="pricing"))


@economy_bp.post("/incoming-workflow")
@login_required
def economy_incoming_workflow_settings():
    _ensure_admin()
    if not validate_csrf():
        abort(400, "invalid csrf token")
    regex = (request.form.get("incoming_project_id_regex") or "").strip() or None
    ceo_raw = (request.form.get("incoming_ceo_user_id") or "").strip()
    ceo_user_id = None
    if ceo_raw:
        try:
            ceo_user_id = int(ceo_raw)
        except Exception:
            abort(400, "Invalid CEO user id")

    _mutation_service().save_incoming_workflow_settings(
        incoming_project_id_regex=regex,
        incoming_ceo_user_id=ceo_user_id,
    )
    return redirect(url_for("economy.economy_settings", tab=_active_tab()))
