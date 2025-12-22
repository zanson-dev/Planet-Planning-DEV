from flask import Blueprint, render_template, g, session, redirect, url_for, request

from utils.auth import login_required
from dao.display_routes_dao import DisplayRoutesDAO
from services.dashboards_service import DashboardsService
from services.permissions_service import PermissionsService
from services.widgets_service import WidgetsService


dashboards_bp = Blueprint("dashboards", __name__, url_prefix="/dashboards")


def _user_id():
    user = session.get("user") or {}
    uid = user.get("user_id") or user.get("id")
    try:
        return int(uid)
    except (TypeError, ValueError):
        return None


@dashboards_bp.route("")
@dashboards_bp.route("/")
@login_required
def dashboards_list():
    user_id = _user_id()
    if not user_id:
        return redirect(url_for("auth.login"))
    roles = PermissionsService(g.db).roles()
    svc = DashboardsService(g.db)
    dashboards = svc.list_dashboards(user_id, roles, include_archived=False)
    return render_template(
        "dashboards/dashboards_list.html",
        dashboards=dashboards,
        roles=list(roles),
    )


@dashboards_bp.route("/<int:dashboard_id>")
@login_required
def dashboard_view(dashboard_id):
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = perms.roles()
    if not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
        return redirect(url_for("dashboards.dashboards_list"))
    can_edit = perms.can_edit(dashboard_id, user_id=user_id, roles=roles)
    dashboard = DashboardsService(g.db).get_dashboard(dashboard_id)
    if not dashboard:
        return redirect(url_for("dashboards.dashboards_list"))
    widgets = WidgetsService(g.db).list_widgets(dashboard_id, include_hidden=False)
    return render_template(
        "dashboards/dashboard_view.html",
        dashboard=dashboard,
        widgets=widgets,
        can_edit=can_edit,
        roles=list(roles),
    )


@dashboards_bp.route("/<int:dashboard_id>/edit")
@login_required
def dashboard_builder(dashboard_id):
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = perms.roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return redirect(url_for("dashboards.dashboard_view", dashboard_id=dashboard_id))
    can_share = perms.can_share(dashboard_id, user_id=user_id, roles=roles)
    is_admin = perms.is_admin(roles)
    svc = DashboardsService(g.db)
    dashboard = svc.get_dashboard(dashboard_id)
    if not dashboard:
        return redirect(url_for("dashboards.dashboards_list"))
    widgets = WidgetsService(g.db).list_widgets(dashboard_id, include_hidden=True)
    registry = WidgetsService(g.db).registry_payload()
    display_routes = [
        dict(r)
        for r in DisplayRoutesDAO(g.db).list_all()
        if int(r["dashboard_id"]) == int(dashboard_id)
    ]
    return render_template(
        "dashboards/dashboard_builder.html",
        dashboard=dashboard,
        widgets=widgets,
        registry=registry,
        display_routes=display_routes,
        can_share=can_share,
        is_admin=is_admin,
        roles=list(roles),
    )
