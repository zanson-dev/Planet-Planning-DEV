from __future__ import annotations

from flask import jsonify, redirect, request, url_for

from views.admin import admin_views as base
from views.admin.admin_mutation_common import check_admin_throttle, log_admin_mutation, validate_any_csrf


@base.admin_bp.post("/users/<int:user_id>/update")
@base.login_required
def admin_user_update(user_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.users.update", "admin.admin_users")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error

    username = (request.form.get("username") or "").strip()
    email_address = (request.form.get("email_address") or "").strip()

    if not username:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "username is required"}), 400
        return redirect(url_for("admin.admin_users"))

    user = base._mutation_service().update_user(user_id, username=username, email_address=email_address or None)
    log_admin_mutation(
        "user.update",
        {"user_id": user.get("user_id", user_id), "username": user.get("username", username)},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", **user})
    return redirect(url_for("admin.admin_users"))


@base.admin_bp.post("/users/<int:user_id>/roles")
@base.login_required
def admin_user_roles(user_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.users.roles", "admin.admin_users")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error
    base._mutation_service().replace_user_roles(user_id, request.form.getlist("role_ids"))
    log_admin_mutation(
        "user.roles.replace",
        {"user_id": user_id, "role_count": len(request.form.getlist("role_ids"))},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        role_names = base._query_service().get_user_role_names(user_id)
        return jsonify({"status": "success", "user_id": user_id, "roles": role_names})

    return redirect(url_for("admin.admin_users"))


@base.admin_bp.post("/users/<int:user_id>/password")
@base.login_required
def admin_user_password(user_id: int):
    base._ensure_admin()
    throttled = check_admin_throttle("admin.users.password", "admin.admin_users")
    if throttled:
        return throttled
    csrf_error = validate_any_csrf("admin.admin_users")
    if csrf_error:
        return csrf_error

    new_password = request.form.get("new_password") or ""
    if len(new_password) < 6:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "password too short"}), 400
        return redirect(url_for("admin.admin_users"))

    base._mutation_service().set_user_password(user_id, new_password=new_password)
    log_admin_mutation(
        "user.password.set",
        {"user_id": user_id},
    )

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "user_id": user_id})
    return redirect(url_for("admin.admin_users"))
