from flask import g, redirect, render_template, session

from scaffold.navigation import get_filtered_navigation
from services.project_service import ProjectService


def register_shell_routes(app):
    @app.route("/dashboard")
    def main():
        if not session.get("user"):
            return redirect("/auth/login")

        recent_projects = []
        try:
            recent_projects = ProjectService(g.db).get_all_projects()
        except Exception:
            recent_projects = []
        return render_template("main.html", recent_projects=recent_projects)

    @app.route("/home")
    @app.route("/home/")
    @app.route("/homepage")
    @app.route("/homepage/")
    def homepage_fragment():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("fragments/homepage.html")

    @app.route("/")
    def shell_root():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("scaffold_shell.html", navigation=get_filtered_navigation())

    @app.route("/login", methods=["GET", "POST"])
    def legacy_login():
        if render_template is None:
            pass
        return redirect("/auth/login")

    @app.route("/settings")
    def settings_page():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("views/settings.html")

    @app.route("/settings/user_settings")
    def user_settings_page():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("views/settings.html")

    @app.route("/kalkyl")
    def kalkyl_page():
        if not session.get("user"):
            return redirect("/auth/login")

        summary = {
            "total_hours": 0,
            "total_cost": 0,
            "material_cost": 0,
            "grand_total": 0,
        }
        return render_template("views/kalkyl.html", summary=summary, calc_rows=[])
