# Register blueprints
from flask import g, redirect, render_template, session
from views.auth.auth_views import auth_bp
from views.projects.project_views import project_bp, time_bp
from views.team.team_views import team_bp
from views.clients.client_views import client_bp
from views.projects.projects_views import projects_bp
from views.admin.admin_views import admin_bp
from views.legacy.legacy_routes import legacy_bp
from views.settings.settings_views import settings_bp
from views.system.system_views import system_bp
from views.generated.generated_views import GENERATED_BLUEPRINTS
from views.api.api_views import task_bp
from views.api.gantt_views import gantt_api_bp
from blueprints.dashboard import hr_dashboard_bp
from blueprints.employees import hr_employees_bp
from blueprints.leave import hr_leave_bp
from blueprints.time import hr_time_bp
from blueprints.documents import hr_documents_bp
from blueprints.cases import hr_cases_bp
from blueprints.onboarding import hr_onboarding_bp
from blueprints.audit import hr_audit_bp
from blueprints.api import hr_api_bp
from blueprints.legacy import hr_legacy_bp
from views.economy.economy_views import economy_bp
from services.project_service import ProjectService
from scaffold.navigation import get_filtered_navigation
from routes.dashboards_routes import dashboards_bp
from routes.dashboards_api import dashboards_api_bp
from routes.display_routes import display_bp

def register_blueprints(app):
        # Blueprints
    app.register_blueprint(auth_bp) # pyright: ignore[reportArgumentType]
    app.register_blueprint(project_bp)
    app.register_blueprint(time_bp)
    app.register_blueprint(team_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(gantt_api_bp)
    app.register_blueprint(client_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(legacy_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(system_bp)
    app.register_blueprint(economy_bp)
    app.register_blueprint(hr_dashboard_bp)
    app.register_blueprint(hr_employees_bp)
    app.register_blueprint(hr_leave_bp)
    app.register_blueprint(hr_time_bp)
    app.register_blueprint(hr_documents_bp)
    app.register_blueprint(hr_cases_bp)
    app.register_blueprint(hr_onboarding_bp)
    app.register_blueprint(hr_audit_bp)
    app.register_blueprint(hr_api_bp)
    app.register_blueprint(hr_legacy_bp)
    app.register_blueprint(dashboards_bp)
    app.register_blueprint(dashboards_api_bp)
    app.register_blueprint(display_bp)
    for bp in GENERATED_BLUEPRINTS:
        app.register_blueprint(bp)

    # Invoicing subsystem (root-level package, safe in dev mode)
    try:
        from invoices import get_blueprints as _get_invoice_blueprints

        for bp in _get_invoice_blueprints():
            app.register_blueprint(bp)
    except Exception as e:
        # Keep the core app running even if invoices are not installed/configured yet.
        print("[Invoices] Blueprint registration skipped:", e)

    # Logging subsystem (root-level package, safe in dev mode)
    try:
        from logging_system import get_blueprints as _get_logging_blueprints

        for bp in _get_logging_blueprints():
            app.register_blueprint(bp)
    except Exception as e:
        print("[Logging] Blueprint registration skipped:", e)

    # PPP subsystem (local, sandboxed assistant)
    try:
        from ai.ppp import get_blueprint as _get_ppp_blueprint

        app.register_blueprint(_get_ppp_blueprint())
    except Exception as e:
        print("[PPP] Blueprint registration skipped:", e)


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
        # Keep legacy /login working by delegating to the auth blueprint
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
    
