from views.auth.auth_views import auth_bp
from views.companies.company_views import companies_bp
from views.projects.project_views import project_bp, time_bp
from views.team.team_views import team_bp
from views.clients.client_views import client_bp, clients_page_bp
from views.clients.manage_clients_views import manage_clients_bp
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
from routes.dashboards_routes import dashboards_bp
from routes.dashboards_api import dashboards_api_bp
from routes.display_routes import display_bp


def _feature_enabled(app, key: str, default: bool = True) -> bool:
    return bool(app.config.get(key, default))


def register_core_blueprints(app):
    app.register_blueprint(auth_bp)  # pyright: ignore[reportArgumentType]
    app.register_blueprint(companies_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(time_bp)
    app.register_blueprint(team_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(gantt_api_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(legacy_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(system_bp)
    app.register_blueprint(economy_bp)
    for blueprint in GENERATED_BLUEPRINTS:
        app.register_blueprint(blueprint)


def register_client_blueprints(app):
    if not _feature_enabled(app, "FEATURE_CLIENTS_ENABLED"):
        return
    app.register_blueprint(client_bp)
    app.register_blueprint(clients_page_bp)
    app.register_blueprint(manage_clients_bp)


def register_hr_blueprints(app):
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


def register_dashboard_blueprints(app):
    if not _feature_enabled(app, "FEATURE_DASHBOARDS_ENABLED"):
        return
    app.register_blueprint(dashboards_bp)
    app.register_blueprint(dashboards_api_bp)
    app.register_blueprint(display_bp)


def register_invoice_blueprints(app):
    if not _feature_enabled(app, "FEATURE_INVOICES_ENABLED"):
        print("[Invoices] Blueprint registration disabled by feature flag.")
        return
    try:
        from invoices import get_blueprints as _get_invoice_blueprints

        for blueprint in _get_invoice_blueprints():
            app.register_blueprint(blueprint)
    except Exception as exc:
        print("[Invoices] Blueprint registration skipped:", exc)


def register_logging_blueprints(app):
    if not _feature_enabled(app, "FEATURE_LOGGING_ENABLED"):
        print("[Logging] Blueprint registration disabled by feature flag.")
        return
    try:
        from logging_system import get_blueprints as _get_logging_blueprints

        for blueprint in _get_logging_blueprints():
            app.register_blueprint(blueprint)
    except Exception as exc:
        print("[Logging] Blueprint registration skipped:", exc)


def register_ppp_blueprint(app):
    if not _feature_enabled(app, "FEATURE_PPP_ENABLED"):
        print("[PPP] Blueprint registration disabled by feature flag.")
        return
    try:
        from ai.ppp import get_blueprint as _get_ppp_blueprint

        app.register_blueprint(_get_ppp_blueprint())
    except Exception as exc:
        print("[PPP] Blueprint registration skipped:", exc)


def register_all_blueprints(app):
    register_core_blueprints(app)
    register_client_blueprints(app)
    register_hr_blueprints(app)
    register_dashboard_blueprints(app)
    register_invoice_blueprints(app)
    register_logging_blueprints(app)
    register_ppp_blueprint(app)
