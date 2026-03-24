from functools import wraps

from flask import current_app, redirect, request, session, url_for


def _log_authentication_required() -> None:
    logger = current_app.extensions.get("app_logger")
    if not logger:
        return
    logger.log_event(
        event_type="security.authentication_required",
        level="warning",
        actor_user_id=None,
        request_id=None,
        route=request.path,
        method=request.method,
        status_code=302,
        duration_ms=None,
        ip=request.remote_addr,
        user_agent=request.headers.get("User-Agent"),
        message="login_required_redirect",
        payload={"redirect_to": url_for("auth.login")},
    )


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            _log_authentication_required()
            return redirect(url_for("auth.login"))
        return fn(*args, **kwargs)

    return wrapper
