import hashlib

from flask import Blueprint, render_template, g, request, session, abort

from dao.display_routes_dao import DisplayRoutesDAO
from services.dashboards_service import DashboardsService
from services.permissions_service import PermissionsService
from services.widgets_service import WidgetsService
from utils.csrf import validate_csrf


display_bp = Blueprint("display_routes", __name__)


def _hash_pin(pin):
    if not pin:
        return None
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


@display_bp.route("/display/<string:route_slug>", methods=["GET", "POST"])
def dashboard_display(route_slug):
    dao = DisplayRoutesDAO(g.db)
    display = dao.get_by_slug(route_slug)
    if not display:
        abort(404)
    display = dict(display)
    dashboard_id = display["dashboard_id"]
    perms = PermissionsService(g.db)
    user_id = perms.user_id()
    roles = perms.roles()

    if user_id and not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
        abort(403)

    pin_required = bool(display.get("requires_pin"))
    pin_ok = not pin_required
    pin_error = False
    if pin_required and not user_id:
        session_key = f"display_pin_ok:{route_slug}"
        if session.get(session_key):
            pin_ok = True
        else:
            if request.method == "POST" and not validate_csrf():
                abort(400, "invalid csrf token")
            provided = (request.form.get("pin") or request.args.get("pin") or "").strip()
            if provided:
                pin_ok = _hash_pin(provided) == display.get("pin_hash")
                if pin_ok:
                    session[session_key] = True
                else:
                    pin_error = True

    if pin_required and not pin_ok and not user_id:
        return render_template(
            "dashboards/dashboard_display.html",
            dashboard=None,
            widgets=[],
            display_route=display,
            pin_required=True,
            pin_error=pin_error,
        )

    session[f"display_pin_ok:{route_slug}"] = True

    dashboard = DashboardsService(g.db).get_dashboard(dashboard_id)
    widgets = WidgetsService(g.db).list_widgets(dashboard_id, include_hidden=False)
    return render_template(
        "dashboards/dashboard_display.html",
        dashboard=dashboard,
        widgets=widgets,
        display_route=display,
        pin_required=False,
        pin_error=False,
    )
