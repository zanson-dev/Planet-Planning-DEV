from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for

from utils.auth import login_required
from scaffold.permissions import user_roles
from services.rbac_service import RbacService


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _ensure_admin():
    roles = user_roles()
    if "ADMIN" not in roles:
        abort(403)


@admin_bp.route("/roles")
@login_required
def admin_roles():
    _ensure_admin()

    from flask import g

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    roles = service.list_roles()
    groups = service.list_permission_groups()
    permissions = service.list_permissions()
    mappings = service.list_role_permissions()

    return render_template(
        "views/admin_roles.html",
        roles=roles,
        groups=groups,
        permissions=permissions,
        role_permission_map=mappings,
    )


@admin_bp.post("/roles/create")
@login_required
def admin_roles_create():
    _ensure_admin()
    from flask import g

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    created = service.create_role(role_name, role_description or None)
    new_id = created["role_id"]

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "role": {"role_id": new_id, "role_name": role_name, "role_description": role_description or ""},
            }
        )
    return redirect(url_for("admin.admin_roles"))


@admin_bp.post("/roles/<int:role_id>/update")
@login_required
def admin_roles_update(role_id: int):
    _ensure_admin()
    from flask import g

    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    service.update_role(role_id, role_name, role_description or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "role": {"role_id": role_id, "role_name": role_name, "role_description": role_description or ""},
            }
        )
    return redirect(url_for("admin.admin_roles"))


@admin_bp.post("/roles/<int:role_id>/permissions")
@login_required
def admin_roles_permissions(role_id: int):
    _ensure_admin()
    from flask import g

    permission_ids = request.form.getlist("permission_ids")
    normalized = []
    for pid in permission_ids:
        try:
            normalized.append(int(pid))
        except (TypeError, ValueError):
            continue

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    normalized = service.replace_role_permissions(role_id, normalized)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role_id": role_id, "permission_ids": sorted(set(normalized))})
    return redirect(url_for("admin.admin_roles"))


@admin_bp.route("/perms")
@login_required
def admin_permissions():
    _ensure_admin()

    from flask import g

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    groups = service.list_permission_groups()
    permissions = service.list_permissions()

    return render_template(
        "views/admin_permissions.html",
        groups=[dict(r) for r in groups],
        permissions=[dict(r) for r in permissions],
    )


@admin_bp.post("/perms/group/create")
@login_required
def admin_perm_group_create():
    _ensure_admin()
    from flask import g

    group_name = (request.form.get("group_name") or "").strip()
    group_description = (request.form.get("group_description") or "").strip()
    if not group_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "group_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    new_id = service.create_permission_group(group_name, group_description or None)

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "group": {
                    "group_id": new_id,
                    "group_name": group_name,
                    "group_description": group_description or "",
                },
            }
        )
    return redirect(url_for("admin.admin_permissions"))


@admin_bp.post("/perms/group/<int:group_id>/update")
@login_required
def admin_perm_group_update(group_id: int):
    _ensure_admin()
    from flask import g

    group_name = (request.form.get("group_name") or "").strip()
    group_description = (request.form.get("group_description") or "").strip()
    if not group_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "group_name is required"}), 400
        return redirect(url_for("admin.admin_permissions"))

    g.db.execute(
        "UPDATE permission_group SET group_name=?, group_description=? WHERE group_id=?",
        (group_name, group_description or None, group_id),
    )
    g.db.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "group": {
                    "group_id": group_id,
                    "group_name": group_name,
                    "group_description": group_description or "",
                },
            }
        )
    return redirect(url_for("admin.admin_permissions"))


@admin_bp.post("/perms/permission/create")
@login_required
def admin_permission_create():
    _ensure_admin()
    from flask import g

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

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    new_id = service.create_permission(permission_name, permission_description or None, group_id_int)

    group_name = None
    if group_id_int:
        row = g.db.execute("SELECT group_name FROM permission_group WHERE group_id=?", (group_id_int,)).fetchone()
        group_name = row["group_name"] if row else None

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "permission": {
                    "permission_id": new_id,
                    "permission_name": permission_name,
                    "permission_description": permission_description or "",
                    "group_id": group_id_int,
                    "group_name": group_name,
                },
            }
        )
    return redirect(url_for("admin.admin_permissions"))


@admin_bp.post("/perms/permission/<int:permission_id>/update")
@login_required
def admin_permission_update(permission_id: int):
    _ensure_admin()
    from flask import g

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

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    service.update_permission(permission_id, permission_name, permission_description or None, group_id_int)

    group_name = None
    if group_id_int:
        row = g.db.execute("SELECT group_name FROM permission_group WHERE group_id=?", (group_id_int,)).fetchone()
        group_name = row["group_name"] if row else None

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(
            {
                "status": "success",
                "permission": {
                    "permission_id": permission_id,
                    "permission_name": permission_name,
                    "permission_description": permission_description or "",
                    "group_id": group_id_int,
                    "group_name": group_name,
                },
            }
        )
    return redirect(url_for("admin.admin_permissions"))


@admin_bp.get("/users")
@login_required
def admin_users():
    _ensure_admin()

    from flask import g

    users = g.db.execute(
        """
        SELECT u.user_id,
               u.username,
               u.email_address,
               u.created_at,
               COALESCE(GROUP_CONCAT(r.role_name, ', '), '') AS roles,
               COALESCE(GROUP_CONCAT(r.role_id), '') AS role_ids
          FROM user u
          LEFT JOIN user_role_map urm ON urm.user_id = u.user_id
          LEFT JOIN role r ON r.role_id = urm.role_id
         GROUP BY u.user_id, u.username, u.email_address, u.created_at
         ORDER BY u.username
        """
    ).fetchall()

    roles = g.db.execute("SELECT role_id, role_name FROM role ORDER BY role_name").fetchall()
    return render_template(
        "views/admin_users.html",
        users=[dict(r) for r in users],
        roles=[dict(r) for r in roles],
    )


@admin_bp.post("/users/<int:user_id>/update")
@login_required
def admin_user_update(user_id: int):
    _ensure_admin()
    from flask import g

    username = (request.form.get("username") or "").strip()
    email_address = (request.form.get("email_address") or "").strip()

    if not username:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "username is required"}), 400
        return redirect(url_for("admin.admin_users"))

    g.db.execute(
        "UPDATE user SET username=?, email_address=? WHERE user_id=?",
        (username, email_address or None, user_id),
    )
    g.db.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "user_id": user_id, "username": username, "email_address": email_address or ""})
    return redirect(url_for("admin.admin_users"))


@admin_bp.post("/users/<int:user_id>/roles")
@login_required
def admin_user_roles(user_id: int):
    _ensure_admin()
    from flask import g

    role_ids = request.form.getlist("role_ids")
    normalized = []
    for rid in role_ids:
        try:
            normalized.append(int(rid))
        except (TypeError, ValueError):
            continue

    service = RbacService(g.db, actor_user_id=(session.get("user") or {}).get("user_id"))
    g.db.execute("DELETE FROM user_role_map WHERE user_id=?", (user_id,))
    for rid in sorted(set(normalized)):
        service.assign_role_to_user(user_id, rid)

    if request.headers.get("X-Requested-With") == "fetch":
        names = g.db.execute(
            """
            SELECT r.role_name
              FROM user_role_map urm
              JOIN role r ON r.role_id = urm.role_id
             WHERE urm.user_id=?
             ORDER BY r.role_name
            """,
            (user_id,),
        ).fetchall()
        role_names = [r["role_name"] for r in names or [] if r and r["role_name"]]
        return jsonify({"status": "success", "user_id": user_id, "roles": role_names})

    return redirect(url_for("admin.admin_users"))


@admin_bp.post("/users/<int:user_id>/password")
@login_required
def admin_user_password(user_id: int):
    _ensure_admin()
    from flask import g
    import bcrypt

    new_password = request.form.get("new_password") or ""
    if len(new_password) < 6:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "password too short"}), 400
        return redirect(url_for("admin.admin_users"))

    hashed = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    g.db.execute("UPDATE user SET password=? WHERE user_id=?", (hashed, user_id))
    g.db.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "user_id": user_id})
    return redirect(url_for("admin.admin_users"))
