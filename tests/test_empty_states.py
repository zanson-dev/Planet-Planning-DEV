from __future__ import annotations

from types import SimpleNamespace

from flask import render_template


def test_project_list_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/project"):
        html = render_template("views/project_list.html", project=[])

    assert "Inga projekt ännu" in html
    assert "Skapa projekt" in html
    assert "Projektlistan är tom" in html


def test_dashboards_list_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/dashboards"):
        html = render_template("dashboards/dashboards_list.html", dashboards=[])

    assert "Inga dashboards ännu" in html
    assert "Skapa dashboard" in html
    assert "färdigt exempel" in html


def test_clients_list_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/clients"):
        html = render_template("views/clients.html", clients=[], companies=[])

    assert "Inga klienter ännu" in html
    assert "Skapa första klienten" in html
    assert "Klientlistan är tom" in html


def test_companies_list_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/companies"):
        html = render_template("views/companies.html", companies=[], areas=[])

    assert "Inga företag ännu" in html
    assert "Skapa första företaget" in html
    assert "Företagslistan är tom" in html


def test_outgoing_invoices_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/invoices/outgoing"):
        html = render_template(
            "outgoing/list.html",
            invoices=[],
            invoice_mode="demo",
        )

    assert "Inga utgående fakturor ännu" in html
    assert "Skapa från projekt" in html
    assert "Invoice list is empty" in html


def test_hr_dashboard_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/hr"):
        html = render_template(
            "hr/dashboard.html",
            summary={
                "employees": 0,
                "leave_requests": 0,
                "time_entries": 0,
                "cases": 0,
                "documents": 0,
            },
        )

    assert "Ingen HR-data ännu" in html
    assert "Visa medarbetare" in html
    assert "Till projekt" in html


def test_project_details_empty_sections_render_helpful_next_steps(app_instance):
    project = SimpleNamespace(
        id=123,
        project="DEMO - Empty Project",
        name="DEMO - Empty Project",
        color="#4880ff",
        description="",
        client_id=None,
        raw=SimpleNamespace(diviation_exist=False),
    )

    with app_instance.test_request_context("/project/123/details"):
        html = render_template(
            "views/project_details.html",
            project=project,
            issues=[],
            diary_entries=[],
            deviations=[],
            project_documents=[],
            can_edit_invoice_approvers=False,
            users=[],
            invoice_approvers=None,
        )

    assert "Inga projektdokument ännu" in html
    assert "Koppla till tidsplan" in html
    assert "Inga ärenden ännu" in html
    assert "Öppna ärenden" in html
    assert "Inga dagboksnoteringar ännu" in html
    assert "Öppna dagbok" in html
    assert "Inga avvikelser ännu" in html
    assert "Öppna avvikelser" in html


def test_project_time_empty_state_renders_helpful_next_steps(app_instance):
    project = SimpleNamespace(
        id=123,
        project="DEMO - Empty Project",
        description="",
    )

    with app_instance.test_request_context("/project/123/time"):
        html = render_template(
            "views/project_time.html",
            project=project,
            time_entries=[],
            tasks=[],
            deviations=[],
        )

    assert "Inga tidrader ännu" in html
    assert "Registrera tid" in html
    assert "Visa dagbok" in html


def test_project_diary_empty_state_renders_helpful_next_steps(app_instance):
    project = SimpleNamespace(
        id=123,
        project="DEMO - Empty Project",
        description="",
    )

    with app_instance.test_request_context("/project/123/diary"):
        html = render_template(
            "views/project_diary.html",
            project=project,
            diary_entries=[],
        )

    assert "Inga dagboksnoteringar ännu" in html
    assert "Lägg till anteckning" in html
    assert "Visa tid" in html


def test_time_overview_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/time/overview"):
        html = render_template(
            "views/time_overview.html",
            time_entries=[],
        )

    assert "Inga tidregistreringar ännu" in html
    assert "Registrera tid" in html
    assert "Till projekt" in html


def test_time_entries_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/time"):
        html = render_template(
            "views/time_entries.html",
            time_entries=[],
            projects=[],
        )

    assert "Inga timmar registrerade ännu" in html
    assert "Registrera första raden" in html
    assert "Visa översikt" in html


def test_incoming_invoices_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/invoices/incoming"):
        html = render_template(
            "incoming/list.html",
            invoices=[],
            invoice_mode="demo",
            poll_stats=None,
        )

    assert "No incoming invoices yet" in html
    assert "Upload PDF" in html
    assert "Incoming invoice list is empty" in html


def test_project_economy_overview_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/economy/project-overview"):
        html = render_template(
            "views/project_economy_overview.html",
            projects=[],
            summary={
                "projects": 0,
                "incoming_pending_total": 0,
                "budget_total": 0,
                "incoming_approved_total": 0,
                "cost_estimate_total": 0,
                "outgoing_total": 0,
            },
        )

    assert "No active projects yet" in html
    assert "Go to projects" in html
    assert "Project economy is empty" in html


def test_economy_settings_accounts_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/settings/economy?tab=accounts"):
        html = render_template(
            "views/economy_settings.html",
            active_tab="accounts",
            accounts=[],
            accounts_active=[],
            acct_settings=SimpleNamespace(
                default_main_account=None,
                default_misc_account=None,
            ),
            mappings=[],
            cost_category_mappings=[],
            workflow_settings=SimpleNamespace(
                incoming_project_id_regex="",
                incoming_ceo_user_id=None,
            ),
            users=[],
        )

    assert "No accounts configured yet" in html
    assert "Add account" in html
    assert "Accounts list is empty" in html


def test_economy_settings_project_mapping_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/settings/economy?tab=project_mapping"):
        html = render_template(
            "views/economy_settings.html",
            active_tab="project_mapping",
            accounts=[],
            accounts_active=[],
            acct_settings=SimpleNamespace(
                default_main_account=None,
                default_misc_account=None,
            ),
            mappings=[],
            cost_category_mappings=[],
            workflow_settings=SimpleNamespace(
                incoming_project_id_regex="",
                incoming_ceo_user_id=None,
            ),
            users=[],
        )

    assert "No projects available for mapping" in html
    assert "Project mapping is empty" in html
    assert "No cost categories available yet" in html
    assert "Cost category mapping is empty" in html


def test_economy_pricing_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/settings/economy?tab=pricing"):
        html = render_template(
            "views/economy_pricing.html",
            role_pricing=[],
        )

    assert "No roles available for pricing yet" in html
    assert "Go to projects" in html
    assert "Pricing table is empty" in html


def test_economy_settings_workflow_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/settings/economy?tab=workflow"):
        html = render_template(
            "views/economy_settings.html",
            active_tab="workflow",
            accounts=[],
            accounts_active=[],
            acct_settings=SimpleNamespace(
                default_main_account=None,
                default_misc_account=None,
            ),
            mappings=[],
            cost_category_mappings=[],
            workflow_settings=SimpleNamespace(
                incoming_project_id_regex="",
                incoming_ceo_user_id=None,
            ),
            users=[],
        )

    assert "Workflow setup is not complete yet" in html
    assert "Incoming invoices" in html
    assert "Project economy" in html


def test_project_issues_empty_state_renders_helpful_next_steps(app_instance):
    project = SimpleNamespace(id=123, project="DEMO - Empty Project")

    with app_instance.test_request_context("/project/123/issues"):
        html = render_template(
            "views/project_issues.html",
            project=project,
            issues=[],
        )

    assert "Inga issues ännu" in html
    assert "Lägg till issue" in html
    assert "Visa tid" in html


def test_project_deviations_empty_state_renders_helpful_next_steps(app_instance):
    project = SimpleNamespace(id=123, project="DEMO - Empty Project")

    with app_instance.test_request_context("/project/123/deviations"):
        html = render_template(
            "views/project_deviations.html",
            project=project,
            deviations=[],
        )

    assert "Inga avvikelser ännu" in html
    assert "Lägg till avvikelse" in html
    assert "Visa issues" in html


def test_project_deviation_detail_empty_sections_render_helpful_next_steps(app_instance):
    project = SimpleNamespace(id=123, project="DEMO - Empty Project")
    deviation = SimpleNamespace(
        deviation_id=77,
        title="DEMO - Empty Deviation",
        created_at="2026-03-20 10:00:00",
        creator_name="demo_admin",
        impact="Extra tid",
        description="",
    )

    with app_instance.test_request_context("/project/123/deviations/77"):
        html = render_template(
            "views/project_deviation_detail.html",
            project=project,
            deviation=deviation,
            time_entries=[],
            notes=[],
        )

    assert "Ingen tid registrerad på avvikelsen ännu" in html
    assert "Registrera tid" in html
    assert "Inga anteckningar ännu" in html
    assert "Lägg till anteckning" in html


def test_system_timers_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/system/timers"):
        html = render_template(
            "views/system_timers.html",
            timers=[],
            day_choices=[],
        )

    assert "No timers configured yet" in html
    assert "Open health" in html
    assert "Go to projects" in html


def test_client_economy_overview_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/clients/economy"):
        html = render_template(
            "views/client_economy_overview.html",
            contract_stats=SimpleNamespace(
                total_contract_value=0,
                contract_count=0,
                active_contracts=0,
                expiring_90=0,
            ),
            pipeline_stats=SimpleNamespace(
                pipeline_total=0,
                opportunity_count=0,
                pipeline_weighted=0,
                by_stage={},
            ),
            client_rows=[],
            opportunities=[],
        )

    assert "Ingen klientekonomi ännu" in html
    assert "Visa klienter" in html
    assert "Klientekonomin är tom" in html
    assert "Inga pipeline-steg registrerade ännu" in html


def test_contacts_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/contacts"):
        html = render_template(
            "views/contacts.html",
            contacts=[],
            clients=[],
            companies=[],
            primary_count=0,
            decision_makers=0,
        )

    assert "Inga kontakter ännu" in html
    assert "Skapa kontakt" in html
    assert "Kontaktlistan är tom" in html


def test_contracts_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/contracts"):
        html = render_template(
            "views/contracts.html",
            contracts=[],
            clients=[],
            companies=[],
            upcoming_renewals=[],
            today="2026-03-20",
            stats=SimpleNamespace(
                total_contract_value=0,
                active_contracts=0,
                expiring_90=0,
                contract_count=0,
            ),
        )

    assert "Inga avtal ännu" in html
    assert "Skapa avtal" in html
    assert "Avtalslistan är tom" in html


def test_team_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/team"):
        html = render_template(
            "views/team.html",
            teams=[],
        )

    assert "Inga team ännu" in html
    assert "Skapa team" in html
    assert "Teamlistan är tom" in html


def test_admin_users_empty_state_renders_helpful_next_steps(app_instance):
    with app_instance.test_request_context("/admin/users"):
        html = render_template(
            "views/admin_users.html",
            users=[],
            roles=[],
        )

    assert "No users found yet" in html
    assert "Create user" in html
    assert "User list is empty" in html
