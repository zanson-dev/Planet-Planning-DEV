from __future__ import annotations

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("")
@base.project_bp.route("/")
@login_required
def list_projects():
    project = base.svc().get_all_projects()
    return base.render_template("views/project_list.html", project=project)
