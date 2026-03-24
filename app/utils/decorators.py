from functools import wraps
from flask import abort, current_app, g, request, session
from utils.auth import login_required
from services.permissions_service import PermissionsService


<<<<<<< Updated upstream
def _actor_user_id():
    user = session.get("user") or {}
    raw = user.get("user_id") or user.get("id")
    try:
        return int(raw) if raw is not None else None
    except (TypeError, ValueError):
        return None


def _log_authorization_denied(message: str, payload: dict | None = None, *, status_code: int = 403) -> None:
    logger = current_app.extensions.get("app_logger")
    if not logger:
        return
    logger.log_event(
        event_type="security.authorization_denied",
        level="warning",
        actor_user_id=_actor_user_id(),
        request_id=None,
        route=request.path,
        method=request.method,
        status_code=status_code,
        duration_ms=None,
        ip=request.remote_addr,
        user_agent=request.headers.get("User-Agent"),
        message=message,
        payload=payload or {"roles": list(session.get("roles") or [])},
    )


def log_role_denied(*, required_roles: list[str], gate: str) -> None:
    _log_authorization_denied(
        "role_denied",
        {"required_roles": required_roles, "gate": gate, "roles": list(session.get("roles") or [])},
    )


def log_scope_denied(*, gate: str, resource: str, resource_id: int | None = None) -> None:
    _log_authorization_denied(
        "resource_scope_denied",
        {
            "gate": gate,
            "resource": resource,
            "resource_id": resource_id,
            "roles": list(session.get("roles") or []),
        },
    )


=======
>>>>>>> Stashed changes
def enforce_permission(permission_name):
    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        user_id = None
    service = PermissionsService(getattr(g, "db", None))
    if not service.has_permissions([permission_name], user_id=user_id, roles=session.get("roles")):
<<<<<<< Updated upstream
        _log_authorization_denied(
            "permission_denied",
            {"permission": permission_name, "roles": list(session.get("roles") or [])},
        )
=======
>>>>>>> Stashed changes
        abort(403)


def require_permission(permission_name):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            enforce_permission(permission_name)
            return fn(*args, **kwargs)
        return wrapper
    return decorator
