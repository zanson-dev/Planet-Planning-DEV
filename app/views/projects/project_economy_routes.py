from __future__ import annotations

from flask import g, render_template

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/economy")
@login_required
def project_economy_overview():
    base._ensure_economy_viewer()

    # Ensure invoicing tables exist even if the user hasn't visited invoicing pages yet.
    from invoices.models.accounting import ensure_accounting_schema
    from invoices.models.schema import ensure_invoice_schema
    from invoices.models.workflow import ensure_workflow_schema

    ensure_invoice_schema(g.db)
    ensure_accounting_schema(g.db)
    ensure_workflow_schema(g.db)

    bundle = base._query_service().get_project_economy_overview_bundle()
    return render_template("views/project_economy_overview.html", projects=bundle["projects"], summary=bundle["summary"])
