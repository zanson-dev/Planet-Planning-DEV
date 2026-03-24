from flask import Blueprint, render_template, request, redirect, session, g, current_app
<<<<<<< Updated upstream
from services.user_service import UserService
=======
from services.auth_service import AuthService
>>>>>>> Stashed changes
from services.auth_mutation_service import AuthMutationService
from services.auth_query_service import AuthQueryService
from utils.csrf import get_csrf_token, validate_csrf

try:
    from logging_system.services.sanitizer import stable_hash
except Exception:  # pragma: no cover
    stable_hash = None  # type: ignore[assignment]

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
AuthService = UserService

def svc():
    return UserService(g.db)


def _query_service():
    return AuthQueryService(g.db)


def _mutation_service():
    return AuthMutationService(
        g.db,
        app=current_app,
        auth_service_cls=AuthService,
        logger=_app_logger(),
        username_hasher=_hash_username,
    )


def _query_service():
    return AuthQueryService(g.db)


def _mutation_service():
    return AuthMutationService(
        g.db,
        app=current_app,
        auth_service_cls=AuthService,
        logger=_app_logger(),
        username_hasher=_hash_username,
    )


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


def _log_auth_csrf_rejected(flow: str) -> None:
    logger = _app_logger()
    if not logger:
        return
    logger.log_event(
        event_type="security.csrf_rejected",
        level="warning",
        actor_user_id=None,
        request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
        route=request.path,
        method=request.method,
        status_code=400,
        duration_ms=None,
        ip=request.remote_addr,
        user_agent=request.headers.get("User-Agent"),
        message="invalid_csrf_token",
        payload={"scope": flow},
    )

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not validate_csrf():
<<<<<<< Updated upstream
            _log_auth_csrf_rejected("auth.login")
=======
>>>>>>> Stashed changes
            return (
                render_template("auth/login.html", **_query_service().get_login_bundle(error="Ogiltig säkerhetstoken.")),
                400,
            )
        username = request.form.get("username")
        outcome = _mutation_service().attempt_login(
            username=username,
            password=request.form.get("password"),
            remote_addr=request.remote_addr,
            request_meta={
                "request_id": getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                "route": request.path,
                "method": request.method,
                "ip": request.remote_addr,
                "user_agent": request.headers.get("User-Agent"),
            },
        )
        if outcome["status"] == "success":
            user = outcome["user"]
            session.clear()
            session["user"] = user
            session["roles"] = user.get("roles", ["USER"])
            session.permanent = True
            get_csrf_token()
<<<<<<< Updated upstream
            _mutation_service().log_session_started(
                user=user,
                request_meta={
                    "request_id": getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                    "route": request.path,
                    "method": request.method,
                    "ip": request.remote_addr,
                    "user_agent": request.headers.get("User-Agent"),
                },
            )
=======
>>>>>>> Stashed changes
            return redirect("/project")
        status = 429 if outcome["status"] == "throttled" else 200
        headers = {"Retry-After": str(outcome["retry_after"])} if outcome["status"] == "throttled" else None
        return (
            render_template("auth/login.html", **_query_service().get_login_bundle(error=outcome["error"])),
            status,
            headers or {},
        )

    return render_template("auth/login.html", **_query_service().get_login_bundle())

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if not validate_csrf():
<<<<<<< Updated upstream
            _log_auth_csrf_rejected("auth.register")
=======
>>>>>>> Stashed changes
            return (
                render_template("auth/register.html", **_query_service().get_register_bundle(error="Ogiltig säkerhetstoken.")),
                400,
            )
        try:
            _mutation_service().register(
                username=request.form["username"],
                password=request.form["password"],
                email_address=request.form["email_address"],
                role_id=request.form.get("role_id"),
<<<<<<< Updated upstream
                request_meta={
                    "request_id": getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                    "route": request.path,
                    "method": request.method,
                    "ip": request.remote_addr,
                    "user_agent": request.headers.get("User-Agent"),
                },
=======
>>>>>>> Stashed changes
            )
        except ValueError as e:
            return render_template("auth/register.html", **_query_service().get_register_bundle(error=str(e)))

        return redirect("/auth/login")

    return render_template("auth/register.html", **_query_service().get_register_bundle())


@auth_bp.route("/logout")
def logout():
    _mutation_service().logout(
        user=session.get("user") or {},
        request_meta={
            "request_id": getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            "route": request.path,
            "method": request.method,
            "ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent"),
        },
    )
    session.clear()
    return redirect("/auth/login")
