from flask import Blueprint, abort, session

from scaffold.permissions import user_roles
from services.admin_mutation_service import AdminMutationService
from services.admin_query_service import AdminQueryService
<<<<<<< Updated upstream
from utils.auth import login_required
from utils.decorators import log_role_denied
=======
>>>>>>> Stashed changes


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _ensure_admin():
    roles = user_roles()
    if "ADMIN" not in roles:
        log_role_denied(required_roles=["ADMIN"], gate="admin.admin")
        abort(403)


def _actor_user_id() -> int | None:
    user = session.get("user") or {}
    return user.get("user_id")


def _query_service() -> AdminQueryService:
    from flask import g

    return AdminQueryService(g.db, actor_user_id=_actor_user_id())


def _mutation_service() -> AdminMutationService:
    from flask import g

    return AdminMutationService(g.db, actor_user_id=_actor_user_id())


<<<<<<< Updated upstream
from views.admin import admin_read_routes as _admin_read_routes  # noqa: E402,F401
from views.admin import admin_mutation_routes as _admin_mutation_routes  # noqa: E402,F401
=======
from views.admin.admin_mutation_routes import (
    admin_perm_group_create,
    admin_perm_group_update,
    admin_permission_create,
    admin_permission_update,
    admin_roles_create,
    admin_roles_permissions,
    admin_roles_update,
    admin_user_password,
    admin_user_roles,
    admin_user_update,
)
from views.admin.admin_read_routes import admin_permissions, admin_roles, admin_users
>>>>>>> Stashed changes
