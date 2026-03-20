from __future__ import annotations

from flask import Response, render_template, request

from utils.auth import login_required
from utils.decorators import require_permission
from views.clients import manage_clients_views as base


@base.manage_clients_bp.route("/contracts", methods=["GET"])
@login_required
def contracts_view():
    bundle = base._crm_manage_query_service().get_contracts_view_bundle()
    return render_template(
        "views/contracts.html",
        contracts=bundle["contracts"],
        upcoming_renewals=bundle["upcoming_renewals"],
        stats=bundle["stats"],
        today=bundle["today"],
        created=(request.args.get("created") == "1"),
        updated=(request.args.get("updated") == "1"),
        deleted=(request.args.get("deleted") == "1"),
        error=request.args.get("error") or "",
        clients=bundle["clients"],
        companies=bundle["companies"],
    )


@base.manage_clients_bp.route("/contacts", methods=["GET"])
@login_required
def contacts_view():
    bundle = base._crm_manage_query_service().get_contacts_view_bundle()
    return render_template(
        "views/contacts.html",
        contacts=bundle["contacts"],
        primary_count=bundle["primary_count"],
        decision_makers=bundle["decision_makers"],
        created=(request.args.get("created") == "1"),
        updated=(request.args.get("updated") == "1"),
        deleted=(request.args.get("deleted") == "1"),
        error=request.args.get("error") or "",
        clients=bundle["clients"],
        companies=bundle["companies"],
    )


@base.manage_clients_bp.route("/clients/economy", methods=["GET"])
@login_required
def client_economy_overview_view():
    bundle = base._crm_manage_query_service().get_client_economy_bundle()
    return render_template(
        "views/client_economy_overview.html",
        contract_stats=bundle["contract_stats"],
        pipeline_stats=bundle["pipeline_stats"],
        client_rows=bundle["client_rows"],
        contracts=bundle["contracts"],
        opportunities=bundle["opportunities"],
        today=bundle["today"],
    )


@base.manage_clients_bp.route("/clients/reports", methods=["GET"])
@login_required
def client_reports_view():
    client_id = base._crm_manage_query_service()._to_int(request.args.get("client_id"))
    stage = (request.args.get("stage") or "").strip() or None
    bundle = base._crm_manage_query_service().get_client_reports_bundle(client_id=client_id, stage=stage)
    return render_template(
        "views/client_reports.html",
        opportunities=bundle["opportunities"],
        contracts=bundle["contracts"],
        pipeline_stats=bundle["pipeline_stats"],
        selected_client_id=bundle["selected_client_id"],
        selected_stage=bundle["selected_stage"],
        created=(request.args.get("created") == "1"),
        updated=(request.args.get("updated") == "1"),
        deleted=(request.args.get("deleted") == "1"),
        error=request.args.get("error") or "",
        clients=bundle["clients"],
        companies=bundle["companies"],
    )


@base.manage_clients_bp.route("/clients/reports/export.csv", methods=["GET"])
@require_permission("CLIENT_REPORT_EXPORT")
def client_reports_export_csv():
    client_id = base._crm_manage_query_service()._to_int(request.args.get("client_id"))
    stage = (request.args.get("stage") or "").strip() or None
    return Response(
        base._crm_manage_query_service().get_client_reports_export_csv(client_id=client_id, stage=stage),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=client_pipeline_report.csv"},
    )


@base.manage_clients_bp.route("/clients/settings", methods=["GET"])
@login_required
def client_settings_view():
    bundle = base._crm_manage_query_service().get_client_settings_bundle()
    return render_template(
        "views/client_settings.html",
        settings=bundle["settings"],
        saved=(request.args.get("saved") == "1"),
    )
