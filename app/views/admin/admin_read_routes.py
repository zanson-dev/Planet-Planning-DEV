from __future__ import annotations

from flask import render_template

from views.admin import admin_views as base


@base.admin_bp.route("/roles")
@base.login_required
def admin_roles():
    base._ensure_admin()
    return render_template("views/admin_roles.html", **base._query_service().get_roles_bundle())


@base.admin_bp.route("/perms")
@base.login_required
def admin_permissions():
    base._ensure_admin()
    return render_template("views/admin_permissions.html", **base._query_service().get_permissions_bundle())


@base.admin_bp.get("/users")
@base.login_required
def admin_users():
    base._ensure_admin()
    return render_template("views/admin_users.html", **base._query_service().get_users_bundle())
