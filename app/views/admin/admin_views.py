from flask import Blueprint, abort, session

from utils.auth import login_required
from scaffold.permissions import user_roles
<<<<<<< Updated upstream
=======
from services.admin_mutation_service import AdminMutationService
from services.admin_query_service import AdminQueryService
>>>>>>> Stashed changes


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _ensure_admin():
    roles = user_roles()
    if "ADMIN" not in roles:
        abort(403)


def _actor_user_id() -> int | None:
    user = session.get("user") or {}
    return user.get("user_id")


def _query_service() -> AdminQueryService:
    from flask import g

<<<<<<< Updated upstream
    roles = g.db.execute(
        "SELECT role_id, role_name, role_description FROM role ORDER BY lower(role_name)"
    ).fetchall()

    groups = g.db.execute(
        "SELECT group_id, group_name, group_description FROM permission_group ORDER BY lower(group_name)"
    ).fetchall()

    permissions = g.db.execute(
        """
        SELECT p.permission_id, p.permission_name, p.permission_description, p.group_id,
               pg.group_name AS group_name
          FROM permission p
          LEFT JOIN permission_group pg ON pg.group_id = p.group_id
         ORDER BY lower(COALESCE(pg.group_name, '')), lower(p.permission_name)
        """
    ).fetchall()

    mappings = g.db.execute(
        "SELECT role_id, permission_id FROM role_permission_map ORDER BY role_id, permission_id"
    ).fetchall()

    return render_template(
        "views/admin_roles.html",
        roles=[dict(r) for r in roles],
        groups=[dict(r) for r in groups],
        permissions=[dict(r) for r in permissions],
        role_permission_map=[dict(r) for r in mappings],
    )
=======
    return AdminQueryService(g.db, actor_user_id=_actor_user_id())
>>>>>>> Stashed changes


def _mutation_service() -> AdminMutationService:
    from flask import g

<<<<<<< Updated upstream
    role_name = (request.form.get("role_name") or "").strip()
    role_description = (request.form.get("role_description") or "").strip()

    if not role_name:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"status": "error", "message": "role_name is required"}), 400
        return redirect(url_for("admin.admin_roles"))

    cur = g.db.cursor()
    cur.execute(
        "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
        (role_name, role_description or None),
    )
    g.db.commit()
    new_id = cur.lastrowid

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

    g.db.execute(
        "UPDATE role SET role_name=?, role_description=? WHERE role_id=?",
        (role_name, role_description or None, role_id),
    )
    g.db.commit()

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

    g.db.execute("DELETE FROM role_permission_map WHERE role_id=?", (role_id,))
    for pid in sorted(set(normalized)):
        g.db.execute("INSERT INTO role_permission_map (role_id, permission_id) VALUES (?, ?)", (role_id, pid))
    g.db.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "role_id": role_id, "permission_ids": sorted(set(normalized))})
    return redirect(url_for("admin.admin_roles"))


@admin_bp.route("/perms")
@login_required
def admin_permissions():
    _ensure_admin()

    from flask import g

    groups = g.db.execute(
        "SELECT group_id, group_name, group_description FROM permission_group ORDER BY lower(group_name)"
    ).fetchall()

    permissions = g.db.execute(
        """
        SELECT p.permission_id, p.permission_name, p.permission_description, p.group_id,
               pg.group_name AS group_name
          FROM permission p
          LEFT JOIN permission_group pg ON pg.group_id = p.group_id
         ORDER BY lower(COALESCE(pg.group_name, '')), lower(p.permission_name)
        """
    ).fetchall()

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

    cur = g.db.cursor()
    cur.execute(
        "INSERT INTO permission_group (group_name, group_description) VALUES (?, ?)",
        (group_name, group_description or None),
    )
    g.db.commit()
    new_id = cur.lastrowid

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

    cur = g.db.cursor()
    cur.execute(
        "INSERT INTO permission (permission_name, permission_description, group_id) VALUES (?, ?, ?)",
        (permission_name, permission_description or None, group_id_int),
    )
    g.db.commit()
    new_id = cur.lastrowid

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

    g.db.execute(
        "UPDATE permission SET permission_name=?, permission_description=?, group_id=? WHERE permission_id=?",
        (permission_name, permission_description or None, group_id_int, permission_id),
    )
    g.db.commit()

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

    g.db.execute("DELETE FROM user_role_map WHERE user_id=?", (user_id,))
    for rid in sorted(set(normalized)):
        g.db.execute("INSERT INTO user_role_map (user_id, role_id) VALUES (?, ?)", (user_id, rid))
    g.db.commit()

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
=======
    return AdminMutationService(g.db, actor_user_id=_actor_user_id())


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
