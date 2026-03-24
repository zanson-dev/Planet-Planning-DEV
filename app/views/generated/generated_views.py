<<<<<<< Updated upstream
from flask import current_app, jsonify, request, session
=======
from flask import jsonify, session
>>>>>>> Stashed changes
from scaffold.permissions import user_roles
from views.generated.core_views import (
    CORE_GENERATED_BLUEPRINTS,
    svc_cache,
)
from views.generated.domain_views import DOMAIN_GENERATED_BLUEPRINTS
from views.generated.meta_views import (
    META_GENERATED_BLUEPRINTS,
)
GENERATED_BLUEPRINTS = CORE_GENERATED_BLUEPRINTS + META_GENERATED_BLUEPRINTS + DOMAIN_GENERATED_BLUEPRINTS


<<<<<<< Updated upstream
def _log_generated_gate(status_code: int, error: str) -> None:
    logger = current_app.extensions.get("app_logger")
    if not logger:
        return
    user = session.get("user") or {}
    raw = user.get("user_id") or user.get("id")
    try:
        actor_user_id = int(raw) if raw is not None else None
    except (TypeError, ValueError):
        actor_user_id = None
    logger.log_event(
        event_type="security.authorization_denied",
        level="warning",
        actor_user_id=actor_user_id,
        request_id=None,
        route=request.path,
        method=request.method,
        status_code=status_code,
        duration_ms=None,
        ip=request.remote_addr,
        user_agent=request.headers.get("User-Agent"),
        message=error,
        payload={"roles": list(session.get("roles") or [])},
    )


def _protect_generated_api():
    if not session.get("user"):
        _log_generated_gate(401, "authentication_required")
        return jsonify({"error": "authentication_required"}), 401
    if "ADMIN" not in user_roles():
        _log_generated_gate(403, "forbidden")
=======
def _protect_generated_api():
    if not session.get("user"):
        return jsonify({"error": "authentication_required"}), 401
    if "ADMIN" not in user_roles():
>>>>>>> Stashed changes
        return jsonify({"error": "forbidden"}), 403
    return None


for _bp in GENERATED_BLUEPRINTS:
    _bp.before_request(_protect_generated_api)
