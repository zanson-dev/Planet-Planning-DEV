from datetime import datetime

from flask import Blueprint, g, redirect, render_template, request, url_for

from dao.generated_daos import TeamDAO
from utils.auth import login_required

team_bp = Blueprint("team", __name__, url_prefix="/team")

def dao():
    return TeamDAO(g.db)


@team_bp.route("")
@team_bp.route("/")
@login_required
def team_index():
    teams = [dict(r) for r in dao().all()]
    return render_template("views/team.html", teams=teams)


@team_bp.route("/add", methods=["POST"])
@login_required
def add_member():
    team_name = (request.form.get("team_name") or "").strip()
    description = (request.form.get("description") or "").strip()
    area_id = request.form.get("area_id")

    if not team_name:
        return redirect(url_for("team.team_index"))

    try:
        area_id_int = int(area_id) if area_id not in (None, "") else None
    except (TypeError, ValueError):
        area_id_int = None

    created_date = datetime.utcnow().isoformat(sep=" ", timespec="seconds")
    dao().create(team_name, created_date, description or None, area_id_int)
    return redirect(url_for("team.team_index"))
