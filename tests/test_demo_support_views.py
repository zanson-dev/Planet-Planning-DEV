from __future__ import annotations

import sqlite3

from scripts import demo_data


def test_demo_admin_can_reach_support_views_and_see_expected_content(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["users"] == 1
    assert demo_seeded["contacts"] == 2
    assert demo_seeded["contracts"] == 2
    assert demo_seeded["opportunities"] == 2

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    contacts_page = client.get("/contacts")
    assert contacts_page.status_code == 200
    assert "Contact Command Deck".encode("utf-8") in contacts_page.data
    assert "Contact and stakeholder orchestration".encode("utf-8") in contacts_page.data
    assert "Skapa kontakt".encode("utf-8") in contacts_page.data
    assert "DEMO Kontakt Anna Andersson".encode("utf-8") in contacts_page.data
    assert "DEMO Kontakt Erik Berg".encode("utf-8") in contacts_page.data

    contracts_page = client.get("/contracts")
    assert contracts_page.status_code == 200
    assert "Contract Command Deck".encode("utf-8") in contracts_page.data
    assert "Contract and renewal orchestration".encode("utf-8") in contracts_page.data
    assert "Skapa nytt avtal".encode("utf-8") in contracts_page.data
    assert "DEMO Ramavtal VS installation".encode("utf-8") in contracts_page.data
    assert "DEMO Serviceavtal Fastighet".encode("utf-8") in contracts_page.data

    client_economy_page = client.get("/clients/economy")
    assert client_economy_page.status_code == 200
    assert "Klientekonomi - översikt".encode("utf-8") in client_economy_page.data
    assert "Kundvärde per klient".encode("utf-8") in client_economy_page.data
    assert "Pipeline per steg".encode("utf-8") in client_economy_page.data
    assert "DEMO Pipeline Sjukhus Etapp 2".encode("utf-8") in client_economy_page.data
    assert "DEMO Klient Anna Andersson".encode("utf-8") in client_economy_page.data

    client_reports_page = client.get("/clients/reports")
    assert client_reports_page.status_code == 200
    assert "Client Report Command Deck".encode("utf-8") in client_reports_page.data
    assert "Pipeline and export orchestration".encode("utf-8") in client_reports_page.data
    assert "DEMO Pipeline Sjukhus Etapp 2".encode("utf-8") in client_reports_page.data
    assert "DEMO Pipeline Driftcenter".encode("utf-8") in client_reports_page.data
    assert "Kontraktsöversikt".encode("utf-8") in client_reports_page.data
    assert "DEMO Ramavtal VS installation".encode("utf-8") in client_reports_page.data

    filtered_reports_page = client.get("/clients/reports?stage=proposal")
    assert filtered_reports_page.status_code == 200
    assert "DEMO Pipeline Sjukhus Etapp 2".encode("utf-8") in filtered_reports_page.data
    assert "DEMO Pipeline Driftcenter".encode("utf-8") not in filtered_reports_page.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        anna_row = conn.execute(
            "SELECT client_id FROM clientlist WHERE fullname = ?",
            ("DEMO Klient Anna Andersson",),
        ).fetchone()

    assert anna_row is not None
    anna_client_id = int(anna_row[0])

    client_filtered_reports_page = client.get(f"/clients/reports?client_id={anna_client_id}")
    assert client_filtered_reports_page.status_code == 200
    assert "DEMO Pipeline Sjukhus Etapp 2".encode("utf-8") in client_filtered_reports_page.data
    assert "DEMO Pipeline Driftcenter".encode("utf-8") not in client_filtered_reports_page.data
    assert "DEMO Ramavtal VS installation".encode("utf-8") in client_filtered_reports_page.data
    assert "DEMO Serviceavtal Fastighet".encode("utf-8") not in client_filtered_reports_page.data

    export_csv = client.get("/clients/reports/export.csv")
    assert export_csv.status_code == 200
    assert b"project_name,client_name,company_name,stage,probability" in export_csv.data
    assert b"DEMO Pipeline Sjukhus Etapp 2" in export_csv.data

    filtered_export_csv = client.get(f"/clients/reports/export.csv?client_id={anna_client_id}")
    assert filtered_export_csv.status_code == 200
    assert b"DEMO Pipeline Sjukhus Etapp 2" in filtered_export_csv.data
    assert b"DEMO Pipeline Driftcenter" not in filtered_export_csv.data

    system_timers_page = client.get("/system/timers")
    assert system_timers_page.status_code == 200
    assert "System Timer Command Deck".encode("utf-8") in system_timers_page.data
    assert "Background job orchestration".encode("utf-8") in system_timers_page.data

    team_page = client.get("/team")
    assert team_page.status_code == 200
    assert "Team Command Deck".encode("utf-8") in team_page.data
    assert "Team and area orchestration".encode("utf-8") in team_page.data
    assert "Skapa team".encode("utf-8") in team_page.data

    admin_users_page = client.get("/admin/users")
    assert admin_users_page.status_code == 200
    assert "User Command Registry".encode("utf-8") in admin_users_page.data
    assert "Admin Control Surface".encode("utf-8") in admin_users_page.data
    assert b"demo_admin" in admin_users_page.data
