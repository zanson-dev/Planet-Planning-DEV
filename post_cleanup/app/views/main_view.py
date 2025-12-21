from flask import Blueprint, render_template, session
from app.utils.auth import login_required
from app.services.project_service import ProjectService
from flask import g



main_bp = Blueprint("main", __name__)



def project_svc():
    return ProjectService(g.db)


@main_bp.route("/")
@login_required
def index():
 
    projects = project_svc().get_all_projects()
    return render_template("index.html", projects=projects)