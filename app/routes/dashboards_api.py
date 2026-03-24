import hashlib
import re

from flask import Blueprint, jsonify, request, g, session, current_app

from utils.auth import login_required
from utils.csrf import validate_csrf
<<<<<<< Updated upstream
from utils.request_throttle import consume_request_throttle
=======
>>>>>>> Stashed changes
from dao.display_routes_dao import DisplayRoutesDAO
from services.dashboards_service import DashboardsService
from services.permissions_service import PermissionsService
from services.widgets_service import WidgetsService

try:
    from logging_system.services.audit_service import safe_log_mutation
except Exception:  # pragma: no cover
    safe_log_mutation = None  # type: ignore[assignment]


dashboards_api_bp = Blueprint("dashboards_api", __name__, url_prefix="/api")


def _user_id():
    user = session.get("user") or {}
    uid = user.get("user_id") or user.get("id")
    try:
        return int(uid)
    except (TypeError, ValueError):
        return None


def _roles():
    return PermissionsService(g.db).roles()


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _hash_pin(pin):
    if not pin:
        return None
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


def _validate_data_source(key, roles):
    if not key:
        return True
    key = str(key)
    if not key.startswith(("metrics.", "db.", "logs.", "custom.")):
        return False
    if key.startswith("custom.") and "ADMIN" not in roles:
        raise PermissionError("custom sources require admin")
    return True


def _slugify(text):
    base = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return base or "display"


def _csrf_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


<<<<<<< Updated upstream
def _throttle_error(bucket: str):
    user = session.get("user") or {}
    actor = str(user.get("username") or user.get("user_id") or "anonymous")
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
    response = jsonify({"status": "error", "message": "rate limit exceeded"})
    response.status_code = 429
    response.headers["Retry-After"] = str(outcome["retry_after"])
    return response


=======
>>>>>>> Stashed changes
@dashboards_api_bp.get("/dashboards")
@login_required
def list_dashboards():
    user_id = _user_id()
    if not user_id:
        return jsonify({"status": "error", "message": "invalid user"}), 400
    include_archived = request.args.get("include_archived") == "1"
    svc = DashboardsService(g.db)
    dashboards = svc.list_dashboards(user_id, _roles(), include_archived=include_archived)
    return jsonify({"status": "success", "dashboards": dashboards})


@dashboards_api_bp.post("/dashboards")
@login_required
def create_dashboard():
<<<<<<< Updated upstream
    throttled = _throttle_error("dashboards.create")
    if throttled:
        return throttled
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        return _csrf_error()
    user_id = _user_id()
    if not user_id:
        return jsonify({"status": "error", "message": "invalid user"}), 400
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    svc = DashboardsService(g.db)
    try:
        dashboard = svc.create_dashboard(user_id, payload)
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="dashboard",
                entity_id=dashboard.get("dashboard_id"),
                action="dashboard.created",
                actor_user_id=user_id,
                before=None,
                after={"name": dashboard.get("name")},
                meta=None,
            )
    return jsonify({"status": "success", "dashboard": dashboard})


@dashboards_api_bp.get("/dashboards/<int:dashboard_id>")
@login_required
def get_dashboard(dashboard_id):
    svc = DashboardsService(g.db)
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    dashboard = svc.get_dashboard(dashboard_id)
    if not dashboard:
        return jsonify({"status": "error", "message": "not found"}), 404
    widgets = WidgetsService(g.db).list_widgets(dashboard_id, include_hidden=True)
    return jsonify({"status": "success", "dashboard": dashboard, "widgets": widgets})


@dashboards_api_bp.patch("/dashboards/<int:dashboard_id>")
@login_required
def update_dashboard(dashboard_id):
    if not validate_csrf():
        return _csrf_error()
    svc = DashboardsService(g.db)
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    dashboard = svc.update_dashboard(dashboard_id, patch, user_id)
    if not dashboard:
        return jsonify({"status": "error", "message": "not found"}), 404
    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="dashboard",
                entity_id=dashboard_id,
                action="dashboard.updated",
                actor_user_id=user_id,
                before=None,
                after=patch,
                meta=None,
            )
    return jsonify({"status": "success", "dashboard": dashboard})


@dashboards_api_bp.delete("/dashboards/<int:dashboard_id>")
@login_required
def delete_dashboard(dashboard_id):
    if not validate_csrf():
        return _csrf_error()
    svc = DashboardsService(g.db)
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    hard = request.args.get("hard") == "1" and perms.is_admin(roles)
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    if not svc.get_dashboard(dashboard_id):
        return jsonify({"status": "error", "message": "not found"}), 404
    if hard:
        svc.delete_dashboard(dashboard_id, user_id)
    else:
        svc.archive_dashboard(dashboard_id, user_id, archived=True)
    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="dashboard",
                entity_id=dashboard_id,
                action="dashboard.deleted" if hard else "dashboard.archived",
                actor_user_id=user_id,
                before=None,
                after=None,
                meta=None,
            )
    return jsonify({"status": "success", "deleted_id": dashboard_id, "hard": hard})


@dashboards_api_bp.post("/dashboards/<int:dashboard_id>/duplicate")
@login_required
def duplicate_dashboard(dashboard_id):
<<<<<<< Updated upstream
    throttled = _throttle_error("dashboards.duplicate")
    if throttled:
        return throttled
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        return _csrf_error()
    svc = DashboardsService(g.db)
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    dashboard = svc.duplicate_dashboard(dashboard_id, user_id)
    return jsonify({"status": "success", "dashboard": dashboard})


@dashboards_api_bp.post("/dashboards/<int:dashboard_id>/import")
@login_required
def import_dashboard(dashboard_id):
<<<<<<< Updated upstream
    throttled = _throttle_error("dashboards.import")
    if throttled:
        return throttled
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        return _csrf_error()
    svc = DashboardsService(g.db)
    perms = PermissionsService(g.db)
    roles = _roles()
    user_id = _user_id()
    if not perms.is_admin(roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    widgets = payload.get("widgets") or []
    if not isinstance(widgets, list):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    g.db.execute("DELETE FROM dashboard_widgets WHERE dashboard_id=?", (int(dashboard_id),))
    g.db.commit()
    ws = WidgetsService(g.db)
    for widget in widgets:
        try:
            ws.create_widget(dashboard_id, widget)
        except Exception:
            continue
    svc.audit(
        entity_type="DASHBOARD",
        entity_id=dashboard_id,
        action="IMPORT",
        actor_user_id=user_id or 0,
        before=None,
        after={"count": len(widgets)},
    )
    return jsonify({"status": "success", "imported": len(widgets)})


@dashboards_api_bp.get("/dashboards/<int:dashboard_id>/widgets")
@login_required
def list_widgets(dashboard_id):
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    widgets = WidgetsService(g.db).list_widgets(dashboard_id, include_hidden=True)
    return jsonify({"status": "success", "widgets": widgets})


@dashboards_api_bp.post("/dashboards/<int:dashboard_id>/widgets")
@login_required
def create_widget(dashboard_id):
<<<<<<< Updated upstream
    throttled = _throttle_error("dashboards.widgets.create")
    if throttled:
        return throttled
=======
>>>>>>> Stashed changes
    if not validate_csrf():
        return _csrf_error()
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    try:
        if not _validate_data_source(payload.get("data_source_key"), roles):
            return jsonify({"status": "error", "message": "invalid data source"}), 400
    except PermissionError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 403
    ws = WidgetsService(g.db)
    try:
        widget = ws.create_widget(dashboard_id, payload)
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    DashboardsService(g.db).audit(
        entity_type="WIDGET",
        entity_id=widget.get("widget_id"),
        action="CREATE",
        actor_user_id=user_id or 0,
        before=None,
        after={"dashboard_id": dashboard_id, "widget_type": widget.get("widget_type")},
    )
    return jsonify({"status": "success", "widget": widget})


@dashboards_api_bp.patch("/widgets/<int:widget_id>")
@login_required
def update_widget(widget_id):
    if not validate_csrf():
        return _csrf_error()
    ws = WidgetsService(g.db)
    widget = ws.get_widget(widget_id)
    if not widget:
        return jsonify({"status": "error", "message": "not found"}), 404
    dashboard_id = widget.get("dashboard_id")
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    try:
        if "data_source_key" in patch and not _validate_data_source(patch.get("data_source_key"), roles):
            return jsonify({"status": "error", "message": "invalid data source"}), 400
    except PermissionError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 403
    updated = ws.update_widget(widget_id, patch)
    DashboardsService(g.db).audit(
        entity_type="WIDGET",
        entity_id=widget_id,
        action="UPDATE",
        actor_user_id=user_id or 0,
        before=None,
        after=patch,
    )
    return jsonify({"status": "success", "widget": updated})


@dashboards_api_bp.delete("/widgets/<int:widget_id>")
@login_required
def delete_widget(widget_id):
    if not validate_csrf():
        return _csrf_error()
    ws = WidgetsService(g.db)
    widget = ws.get_widget(widget_id)
    if not widget:
        return jsonify({"status": "error", "message": "not found"}), 404
    dashboard_id = widget.get("dashboard_id")
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    ws.delete_widget(widget_id)
    DashboardsService(g.db).audit(
        entity_type="WIDGET",
        entity_id=widget_id,
        action="DELETE",
        actor_user_id=user_id or 0,
        before={"dashboard_id": dashboard_id},
        after=None,
    )
    return jsonify({"status": "success", "deleted_id": widget_id})


@dashboards_api_bp.post("/dashboards/<int:dashboard_id>/widgets/reorder")
@login_required
def reorder_widgets(dashboard_id):
    if not validate_csrf():
        return _csrf_error()
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    positions = payload.get("positions") or []
    if not isinstance(positions, list):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    WidgetsService(g.db).reorder_widgets(dashboard_id, positions)
    DashboardsService(g.db).audit(
        entity_type="WIDGET",
        entity_id=dashboard_id,
        action="REORDER",
        actor_user_id=user_id or 0,
        before=None,
        after={"count": len(positions)},
    )
    return jsonify({"status": "success"})


@dashboards_api_bp.post("/widgets/<int:widget_id>/duplicate")
@login_required
def duplicate_widget(widget_id):
    if not validate_csrf():
        return _csrf_error()
    ws = WidgetsService(g.db)
    widget = ws.get_widget(widget_id)
    if not widget:
        return jsonify({"status": "error", "message": "not found"}), 404
    dashboard_id = widget.get("dashboard_id")
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_edit(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    clone = ws.duplicate_widget(widget_id)
    return jsonify({"status": "success", "widget": clone})


@dashboards_api_bp.post("/widgets/data")
def widget_data():
    payload = request.get_json(silent=True) or {}
    widget_id = payload.get("widget_id")
    dashboard_id = payload.get("dashboard_id")
    display_slug = payload.get("display_slug")
    if not widget_id or not dashboard_id:
        return jsonify({"status": "error", "message": "missing ids"}), 400
    user_id = _user_id()
    roles = _roles() if user_id else set()
    perms = PermissionsService(g.db)
    if not user_id:
        if not display_slug:
            return jsonify({"status": "error", "message": "forbidden"}), 403
        display = DisplayRoutesDAO(g.db).get_by_slug(display_slug)
        if not display or int(display["dashboard_id"]) != int(dashboard_id):
            return jsonify({"status": "error", "message": "forbidden"}), 403
        if not session.get(f"display_pin_ok:{display_slug}"):
            return jsonify({"status": "error", "message": "forbidden"}), 403
    else:
        if not perms.can_view(dashboard_id, user_id=user_id, roles=roles):
            return jsonify({"status": "error", "message": "forbidden"}), 403
    ws = WidgetsService(g.db)
    try:
        data = ws.resolve_widget_data(widget_id, dashboard_id, user_id, roles, payload.get("context") or {})
    except PermissionError:
        return jsonify({"status": "error", "message": "forbidden"}), 403
    except Exception as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify({"status": "success", "data": data.get("data"), "meta": data.get("meta"), "generated_at": data.get("generated_at")})


@dashboards_api_bp.get("/display-routes")
@login_required
def list_display_routes():
    dao = DisplayRoutesDAO(g.db)
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    routes = []
    for row in dao.list_all():
        dash_id = row["dashboard_id"]
        if perms.can_view(dash_id, user_id=user_id, roles=roles):
            routes.append(dict(row))
    return jsonify({"status": "success", "display_routes": routes})


@dashboards_api_bp.post("/display-routes")
@login_required
def create_display_route():
    if not validate_csrf():
        return _csrf_error()
    payload = request.get_json(silent=True) or {}
    dashboard_id = payload.get("dashboard_id")
    if not dashboard_id:
        return jsonify({"status": "error", "message": "missing dashboard"}), 400
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    base_slug = _slugify(payload.get("route_slug") or payload.get("title") or "display")
    slug = base_slug
    dao = DisplayRoutesDAO(g.db)
    counter = 2
    while dao.get_by_slug(slug):
        slug = f"{base_slug}-{counter}"
        counter += 1
    title = payload.get("title") or "Display"
    description = payload.get("description") or ""
    pin = (payload.get("pin") or "").strip()
    requires_pin = bool(payload.get("requires_pin") and pin)
    pin_hash = _hash_pin(pin) if requires_pin else None
    display_id = dao.create(
        dashboard_id=dashboard_id,
        route_slug=slug,
        title=title,
        description=description,
        requires_pin=requires_pin,
        pin_hash=pin_hash,
        created_by_user_id=user_id or 0,
    )
    DashboardsService(g.db).audit(
        entity_type="DISPLAY_ROUTE",
        entity_id=display_id,
        action="CREATE",
        actor_user_id=user_id or 0,
        before=None,
        after={"route_slug": slug, "dashboard_id": dashboard_id},
    )
    return jsonify({"status": "success", "display_route": dict(dao.get(display_id))})


@dashboards_api_bp.patch("/display-routes/<int:display_id>")
@login_required
def update_display_route(display_id):
    if not validate_csrf():
        return _csrf_error()
    dao = DisplayRoutesDAO(g.db)
    route = dao.get(display_id)
    if not route:
        return jsonify({"status": "error", "message": "not found"}), 404
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(route["dashboard_id"], user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"status": "error", "message": "invalid payload"}), 400
    fields = {}
    if "title" in patch:
        fields["title"] = patch.get("title") or route["title"]
    if "description" in patch:
        fields["description"] = patch.get("description") or ""
    if "route_slug" in patch:
        desired = _slugify(patch.get("route_slug"))
        existing = dao.get_by_slug(desired)
        if existing and int(existing["display_id"]) != int(display_id):
            return jsonify({"status": "error", "message": "slug already exists"}), 400
        fields["route_slug"] = desired
    if "requires_pin" in patch:
        pin = (patch.get("pin") or "").strip()
        fields["requires_pin"] = 1 if patch.get("requires_pin") and pin else 0
        fields["pin_hash"] = _hash_pin(pin) if fields["requires_pin"] else None
    dao.update_fields(display_id, **fields)
    DashboardsService(g.db).audit(
        entity_type="DISPLAY_ROUTE",
        entity_id=display_id,
        action="UPDATE",
        actor_user_id=user_id or 0,
        before=None,
        after=fields,
    )
    return jsonify({"status": "success", "display_route": dict(dao.get(display_id))})


@dashboards_api_bp.delete("/display-routes/<int:display_id>")
@login_required
def delete_display_route(display_id):
    if not validate_csrf():
        return _csrf_error()
    dao = DisplayRoutesDAO(g.db)
    route = dao.get(display_id)
    if not route:
        return jsonify({"status": "error", "message": "not found"}), 404
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(route["dashboard_id"], user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    dao.delete(display_id)
    DashboardsService(g.db).audit(
        entity_type="DISPLAY_ROUTE",
        entity_id=display_id,
        action="DELETE",
        actor_user_id=user_id or 0,
        before={"dashboard_id": route["dashboard_id"]},
        after=None,
    )
    return jsonify({"status": "success", "deleted_id": display_id})


@dashboards_api_bp.get("/dashboards/<int:dashboard_id>/permissions")
@login_required
def list_permissions(dashboard_id):
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    return jsonify({"status": "success", "permissions": perms.list_permissions(dashboard_id)})


@dashboards_api_bp.post("/dashboards/<int:dashboard_id>/permissions")
@login_required
def add_permission(dashboard_id):
    if not validate_csrf():
        return _csrf_error()
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    payload = request.get_json(silent=True) or {}
    subject_type = payload.get("subject_type") or "USER"
    subject_type = str(subject_type).upper()
    if subject_type not in {"USER", "ROLE", "TEAM"}:
        return jsonify({"status": "error", "message": "invalid subject type"}), 400
    subject_id = payload.get("subject_id")
    if subject_id is None:
        return jsonify({"status": "error", "message": "missing subject"}), 400
    try:
        subject_id = int(subject_id)
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "invalid subject"}), 400
    perms.add_permission(
        dashboard_id,
        subject_type,
        subject_id,
        payload.get("can_view", True),
        payload.get("can_edit", False),
        payload.get("can_share", False),
    )
    return jsonify({"status": "success"})


@dashboards_api_bp.delete("/dashboards/<int:dashboard_id>/permissions/<int:perm_id>")
@login_required
def delete_permission(dashboard_id, perm_id):
    if not validate_csrf():
        return _csrf_error()
    perms = PermissionsService(g.db)
    user_id = _user_id()
    roles = _roles()
    if not perms.can_share(dashboard_id, user_id=user_id, roles=roles):
        return jsonify({"status": "error", "message": "forbidden"}), 403
    perms.delete_permission(perm_id)
    return jsonify({"status": "success"})
