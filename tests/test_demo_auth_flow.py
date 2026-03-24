from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_seeded_login_flow_reaches_protected_project_view(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["users"] == 1
    assert demo_seeded["projects"] >= 1

    client = app_instance.test_client()
    response = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/project")

    with client.session_transaction() as session:
        assert session["user"]["username"] == "demo_admin"
        assert "ADMIN" in session["roles"]

    protected = client.get("/project")
    assert protected.status_code == 200
    assert b"DEMO -" in protected.data
    assert "Demoläge aktivt".encode("utf-8") in protected.data
    assert b'href="/hr"' in protected.data
    assert b'href="/dashboards"' in protected.data
    assert "Ekonomisk Översikt".encode("utf-8") in protected.data
    assert "Kundhantering".encode("utf-8") in protected.data
    assert "Börja i projektlistan".encode("utf-8") in protected.data
    assert "Välj ett seedat projekt".encode("utf-8") in protected.data

<<<<<<< Updated upstream
    assert "PPP context actions (safe)".encode("utf-8") in protected.data
    assert b"data-action=\"ppp_summarize\"" in protected.data
    assert b"data-action=\"ppp_risks\"" in protected.data
    assert b"data-action=\"ppp_checklist\"" in protected.data

=======
>>>>>>> Stashed changes
    with sqlite3.connect(demo_data.DB_FILE) as conn:
        row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()

    assert row is not None
    project_id = int(row[0])

    project_details = client.get(f"/project/{project_id}/details")
    assert project_details.status_code == 200
    assert "Visa projektets nästa steg".encode("utf-8") in project_details.data
    assert "tidsplan, ekonomi, ärenden och dagbok".encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/schedule"'.encode("utf-8") in project_details.data
    assert "Projektets dokumentyta".encode("utf-8") in project_details.data
    assert "A-101 Plan 01 Samordning".encode("utf-8") in project_details.data
    assert "Autodesk ACC-motsvarighet".encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/structure"'.encode("utf-8") in project_details.data
<<<<<<< Updated upstream
    assert f'href="/project/{project_id}/corporate"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/contract"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/procurement"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/production"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/quality"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/risks"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/wbs"'.encode("utf-8") in project_details.data
=======
    assert f'href="/project/{project_id}/contract"'.encode("utf-8") in project_details.data
    assert f'href="/project/{project_id}/procurement"'.encode("utf-8") in project_details.data
>>>>>>> Stashed changes
    assert f'href="/project/{project_id}/documents"'.encode("utf-8") in project_details.data

    project_structure = client.get(f"/project/{project_id}/structure")
    assert project_structure.status_code == 200
    assert "Project Structure".encode("utf-8") in project_structure.data
    assert "Bolagsnivå och portfölj".encode("utf-8") in project_structure.data
    assert "Projektets huvuddomäner".encode("utf-8") in project_structure.data
    assert "Relaterade avtal".encode("utf-8") in project_structure.data
    assert "Building Sweden".encode("utf-8") in project_structure.data
    assert "DEMO Ramavtal VS installation".encode("utf-8") in project_structure.data
<<<<<<< Updated upstream
    assert f'href="/project/{project_id}/corporate"'.encode("utf-8") in project_structure.data
    assert f'href="/project/{project_id}/wbs"'.encode("utf-8") in project_structure.data

    project_corporate = client.get(f"/project/{project_id}/corporate")
    assert project_corporate.status_code == 200
    assert "Affärskontext".encode("utf-8") in project_corporate.data
    assert "Bolags- och portföljhierarki".encode("utf-8") in project_corporate.data
    assert "Hur portföljen knyter an till projektets andra ytor".encode("utf-8") in project_corporate.data
    assert "Residential Portfolio".encode("utf-8") in project_corporate.data
    assert "Business Area Manager".encode("utf-8") in project_corporate.data

    project_wbs = client.get(f"/project/{project_id}/wbs")
    assert project_wbs.status_code == 200
    assert "Nedbrytningsöversikt".encode("utf-8") in project_wbs.data
    assert "Fas, delområde, work package och aktivitet".encode("utf-8") in project_wbs.data
    assert "Tid och utförande per paket".encode("utf-8") in project_wbs.data
    assert "WP-01".encode("utf-8") in project_wbs.data
=======
>>>>>>> Stashed changes

    project_contract = client.get(f"/project/{project_id}/contract")
    assert project_contract.status_code == 200
    assert "Contract & Governance".encode("utf-8") in project_contract.data
    assert "Projektets ansvarskedja".encode("utf-8") in project_contract.data
    assert "Relaterade avtal".encode("utf-8") in project_contract.data
    assert "DEMO Ramavtal VS installation".encode("utf-8") in project_contract.data

    project_procurement = client.get(f"/project/{project_id}/procurement")
    assert project_procurement.status_code == 200
    assert "Procurement".encode("utf-8") in project_procurement.data
    assert "Projektets procurementyta".encode("utf-8") in project_procurement.data
    assert "DEMO Incoming Pending Leverantor AB".encode("utf-8") in project_procurement.data
    assert "Awaiting project approval and account mapping".encode("utf-8") in project_procurement.data
<<<<<<< Updated upstream
    assert "Inköpsordrar och release".encode("utf-8") in project_procurement.data
    assert "UE och produktionskoppling".encode("utf-8") in project_procurement.data
    assert "ÄTA och ändringsstyrning".encode("utf-8") in project_procurement.data
    assert "ATA-2403".encode("utf-8") in project_procurement.data
    assert "PO-2401".encode("utf-8") in project_procurement.data

    project_production = client.get(f"/project/{project_id}/production")
    assert project_production.status_code == 200
    assert "Produktionsöversikt".encode("utf-8") in project_production.data
    assert "Dagliga produktionsrapporter".encode("utf-8") in project_production.data
    assert "Utförande och kontroll".encode("utf-8") in project_production.data
    assert "Produktionsflöden".encode("utf-8") in project_production.data
    assert "Daglig produktionskontroll".encode("utf-8") in project_production.data
    assert "3.5h logged".encode("utf-8") in project_production.data
    assert "Mobile companion i produktionen".encode("utf-8") in project_production.data
    assert "Work order assigned".encode("utf-8") in project_production.data
    assert "Time entry created".encode("utf-8") in project_production.data
=======
>>>>>>> Stashed changes

    project_resources = client.get(f"/project/{project_id}/resources")
    assert project_resources.status_code == 200
    assert "Resources".encode("utf-8") in project_resources.data
    assert "Projektbemanning".encode("utf-8") in project_resources.data
    assert "Tower Crane KC-12".encode("utf-8") in project_resources.data
    assert "VS installation package".encode("utf-8") in project_resources.data

<<<<<<< Updated upstream
    project_risks = client.get(f"/project/{project_id}/risks")
    assert project_risks.status_code == 200
    assert "Risköversikt".encode("utf-8") in project_risks.data
    assert "Projektets riskregister".encode("utf-8") in project_risks.data
    assert "Triggers & Mitigations".encode("utf-8") in project_risks.data
    assert "Risksignaler från projektets andra ytor".encode("utf-8") in project_risks.data
    assert "Kabelomdragning kan ge ÄTA och tidplanstapp".encode("utf-8") in project_risks.data
    assert "PO-2402 väntar på approval och account mapping".encode("utf-8") in project_risks.data

    project_reporting = client.get(f"/project/{project_id}/reporting")
    assert project_reporting.status_code == 200
    assert "Projekt-KPI:er".encode("utf-8") in project_reporting.data
    assert "Väntande beslut".encode("utf-8") in project_reporting.data
    assert "Senaste aktivitet".encode("utf-8") in project_reporting.data
    assert "Project Command Center".encode("utf-8") in project_reporting.data
    assert "Incoming invoice approval".encode("utf-8") in project_reporting.data
    assert "3.5h logged on extra cable routing".encode("utf-8") in project_reporting.data

    project_quality = client.get(f"/project/{project_id}/quality")
    assert project_quality.status_code == 200
    assert "Quality & Safety".encode("utf-8") in project_quality.data
    assert "Kvalitetsöversikt".encode("utf-8") in project_quality.data
    assert "Aktiva kvalitetsärenden".encode("utf-8") in project_quality.data
    assert "Avvikelser och korrigerande åtgärder".encode("utf-8") in project_quality.data

    project_time = client.get(f"/project/{project_id}/time")
    assert project_time.status_code == 200
    assert "Mobile companion i tidflödet".encode("utf-8") in project_time.data
    assert "Work order assigned".encode("utf-8") in project_time.data
    assert "Time entry created".encode("utf-8") in project_time.data

=======
>>>>>>> Stashed changes
    project_documents = client.get(f"/project/{project_id}/documents")
    assert project_documents.status_code == 200
    assert "Revisioner och approvals".encode("utf-8") in project_documents.data
    assert "Produktionsgodkand av projektledning".encode("utf-8") in project_documents.data
    assert "Samgranskad med installation och VS".encode("utf-8") in project_documents.data
    assert "Revisionslogg".encode("utf-8") in project_documents.data
<<<<<<< Updated upstream
    assert "Ritningar, modeller och arbetsdokument".encode("utf-8") in project_documents.data
    assert "Approval gates och release-steg".encode("utf-8") in project_documents.data
    assert "Production release".encode("utf-8") in project_documents.data
=======
>>>>>>> Stashed changes
    assert "Godkand for produktion efter platsmote".encode("utf-8") in project_documents.data
    assert "Koppling till genomförande".encode("utf-8") in project_documents.data
