from flask import Blueprint, g, redirect, render_template, url_for

from utils.auth import login_required


projects_bp = Blueprint("projects", __name__, url_prefix="/projects")


@projects_bp.route("")
@projects_bp.route("/")
@login_required
def projects_root():
    return redirect(url_for("project.list_projects"))


@projects_bp.route("/archived")
@projects_bp.route("/archived/")
@login_required
def archived_projects():
    rows = g.db.execute(
        """
        SELECT p.*
          FROM project p
         WHERE p.archive_id IS NOT NULL
         ORDER BY date(p.create_date) DESC, p.project_id DESC
        """
    ).fetchall()
    projects = [dict(r) for r in rows]
    return render_template("views/project_archived.html", projects=projects)
