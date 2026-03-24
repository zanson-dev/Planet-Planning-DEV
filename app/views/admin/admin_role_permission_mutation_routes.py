from __future__ import annotations

from flask import jsonify, redirect, request, url_for

from views.admin import admin_views as base
from views.admin.admin_mutation_common import check_admin_throttle, log_admin_mutation, validate_any_csrf


@base.admin_bp.post("/roles/create")
@base.login_required
def admin_roles_create():
    base._ensure_admin()
    throttled = check_admin_throttle("admin.roles.create", "admin.admin_roles")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    created = base._mutation_service().create_role(role_name=role_name, role_description=role_description or None)
    log_admin_mutation(
        "role.create",
        {"role_id": created.get("role_id"), "role_name": created.get("role_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role": created})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/roles/<int:role_id>/update")
@base.login_required
def admin_roles_update(role_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.roles.update", "admin.admin_roles")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    role = base._mutation_service().update_role(role_id, role_name=role_name, role_description=role_description or None)
    log_admin_mutation(
        "role.update",
        {"role_id": role.get("role_id", role_id), "role_name": role.get("role_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role": role})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/roles/<int:role_id>/permissions")
@base.login_required
def admin_roles_permissions(role_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.roles.permissions", "admin.admin_roles")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_roles")
    if csrf_error:
        return csrf_error
    normalized = base._mutation_service().replace_role_permissions(role_id, request.form.getlist("permission_ids"))
    log_admin_mutation(
        "role.permissions.replace",
        {"role_id": role_id, "permission_count": len(sorted(set(normalized)))},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role_id": role_id, "permission_ids": sorted(set(normalized))})
    return redirect(url_for("admin.admin_roles"))


@base.admin_bp.post("/perms/group/create")
@base.login_required
def admin_perm_group_create():
    base._ensure_admin()
    throttled = check_admin_throttle("admin.permission_groups.create", "admin.admin_permissions")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_permissions")
    if csrf_error:
        return csrf_error

    group_name = (request.form.get("group_name") or "").strip()
    group_description = (request.form.get("group_description") or "").strip()
    if not group_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "group_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    group = base._mutation_service().create_permission_group(group_name=group_name, group_description=group_description or None)
    log_admin_mutation(
        "permission_group.create",
        {"group_id": group.get("group_id"), "group_name": group.get("group_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "group": group})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/group/<int:group_id>/update")
@base.login_required
def admin_perm_group_update(group_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.permission_groups.update", "admin.admin_permissions")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_permissions")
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
    log_admin_mutation(
        "permission_group.update",
        {"group_id": group.get("group_id", group_id), "group_name": group.get("group_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "group": group})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/permission/create")
@base.login_required
def admin_permission_create():
    base._ensure_admin()
    throttled = check_admin_throttle("admin.permissions.create", "admin.admin_permissions")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_permissions")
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
    log_admin_mutation(
        "permission.create",
        {"permission_id": permission.get("permission_id"), "permission_name": permission.get("permission_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "permission": permission})
    return redirect(url_for("admin.admin_permissions"))


@base.admin_bp.post("/perms/permission/<int:permission_id>/update")
@base.login_required
def admin_permission_update(permission_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.permissions.update", "admin.admin_permissions")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_permissions")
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
    log_admin_mutation(
        "permission.update",
        {"permission_id": permission.get("permission_id", permission_id), "permission_name": permission.get("permission_name")},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "permission": permission})
    return redirect(url_for("admin.admin_permissions"))
