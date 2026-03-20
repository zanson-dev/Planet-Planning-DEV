from functools import wraps
from flask import abort, session, g
from utils.auth import login_required
from services.permissions_service import PermissionsService


def enforce_permission(permission_name):
    user = session.get("user") or {}
    user_id = user.get("user_id") or user.get("id")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        user_id = None
    service = PermissionsService(getattr(g, "db", None))
    if not service.has_permissions([permission_name], user_id=user_id, roles=session.get("roles")):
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
