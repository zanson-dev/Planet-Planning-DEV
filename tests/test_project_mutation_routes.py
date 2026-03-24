from __future__ import annotations

<<<<<<< Updated upstream
from io import BytesIO
import sqlite3
from pathlib import Path
=======
import sqlite3
>>>>>>> Stashed changes

from scripts import demo_data


def test_demo_admin_can_use_refactored_project_mutation_routes(app_instance, demo_seeded, auth_form_post, session_csrf_headers):
    assert demo_seeded["projects"] >= 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302
    csrf_headers = session_csrf_headers(client)

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
        deviation_row = conn.execute(
            "SELECT deviation_id FROM project_deviation WHERE title = ?",
            (demo_data.DEMO_PROJECT_DEVIATION["title"],),
        ).fetchone()

    assert project_row is not None
    assert deviation_row is not None
    project_id = int(project_row[0])
    deviation_id = int(deviation_row[0])

    issue_title = "Route Refactor Issue"
    issue_create = client.post(
        f"/projects/active/{project_id}/issues/data",
        json={"title": issue_title, "description": "Created through refactored route"},
        headers=csrf_headers,
    )
    assert issue_create.status_code == 200
    assert issue_create.get_json()["status"] == "success"

    issues_data = client.get(f"/projects/active/{project_id}/issues/data")
    assert issues_data.status_code == 200
    issues_payload = issues_data.get_json()
    assert issues_payload is not None
    assert any(issue["issue_title"] == issue_title for issue in issues_payload["issues"])

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        issue_row = conn.execute(
            "SELECT issue_id FROM issues WHERE issue_title = ? ORDER BY issue_id DESC LIMIT 1",
            (issue_title,),
        ).fetchone()
    assert issue_row is not None
    issue_id = int(issue_row[0])

    issue_delete = client.delete(f"/projects/active/{project_id}/issues/{issue_id}", headers=csrf_headers)
    assert issue_delete.status_code == 200
    assert issue_delete.get_json()["deleted_id"] == issue_id

    note_create = client.post(
        f"/projects/active/{project_id}/deviations/{deviation_id}/notes",
        json={"note": "Route Refactor Note"},
        headers=csrf_headers,
    )
    assert note_create.status_code == 201
    note_payload = note_create.get_json()
    assert note_payload is not None
    note_id = int(note_payload["note"]["note_id"])

    note_delete = client.delete(
        f"/projects/active/{project_id}/deviations/{deviation_id}/notes/{note_id}",
        headers=csrf_headers,
    )
    assert note_delete.status_code == 200
    assert note_delete.get_json()["deleted_id"] == note_id

    time_create = client.post(
        f"/projects/active/{project_id}/time-entries",
        json={"entry_date": "2026-03-20", "hours": 2.5, "notes": "Route Refactor Time"},
        headers=csrf_headers,
    )
    assert time_create.status_code == 201
    time_payload = time_create.get_json()
    assert time_payload is not None
    time_entry_id = int(time_payload["entry"]["id"])
    assert time_payload["entry"]["notes"] == "Route Refactor Time"

    time_delete = client.delete(f"/projects/active/time-entries/{time_entry_id}", headers=csrf_headers)
    assert time_delete.status_code == 200
    assert time_delete.get_json()["deleted_id"] == time_entry_id

    diary_create = client.post(
        f"/projects/active/{project_id}/diary",
        json={
            "entry_date": "2026-03-20",
            "headline": "Route Refactor Diary",
            "progress_notes": "Progress via refactored route",
            "blockers": "None",
        },
        headers=csrf_headers,
    )
    assert diary_create.status_code == 201
    diary_payload = diary_create.get_json()
    assert diary_payload is not None
    diary_id = int(diary_payload["entry"]["id"])
    assert diary_payload["entry"]["headline"] == "Route Refactor Diary"

    diary_delete = client.delete(f"/projects/active/diary/{diary_id}", headers=csrf_headers)
    assert diary_delete.status_code == 200
    assert diary_delete.get_json()["deleted_id"] == diary_id

    schedule_create = client.post(
        f"/projects/active/{project_id}/schedule/tasks",
        json={
            "name": "Route Refactor Task",
            "start": "2026-03-20",
            "end": "2026-03-22",
            "progress": 10,
        },
        headers=csrf_headers,
    )
    assert schedule_create.status_code == 201
    schedule_payload = schedule_create.get_json()
    assert schedule_payload is not None
    task_id = int(schedule_payload["task"]["id"])

    schedule_update = client.put(
        f"/projects/active/schedule/tasks/{task_id}",
        json={"name": "Route Refactor Task Updated", "progress": 40},
        headers=csrf_headers,
    )
    assert schedule_update.status_code == 200
    assert schedule_update.get_json()["task"]["name"] == "Route Refactor Task Updated"

    schedule_delete = client.delete(
        f"/projects/active/schedule/tasks/{task_id}",
        headers=csrf_headers,
    )
    assert schedule_delete.status_code == 200
<<<<<<< Updated upstream


def test_demo_admin_can_create_project_risk(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    risks_page = client.get(f"/project/{project_id}/risks")
    assert risks_page.status_code == 200
    html = risks_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/risks",
        data={
            "csrf_token": csrf_token,
            "title": "Route Refactor Risk",
            "category": "Execution / Delivery",
            "severity": "High",
            "status": "Open",
            "owner": "Project Manager",
            "linked_flow": "Reporting / Quality",
            "trigger": "Coordination window slips",
            "mitigation": "Weekly follow-up and release gate",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Route Refactor Risk" in create.data


def test_demo_admin_can_create_project_document(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    documents_page = client.get(f"/project/{project_id}/documents")
    assert documents_page.status_code == 200
    html = documents_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/documents",
        data={
            "csrf_token": csrf_token,
            "kind": "Ritning",
            "title": "Route Refactor Drawing",
            "revision": "Rev C",
            "status": "Approved",
            "approval": "Production release",
            "linked_area": "Zon C / El",
            "source": "Project workspace",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Route Refactor Drawing" in create.data


def test_demo_admin_can_create_project_change_order(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement",
        data={
            "csrf_token": csrf_token,
            "reference": "CO-TEST-1",
            "title": "Route Refactor Change",
            "source": "Site coordination",
            "status": "draft",
            "value": "12500",
            "impact": "Pending customer pricing and margin review",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Route Refactor Change" in create.data


def test_project_supplier_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Route Refactor Supplier",
            "signal_type": "UE coordination",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Confirm release slot with supplier and UE",
            "impact": "Affects production sequence in zone C",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Supplier Signals" in create.data
    assert b"Route Refactor Supplier" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Supplier signals" in reporting.data
    assert b"Supplier alignment" in reporting.data
    assert b"Route Refactor Supplier" in reporting.data


def test_demo_admin_can_create_project_production_checklist(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    production_page = client.get(f"/project/{project_id}/production")
    assert production_page.status_code == 200
    html = production_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/production",
        data={
            "csrf_token": csrf_token,
            "area": "Zon C / Stomme",
            "checklist": "Route Refactor Checklist",
            "status": "Planned",
            "owner": "Site Manager",
            "next_step": "Review in production meeting",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Route Refactor Checklist" in create.data
    assert "Mobile companion i produktionen".encode("utf-8") in create.data
    assert b"Work order assigned" in create.data


def test_project_reporting_reflects_new_enterprise_slice_mutations(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    def _token(path: str) -> str:
        page = client.get(path)
        assert page.status_code == 200
        html = page.get_data(as_text=True)
        token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
        assert token_match is not None
        return token_match.group(1)

    client.post(
        f"/project/{project_id}/risks",
        data={
            "csrf_token": _token(f"/project/{project_id}/risks"),
            "title": "Reporting Risk Signal",
            "category": "Execution / Delivery",
            "severity": "High",
            "status": "Open",
            "owner": "Project Manager",
            "linked_flow": "Reporting / Quality",
            "trigger": "Late release",
            "mitigation": "Escalate in weekly review",
        },
        follow_redirects=True,
    )
    client.post(
        f"/project/{project_id}/documents",
        data={
            "csrf_token": _token(f"/project/{project_id}/documents"),
            "kind": "Dokument",
            "title": "Reporting Document Signal",
            "revision": "Rev A",
            "status": "Shared",
            "approval": "Pending review",
            "linked_area": "Project workspace",
            "source": "Project workspace",
        },
        follow_redirects=True,
    )
    client.post(
        f"/project/{project_id}/procurement",
        data={
            "csrf_token": _token(f"/project/{project_id}/procurement"),
            "reference": "CO-REP-1",
            "title": "Reporting Change Signal",
            "source": "Site coordination",
            "status": "draft",
            "value": "10000",
            "impact": "Pending customer review",
        },
        follow_redirects=True,
    )
    client.post(
        f"/project/{project_id}/production",
        data={
            "csrf_token": _token(f"/project/{project_id}/production"),
            "area": "Zon D / El",
            "checklist": "Reporting Production Signal",
            "status": "Planned",
            "owner": "Site Manager",
            "next_step": "Review in production meeting",
        },
        follow_redirects=True,
    )

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Open risks" in reporting.data
    assert b"Change orders" in reporting.data
    assert b"Production checklists" in reporting.data
    assert "Release- och genomförandeberedskap".encode("utf-8") in reporting.data
    assert b"Document release" in reporting.data
    assert b"Production controls" in reporting.data
    assert b"Risk pressure" in reporting.data
    assert "Mobile companion till webbuppföljning".encode("utf-8") in reporting.data
    assert b"Work order assigned" in reporting.data
    assert b"Time entry created" in reporting.data
    assert b"Reporting Risk Signal" in reporting.data
    assert b"Reporting Document Signal" in reporting.data
    assert b"Reporting Change Signal" in reporting.data
    assert b"Reporting Production Signal" in reporting.data


def test_project_change_order_flows_into_economy_overview(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement",
        data={
            "csrf_token": csrf_token,
            "reference": "CO-ECO-1",
            "title": "Economy Change Signal",
            "source": "Commercial follow-up",
            "status": "draft",
            "value": "22000",
            "impact": "Needs pricing decision",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    economy = client.get("/projects/active/economy")
    assert economy.status_code == 200
    assert b"Change orders" in economy.data
    assert b"Change order value" in economy.data
    assert b"22000.00" in economy.data


def test_project_risk_flows_into_economy_overview(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    risks_page = client.get(f"/project/{project_id}/risks")
    assert risks_page.status_code == 200
    html = risks_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/risks",
        data={
            "csrf_token": csrf_token,
            "title": "Economy Risk Signal",
            "category": "Commercial / Delivery",
            "severity": "High",
            "status": "Open",
            "owner": "Project Manager",
            "linked_flow": "Economy / Reporting",
            "trigger": "Margin pressure",
            "mitigation": "Escalate to weekly steering",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    economy = client.get("/projects/active/economy")
    assert economy.status_code == 200
    assert b"Risks" in economy.data
    assert b"Open risks" in economy.data


def test_project_supplier_signal_flows_into_economy_overview(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Economy Supplier Signal",
            "signal_type": "Supplier alignment",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Close in weekly supplier forum",
            "impact": "Affects procurement and production readiness",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    economy = client.get("/projects/active/economy")
    assert economy.status_code == 200
    assert b"Supplier signals" in economy.data
    assert b"Open supplier signals" in economy.data


def test_project_supplier_signal_flows_into_production_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Production Supplier Signal",
            "signal_type": "UE coordination",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Sync UE with production workfront",
            "impact": "Affects production sequencing in next window",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    production = client.get(f"/project/{project_id}/production")
    assert production.status_code == 200
    assert b"Supplier signals" in production.data
    assert b"Open supplier signals" in production.data
    assert b"Supplier / UE alignment" in production.data
    assert b"Production Supplier Signal" in production.data


def test_project_supplier_signal_flows_into_quality_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Quality Supplier Signal",
            "signal_type": "Supplier alignment",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Resolve supplier quality gate",
            "impact": "Affects quality and delivery controls",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    quality = client.get(f"/project/{project_id}/quality")
    assert quality.status_code == 200
    assert b"Supplier signals" in quality.data
    assert b"Open supplier signals" in quality.data
    assert b"Supplier / UE alignment" in quality.data
    assert b"Quality Supplier Signal" in quality.data


def test_project_supplier_signal_flows_into_risks_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Risk Supplier Signal",
            "signal_type": "Supplier alignment",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Escalate in next risk forum",
            "impact": "Risk readiness watch for upcoming delivery window",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    risks = client.get(f"/project/{project_id}/risks")
    assert risks.status_code == 200
    assert b"Supplier signals" in risks.data
    assert b"Open supplier signals" in risks.data
    assert b"Supplier / UE alignment" in risks.data
    assert b"Risk Supplier Signal" in risks.data


def test_project_supplier_signal_flows_into_schedule_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Schedule Supplier Signal",
            "signal_type": "UE coordination",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Coordinate with weekly lookahead board",
            "impact": "Affects sequencing and resource locking in planning",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    schedule = client.get(f"/project/{project_id}/schedule")
    assert schedule.status_code == 200
    assert b"Supplier signals" in schedule.data
    assert b"Open supplier signals" in schedule.data
    assert b"UE coordination" in schedule.data
    assert b"Schedule Supplier Signal" in schedule.data


def test_project_supplier_signal_flows_into_resources_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    procurement_page = client.get(f"/project/{project_id}/procurement")
    assert procurement_page.status_code == 200
    html = procurement_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/procurement/supplier",
        data={
            "csrf_token": csrf_token,
            "supplier": "Resources Supplier Signal",
            "signal_type": "Supplier alignment",
            "status": "Open",
            "owner": "Procurement Lead",
            "next_step": "Coordinate with resource coordinator",
            "impact": "Affects staffing and machine mobilization",
            "source": "Project procurement / Supplier signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    resources = client.get(f"/project/{project_id}/resources")
    assert resources.status_code == 200
    assert b"Supplier signals" in resources.data
    assert b"Open supplier signals" in resources.data
    assert b"Supplier / UE alignment" in resources.data
    assert b"Resources Supplier Signal" in resources.data


def test_project_production_checklist_flows_into_quality_view(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    production_page = client.get(f"/project/{project_id}/production")
    assert production_page.status_code == 200
    html = production_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/production",
        data={
            "csrf_token": csrf_token,
            "area": "Zon E / Betong",
            "checklist": "Quality Signal Checklist",
            "status": "Completed",
            "owner": "Site Manager",
            "next_step": "Review in quality round",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200

    quality = client.get(f"/project/{project_id}/quality")
    assert quality.status_code == 200
    assert "Produktionschecklistor i kvalitetsuppföljningen".encode("utf-8") in quality.data
    assert b"Quality Signal Checklist" in quality.data


def test_project_quality_observation_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    quality_page = client.get(f"/project/{project_id}/quality")
    assert quality_page.status_code == 200
    html = quality_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/quality",
        data={
            "csrf_token": csrf_token,
            "area": "Zon F / El",
            "title": "Quality Observation Route Signal",
            "severity": "High",
            "status": "Open",
            "owner": "Quality Lead",
            "linked_flow": "Quality / Reporting",
            "note": "Needs closure in weekly quality round",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Quality Observation Route Signal" in create.data
    assert b"Quality Observations" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Open quality items" in reporting.data
    assert b"Quality Observation Route Signal" in reporting.data


def test_project_resource_request_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    resources_page = client.get(f"/project/{project_id}/resources")
    assert resources_page.status_code == 200
    html = resources_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/resources",
        data={
            "csrf_token": csrf_token,
            "request_type": "Machine",
            "title": "Resource Request Route Signal",
            "status": "Pending",
            "owner": "Site Manager",
            "needed_by": "2026-03-30",
            "source": "Production / Planning",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Resource Request Route Signal" in create.data
    assert b"Resource Requests" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Resource requests" in reporting.data
    assert b"Resource mobilization" in reporting.data
    assert b"Resource readiness" in reporting.data
    assert b"Resource Request Route Signal" in reporting.data


def test_project_contract_decision_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    contract_page = client.get(f"/project/{project_id}/contract")
    assert contract_page.status_code == 200
    html = contract_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/contract",
        data={
            "csrf_token": csrf_token,
            "title": "Contract Decision Route Signal",
            "status": "Pending approval",
            "owner": "Project Manager",
            "due_date": "2026-03-31",
            "impact": "Must close before next steering checkpoint",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Contract Decision Route Signal" in create.data
    assert b"Contract Decisions" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Contract decisions" in reporting.data
    assert b"Contract governance" in reporting.data
    assert b"Contract Decision Route Signal" in reporting.data


def test_project_corporate_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    corporate_page = client.get(f"/project/{project_id}/corporate")
    assert corporate_page.status_code == 200
    html = corporate_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/corporate",
        data={
            "csrf_token": csrf_token,
            "title": "Corporate Signal Route Signal",
            "status": "Open",
            "owner": "Portfolio Manager",
            "linked_level": "Portfolio / Region",
            "note": "Needs alignment before next portfolio checkpoint",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Corporate Signal Route Signal" in create.data
    assert b"Corporate Signals" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Corporate signals" in reporting.data
    assert b"Corporate alignment" in reporting.data
    assert b"Corporate Signal Route Signal" in reporting.data


def test_project_wbs_entry_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    wbs_page = client.get(f"/project/{project_id}/wbs")
    assert wbs_page.status_code == 200
    html = wbs_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/wbs",
        data={
            "csrf_token": csrf_token,
            "phase": "Execution",
            "sub_area": "Installation",
            "work_package": "WP-ROUTE-1",
            "activity": "WBS Entry Route Signal",
            "status": "Planned",
            "progress": "15",
            "start_date": "2026-04-01",
            "end_date": "2026-04-03",
            "owner": "Planning Lead",
            "source": "WBS / Reporting",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"WBS Entry Route Signal" in create.data
    assert b"WBS Entries" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"WBS entries" in reporting.data
    assert b"WBS alignment" in reporting.data
    assert b"WBS execution" in reporting.data
    assert b"WBS Entry Route Signal" in reporting.data


def test_project_lifecycle_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    structure_page = client.get(f"/project/{project_id}/structure")
    assert structure_page.status_code == 200
    html = structure_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/structure",
        data={
            "csrf_token": csrf_token,
            "stage": "Lifecycle Signal Route Stage",
            "status": "Pending",
            "owner": "Project Manager",
            "target_date": "2026-04-10",
            "source": "Project structure / Governance",
            "note": "Must be closed before next steering checkpoint",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Lifecycle Signal Route Stage" in create.data
    assert b"Lifecycle Signals" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Lifecycle signals" in reporting.data
    assert b"Lifecycle milestones" in reporting.data
    assert b"Lifecycle readiness" in reporting.data
    assert b"Lifecycle Signal Route Stage" in reporting.data


def test_project_command_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    structure_page = client.get(f"/project/{project_id}/structure")
    assert structure_page.status_code == 200
    html = structure_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/structure/command",
        data={
            "csrf_token": csrf_token,
            "domain": "Planning",
            "title": "Command Signal Route Signal",
            "status": "Pending",
            "owner": "Project Manager",
            "destination": f"/project/{project_id}/reporting",
            "next_step": "Close in weekly command board",
            "source": "Project structure / Command",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Command Signal Route Signal" in create.data
    assert b"Command Signals" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Command signals" in reporting.data
    assert b"Command alignment" in reporting.data
    assert b"Command Signal Route Signal" in reporting.data


def test_project_command_override_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    structure_page = client.get(f"/project/{project_id}/structure")
    assert structure_page.status_code == 200
    html = structure_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/structure/owner",
        data={
            "csrf_token": csrf_token,
            "domain": "Planning",
            "status": "Pending",
            "owner": "Planning Lead Override",
            "destination": f"/project/{project_id}/schedule",
            "note": "Owner override from structure route",
            "source": "Project structure / Command ownership",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Command Ownership Overrides" in create.data
    assert b"Planning Lead Override" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Command overrides" in reporting.data
    assert b"Command ownership" in reporting.data
    assert b"Planning: Planning Lead Override" in reporting.data


def test_project_lifecycle_stage_override_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    structure_page = client.get(f"/project/{project_id}/structure")
    assert structure_page.status_code == 200
    html = structure_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/structure/lifecycle-stage",
        data={
            "csrf_token": csrf_token,
            "stage": "Planning",
            "status": "Active",
            "owner": "Lifecycle Lead Override",
            "note": "Stage override from structure route",
            "source": "Project structure / Lifecycle status",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Lifecycle Stage Overrides" in create.data
    assert b"Lifecycle Lead Override" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Lifecycle stage overrides" in reporting.data
    assert b"Lifecycle stage status" in reporting.data
    assert b"Planning: Active" in reporting.data


def test_project_reporting_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    reporting_page = client.get(f"/project/{project_id}/reporting")
    assert reporting_page.status_code == 200
    html = reporting_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/reporting",
        data={
            "csrf_token": csrf_token,
            "stream": "Project command center",
            "title": "Route Refactor Reporting Signal",
            "status": "Open",
            "owner": "Reporting Lead",
            "next_step": "Review in weekly command forum",
            "impact": "Feeds manual reporting governance follow-up",
            "source": "Project reporting / Manual signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Reporting Signals" in create.data
    assert b"Route Refactor Reporting Signal" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Reporting signals" in reporting.data
    assert b"Reporting governance" in reporting.data
    assert b"Route Refactor Reporting Signal" in reporting.data


def test_project_schedule_signal_flows_into_reporting(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        project_row = conn.execute(
            "SELECT project_id FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
    assert project_row is not None
    project_id = int(project_row[0])

    schedule_page = client.get(f"/project/{project_id}/schedule")
    assert schedule_page.status_code == 200
    html = schedule_page.get_data(as_text=True)
    token_match = __import__("re").search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert token_match is not None
    csrf_token = token_match.group(1)

    create = client.post(
        f"/project/{project_id}/schedule",
        data={
            "csrf_token": csrf_token,
            "area": "Lookahead planning",
            "title": "Route Refactor Schedule Signal",
            "status": "Open",
            "owner": "Planner",
            "needed_by": "2026-03-31",
            "next_step": "Resolve in weekly lookahead forum",
            "source": "Project schedule / Planning signal",
        },
        follow_redirects=True,
    )
    assert create.status_code == 200
    assert b"Planning signals" in create.data
    assert b"Route Refactor Schedule Signal" in create.data

    reporting = client.get(f"/project/{project_id}/reporting")
    assert reporting.status_code == 200
    assert b"Schedule signals" in reporting.data
    assert b"Planning alignment" in reporting.data
    assert b"Route Refactor Schedule Signal" in reporting.data


def test_project_diary_image_download_is_rate_limited(app_instance, demo_seeded, auth_form_post):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60

    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        diary_row = conn.execute(
            "SELECT diary_id FROM project_diary WHERE headline = ?",
            (demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"],),
        ).fetchone()
        assert diary_row is not None
        cur = conn.execute(
            """
            INSERT INTO project_diary_image (diary_id, file_path, image_data, content_type, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                int(diary_row[0]),
                str(Path("demo") / "project-diary-image.png"),
                sqlite3.Binary(b"\x89PNG\r\n\x1a\n"),
                "image/png",
                "2026-03-20 10:00:00",
            ),
        )
        image_id = int(cur.lastrowid)
        conn.commit()

    ok = client.get(f"/projects/active/diary/image/{image_id}")
    assert ok.status_code == 200
    assert ok.mimetype == "image/png"

    blocked = client.get(f"/projects/active/diary/image/{image_id}")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "projects.diary.image"


def test_project_diary_image_upload_rejects_unsupported_content_type(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with client.session_transaction() as session:
        csrf_token = str(session.get("_csrf_token") or "")
    assert csrf_token

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        diary_row = conn.execute(
            "SELECT diary_id FROM project_diary WHERE headline = ?",
            (demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"],),
        ).fetchone()
    assert diary_row is not None
    diary_id = int(diary_row[0])

    response = client.post(
        f"/projects/active/diary/{diary_id}/images",
        data={
            "csrf_token": csrf_token,
            "images": (BytesIO(b"not-an-image"), "notes.txt", "text/plain"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "Unsupported image type"


def test_project_diary_image_upload_rejects_invalid_image_signature(app_instance, demo_seeded, auth_form_post):
    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with client.session_transaction() as session:
        csrf_token = str(session.get("_csrf_token") or "")
    assert csrf_token

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        diary_row = conn.execute(
            "SELECT diary_id FROM project_diary WHERE headline = ?",
            (demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"],),
        ).fetchone()
    assert diary_row is not None
    diary_id = int(diary_row[0])

    response = client.post(
        f"/projects/active/diary/{diary_id}/images",
        data={
            "csrf_token": csrf_token,
            "images": (BytesIO(b"not-a-real-png"), "fake.png", "image/png"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload is not None
    assert payload["message"] == "Invalid image signature"


def test_project_diary_image_upload_is_rate_limited(app_instance, demo_seeded, auth_form_post):
    app_instance.config["REQUEST_THROTTLE_MAX_ATTEMPTS"] = 1
    app_instance.config["REQUEST_THROTTLE_WINDOW_SECONDS"] = 60
    app_instance.config["REQUEST_THROTTLE_LOCKOUT_SECONDS"] = 60

    client = app_instance.test_client()
    events = []

    class LoggerStub:
        def log_event(self, **kwargs):
            events.append(kwargs)

    app_instance.extensions["app_logger"] = LoggerStub()

    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    with client.session_transaction() as session:
        csrf_token = str(session.get("_csrf_token") or "")
    assert csrf_token

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        diary_row = conn.execute(
            "SELECT diary_id FROM project_diary WHERE headline = ?",
            (demo_data.DEMO_PROJECT_DIARY_ENTRY["headline"],),
        ).fetchone()
    assert diary_row is not None
    diary_id = int(diary_row[0])

    ok = client.post(
        f"/projects/active/diary/{diary_id}/images",
        data={
            "csrf_token": csrf_token,
            "images": (BytesIO(b"\x89PNG\r\n\x1a\n"), "proof.png", "image/png"),
        },
        content_type="multipart/form-data",
    )
    assert ok.status_code == 200

    blocked = client.post(
        f"/projects/active/diary/{diary_id}/images",
        data={
            "csrf_token": csrf_token,
            "images": (BytesIO(b"\x89PNG\r\n\x1a\n"), "proof-2.png", "image/png"),
        },
        content_type="multipart/form-data",
    )
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert b"rate limit exceeded" in blocked.data
    assert events[-1]["event_type"] == "security.request_throttled"
    assert events[-1]["payload"]["bucket"] == "projects.diary.image_upload"
=======
>>>>>>> Stashed changes
