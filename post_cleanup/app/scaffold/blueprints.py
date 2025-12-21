# Register blueprints
from flask import g, redirect, render_template, session
from views.auth_views import auth_bp
from views.project_views import project_bp, time_bp
from views.team_views import team_bp
from views.client_views import client_bp
from views.projects_views import projects_bp
from views.admin_views import admin_bp
from views.legacy_routes import legacy_bp
from views.settings_views import settings_bp
from views.generated_views import GENERATED_BLUEPRINTS
from views.api_views import task_bp
from services.project_service import ProjectService
from scaffold.navigation import get_filtered_navigation

def register_blueprints(app):
        # Blueprints
    app.register_blueprint(auth_bp) # pyright: ignore[reportArgumentType]
    app.register_blueprint(project_bp)
    app.register_blueprint(time_bp)
    app.register_blueprint(team_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(client_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(legacy_bp)
    app.register_blueprint(settings_bp)
    for bp in GENERATED_BLUEPRINTS:
        app.register_blueprint(bp)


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

    @app.route("/")
    def shell_root():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("scaffold_shell.html", navigation=get_filtered_navigation())

    @app.route("/login", methods=["GET", "POST"])
    def legacy_login():
        # Keep legacy /login working by delegating to the auth blueprint
        if render_template is None:
            pass
        return redirect("/auth/login")

    @app.route("/settings")
    def settings_page():
        if not session.get("user"):
            return redirect("/auth/login")
        return render_template("views/settings.html")
    
