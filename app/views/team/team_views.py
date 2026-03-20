from flask import Blueprint, g, redirect, render_template, request, url_for

from dao.generated_daos import TeamDAO
from services.team_mutation_service import TeamMutationService
from services.team_query_service import TeamQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf

team_bp = Blueprint("team", __name__, url_prefix="/team")

def dao():
    return TeamDAO(g.db)


def _query_service() -> TeamQueryService:
    return TeamQueryService(dao_factory=dao)


def _mutation_service() -> TeamMutationService:
    return TeamMutationService(dao_factory=dao)


@team_bp.route("")
@team_bp.route("/")
@login_required
def team_index():
    return render_template("views/team.html", **_query_service().get_team_index_bundle())


@team_bp.route("/add", methods=["POST"])
@login_required
def add_member():
    if not validate_csrf():
        return redirect(url_for("team.team_index"))
    team_name = (request.form.get("team_name") or "").strip()
    description = (request.form.get("description") or "").strip()
    area_id = request.form.get("area_id")

    payload = _mutation_service().add_team(team_name=team_name, description=description or None, area_id=area_id)
    if payload["status"] != "success":
        return redirect(url_for("team.team_index"))
    return redirect(url_for("team.team_index"))
