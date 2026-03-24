<<<<<<< Updated upstream
from views.admin.admin_role_permission_mutation_routes import (
    admin_perm_group_create,
    admin_perm_group_update,
    admin_permission_create,
    admin_permission_update,
    admin_roles_create,
    admin_roles_permissions,
    admin_roles_update,
)
from views.admin.admin_user_mutation_routes import (
    admin_user_password,
    admin_user_roles,
    admin_user_update,
)
=======
from __future__ import annotations

from flask import jsonify, redirect, request, url_for

from utils.csrf import validate_csrf
from views.admin import admin_views as base


def _csrf_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


def _validate_fetch_csrf():
    if request.headers.get("X-Requested-With") == "fetch" and not validate_csrf():
        return _csrf_error()
    return None


def _validate_any_csrf(fallback_endpoint: str):
    if validate_csrf():
        return None
    if request.headers.get("X-Requested-With") == "fetch":
        return _csrf_error()
    return redirect(url_for(fallback_endpoint))


@base.admin_bp.post("/roles/create")
@base.login_required
def admin_roles_create():
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    created = base._mutation_service().create_role(role_name=role_name, role_description=role_description or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role": created})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/roles/<int:role_id>/update")
@base.login_required
def admin_roles_update(role_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    role = base._mutation_service().update_role(role_id, role_name=role_name, role_description=role_description or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role": role})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/roles/<int:role_id>/permissions")
@base.login_required
def admin_roles_permissions(role_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error
    normalized = base._mutation_service().replace_role_permissions(role_id, request.form.getlist("permission_ids"))

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role_id": role_id, "permission_ids": sorted(set(normalized))})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/perms/group/create")
@base.login_required
def admin_perm_group_create():
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_permissions")
    if csrf_error:
        return csrf_error

    group_name = (request.form.get("group_name") or "").strip()
    group_description = (request.form.get("group_description") or "").strip()
    if not group_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "group_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    group = base._mutation_service().create_permission_group(group_name=group_name, group_description=group_description or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "group": group})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/group/<int:group_id>/update")
@base.login_required
def admin_perm_group_update(group_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_permissions")
    if csrf_error:
        return csrf_error

    group_name = (request.form.get("group_name") or "").strip()
    group_description = (request.form.get("group_description") or "").strip()
    if not group_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "group_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    group = base._mutation_service().update_permission_group(
        group_id,
        group_name=group_name,
        group_description=group_description or None,
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "group": group})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/permission/create")
@base.login_required
def admin_permission_create():
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_permissions")
    if csrf_error:
        return csrf_error

    permission_name = (request.form.get("permission_name") or "").strip()
    permission_description = (request.form.get("permission_description") or "").strip()
    group_id = request.form.get("group_id")

    if not permission_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "permission_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    try:
        group_id_int = int(group_id) if group_id not in (None, "") else None
    except (TypeError, ValueError):
        group_id_int = None

    permission = base._mutation_service().create_permission(
        permission_name=permission_name,
        permission_description=permission_description or None,
        group_id=group_id_int,
    )
    permission["group_name"] = base._query_service().get_group_name(group_id_int)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "permission": permission})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/permission/<int:permission_id>/update")
@base.login_required
def admin_permission_update(permission_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_permissions")
    if csrf_error:
        return csrf_error

    permission_name = (request.form.get("permission_name") or "").strip()
    permission_description = (request.form.get("permission_description") or "").strip()
    group_id = request.form.get("group_id")

    if not permission_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "permission_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    try:
        group_id_int = int(group_id) if group_id not in (None, "") else None
    except (TypeError, ValueError):
        group_id_int = None

    permission = base._mutation_service().update_permission(
        permission_id,
        permission_name=permission_name,
        permission_description=permission_description or None,
        group_id=group_id_int,
    )
    permission["group_name"] = base._query_service().get_group_name(group_id_int)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "permission": permission})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/users/<int:user_id>/update")
@base.login_required
def admin_user_update(user_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error

    username = (request.form.get("username") or "").strip()
    email_address = (request.form.get("email_address") or "").strip()

    if not username:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "username is required"}), 400
        return redirect(url_for("admin.admin_users"))

    user = base._mutation_service().update_user(user_id, username=username, email_address=email_address or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", **user})
    return redirect(url_for("admin.admin_users"))


@base.admin_bp.post("/users/<int:user_id>/roles")
@base.login_required
def admin_user_roles(user_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error
    base._mutation_service().replace_user_roles(user_id, request.form.getlist("role_ids"))

    if request.headers.get("X-Requested-With") == "fetch":
        role_names = base._query_service().get_user_role_names(user_id)
        return jsonify({"status": "success", "user_id": user_id, "roles": role_names})

    return redirect(url_for("admin.admin_users"))


@base.admin_bp.post("/users/<int:user_id>/password")
@base.login_required
def admin_user_password(user_id: int):
    base._ensure_admin()
    csrf_error = _validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error

    new_password = request.form.get("new_password") or ""
    if len(new_password) < 6:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "password too short"}), 400
        return redirect(url_for("admin.admin_users"))

    base._mutation_service().set_user_password(user_id, new_password=new_password)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "user_id": user_id})
    return redirect(url_for("admin.admin_users"))
>>>>>>> Stashed changes
