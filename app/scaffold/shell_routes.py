from flask import g, redirect, render_template, session

from scaffold.navigation import get_filtered_navigation
<<<<<<< Updated upstream
from services.integration_registry_query_service import IntegrationRegistryQueryService
from services.project_query_service import ProjectQueryService
=======
>>>>>>> Stashed changes
from services.project_service import ProjectService


def register_shell_routes(app):
<<<<<<< Updated upstream
    def _integration_story():
        row = g.db.execute(
            "SELECT project_id, project FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
        if not row:
            return []

        project_id = int(row["project_id"])
        project_name = row["project"]
        query = ProjectQueryService(g.db)
        reporting = query.get_project_reporting_bundle(project_id) or {"kpis": [], "readiness": []}
        economy = query.get_project_economy_overview_bundle() or {"projects": []}
        economy_row = next(
            (item for item in economy.get("projects") or [] if int(item.get("project_id") or 0) == project_id),
            {},
        )
        kpis = {item.get("label"): item.get("value") for item in reporting.get("kpis") or []}
        readiness = {item.get("stream"): item.get("status") for item in reporting.get("readiness") or []}

        return [
            {
                "platform": "SAP-motsvarighet",
                "label": "Ekonomisk projektstruktur",
                "status": f"Budget / ÄTA-värde {economy_row.get('change_order_value') or 0}",
                "detail": f"{project_name} bär intern ERP-logik för budget, cost structure och change orders.",
                "href": f"/project/{project_id}/economy",
            },
            {
                "platform": "Procore-motsvarighet",
                "label": "Produktionsarbetsyta",
                "status": kpis.get("Production checklists") or "0",
                "detail": "Produktion, quality och reporting delar samma operativa signaler.",
                "href": f"/project/{project_id}/production",
            },
            {
                "platform": "ACC-motsvarighet",
                "label": "Ritningar och dokumentrelease",
                "status": readiness.get("Document release") or "-",
                "detail": "Drawings, models och workdocs är kopplade till genomförande och release gates.",
                "href": f"/project/{project_id}/documents",
            },
            {
                "platform": "Primavera-motsvarighet",
                "label": "Huvudtidplan",
                "status": kpis.get("Schedule progress") or "-",
                "detail": "WBS och gantt visar samma structure och execution window.",
                "href": f"/project/{project_id}/schedule",
            },
            {
                "platform": "Power BI-motsvarighet",
                "label": "Ledningssignal",
                "status": readiness.get("Risk pressure") or "-",
                "detail": "Dashboard och project reporting delar samma analytics-/command-center-story.",
                "href": "/dashboards",
            },
        ]

=======
>>>>>>> Stashed changes
    @app.route("/dashboard")
    def main():
        if not session.get("user"):
            return redirect("/auth/login")

        recent_projects = []
        try:
            recent_projects = ProjectService(g.db).get_all_projects()
        except Exception:
            recent_projects = []
<<<<<<< Updated upstream
        return render_template(
            "main.html",
            recent_projects=recent_projects,
            integration_story=_integration_story(),
        )
=======
        return render_template("main.html", recent_projects=recent_projects)
>>>>>>> Stashed changes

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

<<<<<<< Updated upstream
    @app.route("/settings/integrations")
    def integrations_page():
        if not session.get("user"):
            return redirect("/auth/login")
        bundle = IntegrationRegistryQueryService(g.db).get_registry_bundle()
        return render_template("views/integrations.html", **bundle)

=======
>>>>>>> Stashed changes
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
