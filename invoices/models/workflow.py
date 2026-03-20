from __future__ import annotations

import re
import sqlite3
from datetime import UTC, datetime
from typing import Any


def _utcnow_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def ensure_workflow_schema(db: sqlite3.Connection):
    """
    Ensure incoming-invoice workflow tables exist.

    Note: This in-code guard mirrors the SQL migrations to keep the app resilient
    in development if the migration runner isn't executed. Production should
    still apply SQL migrations.
    """

    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS invoice_account_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );

        CREATE TABLE IF NOT EXISTS project_approver_map (
            project_id INTEGER PRIMARY KEY REFERENCES project(project_id) ON DELETE CASCADE,
            team_leader_user_id INTEGER REFERENCES user(user_id),
            project_manager_user_id INTEGER REFERENCES user(user_id),
            updated_by INTEGER REFERENCES user(user_id),
            updated_at TEXT
        );

        CREATE TABLE IF NOT EXISTS incoming_invoice_workflow (
            incoming_id INTEGER PRIMARY KEY REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
            project_id INTEGER REFERENCES project(project_id),
            detected_project_id INTEGER,
            team_leader_user_id INTEGER REFERENCES user(user_id),
            project_manager_user_id INTEGER REFERENCES user(user_id),
            ceo_user_id INTEGER REFERENCES user(user_id),
            current_step INTEGER NOT NULL DEFAULT 1,
            state TEXT NOT NULL DEFAULT 'pending',
            assigned_to_user_id INTEGER REFERENCES user(user_id),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_incoming_workflow_state ON incoming_invoice_workflow(state, current_step);
        CREATE INDEX IF NOT EXISTS idx_incoming_workflow_assignee ON incoming_invoice_workflow(assigned_to_user_id, state);

        CREATE TABLE IF NOT EXISTS incoming_invoice_review_event (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            incoming_id INTEGER NOT NULL REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
            step INTEGER,
            action TEXT NOT NULL,
            actor_user_id INTEGER REFERENCES user(user_id),
            note TEXT,
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_incoming_review_event_invoice ON incoming_invoice_review_event(incoming_id, event_id);
        """
    )

    db.commit()


class IncomingWorkflowStore:
    SETTINGS_KEY_PROJECT_REGEX = "incoming_project_id_regex"
    SETTINGS_KEY_CEO_USER_ID = "incoming_ceo_user_id"

    DEFAULT_PROJECT_REGEX = r"\b(?:project|projekt|proj)\s*[:#]?\s*(\d{1,8})\b"
    DEFAULT_PROJECT_ACCOUNT_REGEX = r"\b(?:project\s*account|projekt\s*konto|projektkonto|konto|account)\s*[:#]?\s*(\d{3,10})\b"

    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_workflow_schema(self.db)

    def get_settings(self) -> dict[str, str | None]:
        rows = self.db.execute(
            "SELECT key, value FROM invoice_account_settings WHERE key IN (?, ?)",
            (self.SETTINGS_KEY_PROJECT_REGEX, self.SETTINGS_KEY_CEO_USER_ID),
        ).fetchall()
        raw = {r["key"]: r["value"] for r in rows}
        return {
            "incoming_project_id_regex": raw.get(self.SETTINGS_KEY_PROJECT_REGEX) or self.DEFAULT_PROJECT_REGEX,
            "incoming_ceo_user_id": raw.get(self.SETTINGS_KEY_CEO_USER_ID),
        }

    def set_settings(self, *, incoming_project_id_regex: str | None, incoming_ceo_user_id: int | None):
        regex_val = (incoming_project_id_regex or "").strip() or None
        if not regex_val:
            regex_val = self.DEFAULT_PROJECT_REGEX

        self.db.execute(
            "INSERT INTO invoice_account_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (self.SETTINGS_KEY_PROJECT_REGEX, regex_val),
        )
        self.db.execute(
            "INSERT INTO invoice_account_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (self.SETTINGS_KEY_CEO_USER_ID, str(incoming_ceo_user_id) if incoming_ceo_user_id is not None else None),
        )
        self.db.commit()

    def get_project_approvers(self, project_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT * FROM project_approver_map WHERE project_id=?",
            (int(project_id),),
        ).fetchone()
        return dict(row) if row else None

    def set_project_approvers(
        self,
        project_id: int,
        *,
        team_leader_user_id: int | None,
        project_manager_user_id: int | None,
        updated_by: int | None,
    ):
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO project_approver_map (project_id, team_leader_user_id, project_manager_user_id, updated_by, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(project_id) DO UPDATE SET
              team_leader_user_id=excluded.team_leader_user_id,
              project_manager_user_id=excluded.project_manager_user_id,
              updated_by=excluded.updated_by,
              updated_at=excluded.updated_at
            """,
            (int(project_id), team_leader_user_id, project_manager_user_id, updated_by, now),
        )
        self.db.commit()

    def list_project_approver_mappings(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT p.project_id,
                   p.project AS project_name,
                   pam.team_leader_user_id,
                   tl.username AS team_leader_username,
                   pam.project_manager_user_id,
                   pm.username AS project_manager_username,
                   pam.updated_at
              FROM project p
              LEFT JOIN project_approver_map pam ON pam.project_id = p.project_id
              LEFT JOIN user tl ON tl.user_id = pam.team_leader_user_id
              LEFT JOIN user pm ON pm.user_id = pam.project_manager_user_id
             ORDER BY p.project_id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def apply_project_mapping_to_pending_workflows(self, project_id: int, *, actor_user_id: int | None = None):
        approvers = self.get_project_approvers(project_id) or {}
        team_leader_user_id = approvers.get("team_leader_user_id")
        project_manager_user_id = approvers.get("project_manager_user_id")
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET team_leader_user_id=?,
                   project_manager_user_id=?,
                   assigned_to_user_id=CASE
                       WHEN assigned_to_user_id IS NULL AND current_step=1 THEN ?
                       WHEN assigned_to_user_id IS NULL AND current_step=2 THEN ?
                       ELSE assigned_to_user_id
                   END,
                   updated_at=?
             WHERE project_id=? AND state='pending'
            """,
            (team_leader_user_id, project_manager_user_id, team_leader_user_id, project_manager_user_id, now, int(project_id)),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            SELECT w.incoming_id, w.current_step, 'project_mapping_applied', ?, ?, ?
              FROM incoming_invoice_workflow w
             WHERE w.project_id=? AND w.state='pending'
            """,
            (actor_user_id, f"project_id={project_id}", now, int(project_id)),
        )
        self.db.commit()

    def apply_ceo_to_pending_workflows(self, ceo_user_id: int | None, *, actor_user_id: int | None = None):
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET ceo_user_id=?,
                   assigned_to_user_id=CASE
                       WHEN assigned_to_user_id IS NULL AND current_step=3 THEN ?
                       ELSE assigned_to_user_id
                   END,
                   updated_at=?
             WHERE state='pending'
            """,
            (ceo_user_id, ceo_user_id, now),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            SELECT w.incoming_id, w.current_step, 'ceo_mapping_applied', ?, ?, ?
              FROM incoming_invoice_workflow w
             WHERE w.state='pending'
            """,
            (actor_user_id, f"ceo_user_id={ceo_user_id}" if ceo_user_id is not None else "ceo_user_id=None", now),
        )
        self.db.commit()

    def _extract_project_id(self, *, candidates: list[str]) -> int | None:
        settings = self.get_settings()
        pattern = settings.get("incoming_project_id_regex") or self.DEFAULT_PROJECT_REGEX
        try:
            rx = re.compile(pattern, flags=re.IGNORECASE)
        except re.error:
            rx = re.compile(self.DEFAULT_PROJECT_REGEX, flags=re.IGNORECASE)

        for text in candidates:
            t = (text or "").strip()
            if not t:
                continue
            m = rx.search(t)
            if not m:
                continue
            try:
                pid = int(m.group(1))
            except Exception:
                continue
            return pid
        return None

    def _project_exists(self, project_id: int) -> bool:
        row = self.db.execute("SELECT project_id FROM project WHERE project_id=?", (int(project_id),)).fetchone()
        return bool(row)

    def _extract_project_account_number(self, *, candidates: list[str]) -> str | None:
        rx = re.compile(self.DEFAULT_PROJECT_ACCOUNT_REGEX, flags=re.IGNORECASE)
        for text in candidates:
            t = (text or "").strip()
            if not t:
                continue
            m = rx.search(t)
            if not m:
                continue
            acct = (m.group(1) or "").strip()
            if acct:
                return acct
        return None

    def _project_id_for_account_number(self, account_number: str) -> int | None:
        try:
            acct = str(account_number).strip()
            row = self.db.execute(
                "SELECT project_id FROM project_account_map WHERE TRIM(CAST(account_number AS TEXT))=?",
                (acct,),
            ).fetchone()
            if not row:
                try:
                    acct_int = int(acct)
                except Exception:
                    acct_int = None
                if acct_int is not None:
                    row = self.db.execute(
                        "SELECT project_id FROM project_account_map WHERE CAST(account_number AS INTEGER)=?",
                        (acct_int,),
                    ).fetchone()
        except sqlite3.OperationalError:
            return None
        try:
            return int(row["project_id"]) if row and row["project_id"] is not None else None
        except Exception:
            return None

    def _detect_project(self, *, candidates: list[str]) -> tuple[int | None, int | None, str | None]:
        """
        Returns (resolved_project_id, detected_number, reason).

        `detected_number` is the raw numeric token seen in the PDF/email (either project id or project account).
        """

        detected = self._extract_project_id(candidates=candidates)
        if detected is not None:
            if self._project_exists(detected):
                return detected, detected, "via=project_id_regex"
            # If the extracted number doesn't match a project id, it might still be a project account number.
            pid_from_acct = self._project_id_for_account_number(str(detected))
            if pid_from_acct is not None:
                return pid_from_acct, detected, f"via=project_id_regex_but_mapped_as_project_account account={detected}"
            return None, detected, "via=project_id_regex_project_not_found"

        acct = self._extract_project_account_number(candidates=candidates)
        if acct:
            pid = self._project_id_for_account_number(acct)
            if pid is not None:
                try:
                    return pid, int(acct), f"via=project_account account={acct}"
                except Exception:
                    return pid, None, f"via=project_account account={acct}"
            try:
                return None, int(acct), f"via=project_account_unmapped account={acct}"
            except Exception:
                return None, None, f"via=project_account_unmapped account={acct}"
        return None, None, None

    def get_workflow(self, incoming_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            """
            SELECT w.*,
                   p.project AS project_name,
                   au.username AS assigned_username,
                   tl.username AS team_leader_username,
                   pm.username AS project_manager_username,
                   ce.username AS ceo_username
              FROM incoming_invoice_workflow w
              LEFT JOIN project p ON p.project_id = w.project_id
              LEFT JOIN user au ON au.user_id = w.assigned_to_user_id
              LEFT JOIN user tl ON tl.user_id = w.team_leader_user_id
              LEFT JOIN user pm ON pm.user_id = w.project_manager_user_id
              LEFT JOIN user ce ON ce.user_id = w.ceo_user_id
             WHERE w.incoming_id=?
            """,
            (int(incoming_id),),
        ).fetchone()
        return dict(row) if row else None

    def list_events(self, incoming_id: int) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT e.*,
                   u.username AS actor_username
              FROM incoming_invoice_review_event e
              LEFT JOIN user u ON u.user_id = e.actor_user_id
             WHERE e.incoming_id=?
             ORDER BY e.event_id DESC
            """,
            (int(incoming_id),),
        ).fetchall()
        return [dict(r) for r in rows]

    def ensure_workflow_for_incoming(
        self,
        incoming_id: int,
        *,
        source_texts: list[str] | None = None,
        source_email_subject: str | None = None,
        source_filename: str | None = None,
        detected_project_id: int | None = None,
        actor_user_id: int | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if wf:
            return wf

        candidates = list(source_texts or [])
        if source_email_subject:
            candidates.append(source_email_subject)
        if source_filename:
            candidates.append(source_filename)

        detected = detected_project_id
        detected_num = detected
        reason = None

        project_id = detected if (detected is not None and self._project_exists(detected)) else None
        if project_id is None and detected is not None:
            mapped_pid = self._project_id_for_account_number(str(detected))
            if mapped_pid is not None:
                project_id = mapped_pid
                reason = f"via=detected_project_id_mapped_as_project_account account={detected}"

        if detected is None:
            project_id, detected_num, reason = self._detect_project(candidates=candidates)
        approvers = self.get_project_approvers(project_id) if project_id is not None else None
        settings = self.get_settings()

        team_leader_user_id = approvers.get("team_leader_user_id") if approvers else None
        project_manager_user_id = approvers.get("project_manager_user_id") if approvers else None
        ceo_user_id = None
        try:
            ceo_user_id = int(settings.get("incoming_ceo_user_id") or "") if settings.get("incoming_ceo_user_id") else None
        except Exception:
            ceo_user_id = None

        assigned_to = team_leader_user_id
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO incoming_invoice_workflow (
              incoming_id, project_id, detected_project_id,
              team_leader_user_id, project_manager_user_id, ceo_user_id,
              current_step, state, assigned_to_user_id,
              created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, 1, 'pending', ?, ?, ?)
            """,
            (
                int(incoming_id),
                project_id,
                detected_num,
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                assigned_to,
                now,
                now,
            ),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, 0, 'workflow_created', ?, ?, ?)
            """,
            (
                int(incoming_id),
                actor_user_id,
                (f"detected_project_id={detected_num} {reason}".strip() if detected_num else (reason or None)),
                now,
            ),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}

    def refresh_workflow_from_sources(
        self,
        incoming_id: int,
        *,
        source_texts: list[str] | None = None,
        source_email_subject: str | None = None,
        source_filename: str | None = None,
        actor_user_id: int | None = None,
        note: str | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if not wf:
            return self.ensure_workflow_for_incoming(
                incoming_id,
                source_texts=source_texts,
                source_email_subject=source_email_subject,
                source_filename=source_filename,
                actor_user_id=actor_user_id,
            )

        candidates = list(source_texts or [])
        if source_email_subject:
            candidates.append(source_email_subject)
        if source_filename:
            candidates.append(source_filename)
        project_id_detected, detected_num, reason = self._detect_project(candidates=candidates)

        project_id = wf.get("project_id")
        if project_id is None and project_id_detected is not None:
            project_id = project_id_detected

        approvers = self.get_project_approvers(int(project_id)) if project_id is not None else None
        settings = self.get_settings()

        team_leader_user_id = approvers.get("team_leader_user_id") if approvers else None
        project_manager_user_id = approvers.get("project_manager_user_id") if approvers else None
        ceo_user_id = None
        try:
            ceo_user_id = int(settings.get("incoming_ceo_user_id") or "") if settings.get("incoming_ceo_user_id") else None
        except Exception:
            ceo_user_id = None

        current_step = int(wf.get("current_step") or 1)
        assigned_to = wf.get("assigned_to_user_id")
        if not assigned_to:
            if current_step == 1:
                assigned_to = team_leader_user_id
            elif current_step == 2:
                assigned_to = project_manager_user_id
            elif current_step == 3:
                assigned_to = ceo_user_id

        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET project_id=?,
                   detected_project_id=?,
                   team_leader_user_id=?,
                   project_manager_user_id=?,
                   ceo_user_id=?,
                   assigned_to_user_id=?,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (
                project_id,
                detected_num,
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                assigned_to,
                now,
                int(incoming_id),
            ),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, ?, 'workflow_refreshed', ?, ?, ?)
            """,
            (
                int(incoming_id),
                current_step,
                actor_user_id,
                note or (f"detected_project_id={detected_num} {reason}".strip() if detected_num else (reason or None)),
                now,
            ),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}

    def can_view_incoming(self, incoming_id: int, *, user_id: int | None, roles: set[str]) -> bool:
        if "ADMIN" in roles:
            return True
        if user_id is None:
            return False
        inv = self.db.execute("SELECT created_by FROM incoming_invoice WHERE incoming_id=?", (int(incoming_id),)).fetchone()
        if inv and inv["created_by"] is not None and int(inv["created_by"]) == int(user_id):
            return True
        wf = self.get_workflow(incoming_id)
        if not wf:
            return False
        allowed = {
            wf.get("assigned_to_user_id"),
            wf.get("team_leader_user_id"),
            wf.get("project_manager_user_id"),
            wf.get("ceo_user_id"),
        }
        return int(user_id) in {int(x) for x in allowed if x is not None}

    def can_act_on_incoming(self, incoming_id: int, *, user_id: int | None, roles: set[str]) -> bool:
        if "ADMIN" in roles:
            return True
        if user_id is None:
            return False
        wf = self.get_workflow(incoming_id)
        if not wf:
            return False
        assignee = wf.get("assigned_to_user_id")
        return assignee is not None and int(assignee) == int(user_id)

    def advance_step(
        self,
        incoming_id: int,
        *,
        actor_user_id: int | None,
        note: str | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if not wf:
            wf = self.ensure_workflow_for_incoming(incoming_id, actor_user_id=actor_user_id)

        current_step = int(wf.get("current_step") or 1)
        if wf.get("state") not in (None, "", "pending"):
            raise RuntimeError(f"Cannot advance workflow in state={wf.get('state')}")

        team_leader_user_id = wf.get("team_leader_user_id")
        project_manager_user_id = wf.get("project_manager_user_id")
        ceo_user_id = wf.get("ceo_user_id")

        next_step = current_step + 1
        next_assignee = None
        if next_step == 2:
            next_assignee = project_manager_user_id
        elif next_step == 3:
            next_assignee = ceo_user_id

        new_state = "pending"
        if next_step > 3:
            new_state = "approved"
            next_assignee = None
            next_step = 3

        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET current_step=?,
                   state=?,
                   assigned_to_user_id=?,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (next_step, new_state, next_assignee, now, int(incoming_id)),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, ?, 'step_approved', ?, ?, ?)
            """,
            (int(incoming_id), current_step, actor_user_id, note, now),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}

    def reject(
        self,
        incoming_id: int,
        *,
        actor_user_id: int | None,
        note: str | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if not wf:
            wf = self.ensure_workflow_for_incoming(incoming_id, actor_user_id=actor_user_id)
        current_step = int(wf.get("current_step") or 1)
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET state='rejected',
                   assigned_to_user_id=NULL,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (now, int(incoming_id)),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, ?, 'rejected', ?, ?, ?)
            """,
            (int(incoming_id), current_step, actor_user_id, note, now),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}

    def archive(
        self,
        incoming_id: int,
        *,
        actor_user_id: int | None,
        note: str | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if not wf:
            wf = self.ensure_workflow_for_incoming(incoming_id, actor_user_id=actor_user_id)
        current_step = int(wf.get("current_step") or 1)
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET state='archived',
                   assigned_to_user_id=NULL,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (now, int(incoming_id)),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, ?, 'archived', ?, ?, ?)
            """,
            (int(incoming_id), current_step, actor_user_id, note, now),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}

    def override_workflow(
        self,
        incoming_id: int,
        *,
        project_id: int | None,
        team_leader_user_id: int | None,
        project_manager_user_id: int | None,
        ceo_user_id: int | None,
        current_step: int,
        assigned_to_user_id: int | None,
        actor_user_id: int | None,
        note: str | None = None,
    ) -> dict[str, Any]:
        wf = self.get_workflow(incoming_id)
        if not wf:
            wf = self.ensure_workflow_for_incoming(incoming_id, actor_user_id=actor_user_id)

        step = int(current_step or 1)
        if step < 1:
            step = 1
        if step > 3:
            step = 3

        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET project_id=?,
                   team_leader_user_id=?,
                   project_manager_user_id=?,
                   ceo_user_id=?,
                   current_step=?,
                   assigned_to_user_id=?,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (
                project_id,
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                step,
                assigned_to_user_id,
                now,
                int(incoming_id),
            ),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            VALUES (?, ?, 'workflow_overridden', ?, ?, ?)
            """,
            (int(incoming_id), step, actor_user_id, note, now),
        )
        self.db.commit()
        return self.get_workflow(incoming_id) or {}
