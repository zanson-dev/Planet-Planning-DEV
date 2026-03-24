from __future__ import annotations

import sqlite3

from scripts import demo_data


def _session_csrf_token(client) -> str:
    with client.session_transaction() as session:
        return str(session.get("_csrf_token") or "")


def test_demo_admin_can_map_detected_project_account_to_pending_incoming_workflow(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["incoming_invoices"] == 2
    assert demo_seeded["incoming_pending_workflows"] == 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    created_account = False
    cleanup_account_number = None
    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        user_row = conn.execute(
            "SELECT user_id FROM user WHERE username = ?",
            (demo_data.DEMO_USERNAME,),
        ).fetchone()
        project_row = conn.execute(
            "SELECT project_id, project FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1 OFFSET 1"
        ).fetchone()
        incoming_row = conn.execute(
            "SELECT incoming_id FROM incoming_invoice WHERE supplier_name = ?",
            ("DEMO Incoming Pending Leverantor AB",),
        ).fetchone()
        account_row = conn.execute(
            "SELECT account_number FROM account WHERE is_active = 1 ORDER BY account_number ASC LIMIT 1"
        ).fetchone()

        assert user_row is not None
        assert project_row is not None
        assert incoming_row is not None

        user_id = int(user_row["user_id"])
        project_id = int(project_row["project_id"])
        project_name = str(project_row["project"])
        incoming_id = int(incoming_row["incoming_id"])

        if account_row is None:
            account_number = "99123"
            conn.execute(
                """
                INSERT INTO account (account_number, name, kind, is_active, created_at, updated_at)
                VALUES (?, ?, 'main', 1, ?, ?)
                """,
                (account_number, "DEMO Mapping Account", demo_data.now_iso(), demo_data.now_iso()),
            )
            created_account = True
            cleanup_account_number = account_number
        else:
            account_number = str(account_row["account_number"])

        conn.execute("DELETE FROM project_account_map WHERE project_id = ?", (project_id,))
        conn.execute(
            """
            UPDATE incoming_invoice_workflow
               SET project_id = NULL,
                   detected_project_id = ?,
                   team_leader_user_id = NULL,
                   project_manager_user_id = NULL,
                   ceo_user_id = NULL,
                   current_step = 2,
                   state = 'pending',
                   assigned_to_user_id = NULL,
                   updated_at = ?
             WHERE incoming_id = ?
            """,
            (int(account_number), demo_data.now_iso(), incoming_id),
        )
        conn.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, 2, 'test_reset_for_project_mapping', ?, ?, ?)
            """,
            (incoming_id, user_id, f"detected_project_id={account_number}", demo_data.now_iso()),
        )
        conn.commit()

    pre_mapping_detail = client.get(f"/invoices/incoming/{incoming_id}")
    assert pre_mapping_detail.status_code == 200
    assert f"Detected project: #{account_number}".encode("utf-8") in pre_mapping_detail.data
    assert b"pending" in pre_mapping_detail.data
    assert b"step 2/3" in pre_mapping_detail.data
    assert b"unassigned" in pre_mapping_detail.data
    assert b"Step 1: not set" in pre_mapping_detail.data
    assert b"Step 2: not set" in pre_mapping_detail.data
    csrf_token = _session_csrf_token(client)

    workflow_settings = client.post(
        "/settings/economy/incoming-workflow?tab=workflow",
        data={
            "incoming_project_id_regex": r"\b(?:project|projekt|proj)\s*[:#]?\s*(\d{1,8})\b",
            "incoming_ceo_user_id": str(user_id),
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )
    assert workflow_settings.status_code == 200

    approvers_response = client.post(
        f"/projects/active/{project_id}/invoice-approvers",
        data={
            "team_leader_user_id": str(user_id),
            "project_manager_user_id": str(user_id),
<<<<<<< Updated upstream
            "csrf_token": csrf_token,
=======
>>>>>>> Stashed changes
        },
        follow_redirects=True,
    )
    assert approvers_response.status_code == 200
    assert "Godkännare".encode("utf-8") in approvers_response.data

    mapping_response = client.post(
        f"/settings/economy/projects/{project_id}/map?tab=project_mapping",
        data={"account_number": account_number, "csrf_token": csrf_token},
        follow_redirects=True,
    )
    assert mapping_response.status_code == 200

    detail_page = client.get(f"/invoices/incoming/{incoming_id}")
    assert detail_page.status_code == 200
    assert f"#{project_id} {project_name}".encode("utf-8") in detail_page.data
    assert b"pending" in detail_page.data
    assert b"step 2/3" in detail_page.data
    assert demo_data.DEMO_USERNAME.encode("utf-8") in detail_page.data
    assert b"Step 1: demo_admin" in detail_page.data
    assert b"Step 2: demo_admin" in detail_page.data
    assert b"Step 3: demo_admin" in detail_page.data
    assert b"project_account_mapped" in detail_page.data
    assert b"ceo_mapping_applied" in detail_page.data

    with sqlite3.connect(demo_data.DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        workflow_row = conn.execute(
            """
            SELECT project_id, detected_project_id, team_leader_user_id, project_manager_user_id,
                   ceo_user_id, current_step, state, assigned_to_user_id
              FROM incoming_invoice_workflow
             WHERE incoming_id = ?
            """,
            (incoming_id,),
        ).fetchone()

        assert workflow_row is not None
        assert int(workflow_row["project_id"]) == project_id
        assert int(workflow_row["detected_project_id"]) == int(account_number)
        assert int(workflow_row["team_leader_user_id"]) == user_id
        assert int(workflow_row["project_manager_user_id"]) == user_id
        assert int(workflow_row["ceo_user_id"]) == user_id
        assert int(workflow_row["current_step"]) == 2
        assert str(workflow_row["state"]) == "pending"
        assert int(workflow_row["assigned_to_user_id"]) == user_id

        conn.execute("DELETE FROM project_account_map WHERE project_id = ?", (project_id,))
        if created_account and cleanup_account_number:
            conn.execute("DELETE FROM account WHERE account_number = ?", (cleanup_account_number,))
        conn.commit()
