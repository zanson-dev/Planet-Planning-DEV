from flask import Blueprint, render_template, request, redirect, session, g, current_app
from services.auth_service import AuthService

try:
    from logging_system.services.sanitizer import stable_hash
except Exception:  # pragma: no cover
    stable_hash = None  # type: ignore[assignment]

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

def svc():
    return AuthService(g.db)


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _hash_username(username: str | None) -> str | None:
    if not username or not stable_hash:
        return None
    try:
        salt = current_app.config.get("LOG_HASH_SALT") or "dev"
    except Exception:
        salt = "dev"
    return stable_hash(username, salt=salt)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        user = svc().login(request.form["username"], request.form["password"])
        if user:
            session["user"] = user
            session["roles"] = user.get("roles", ["USER"])
            lg = _app_logger()
            if lg:
                lg.log_event(
                    event_type="auth.login_success",
                    level="info",
                    actor_user_id=user.get("user_id") or user.get("id"),
                    request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                    route=request.path,
                    method=request.method,
                    status_code=200,
                    duration_ms=None,
                    ip=request.remote_addr,
                    user_agent=request.headers.get("User-Agent"),
                    message=None,
                    payload={"username_hash": _hash_username(username)},
                )
            return redirect("/project")
        lg = _app_logger()
        if lg:
            lg.log_event(
                event_type="auth.login_failed",
                level="warning",
                actor_user_id=None,
                request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                route=request.path,
                method=request.method,
                status_code=401,
                duration_ms=None,
                ip=request.remote_addr,
                user_agent=request.headers.get("User-Agent"),
                message="invalid_credentials",
                payload={"username_hash": _hash_username(username)},
            )
        return render_template("auth/login.html", error="Fel användare eller lösenord")

    return render_template("auth/login.html")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            role_id = request.form.get("role_id")
            svc().register(
                request.form["username"],
                request.form["password"],
                request.form["email_address"],
                int(role_id) if role_id else None,
            )
        except ValueError as e:
            return render_template("auth/register.html", error=str(e))

        return redirect("/auth/login")

    return render_template("auth/register.html")


@auth_bp.route("/logout")
def logout():
    lg = _app_logger()
    if lg:
        uid = None
        try:
            user = session.get("user") or {}
            uid = user.get("user_id") or user.get("id")
        except Exception:
            uid = None
        lg.log_event(
            event_type="auth.logout",
            level="info",
            actor_user_id=uid,
            request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            route=request.path,
            method=request.method,
            status_code=200,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message=None,
            payload=None,
        )
    session.clear()
    return redirect("/auth/login")
