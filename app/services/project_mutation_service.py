from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from dao.budget_category_dao import BudgetCategoryDAO
from dao.generated_daos import BudgetDAO, BudgetItemDAO, CostEstimateDAO, CostEstimateItemDAO
from invoices.models.accounting import AccountsStore
from invoices.models.workflow import IncomingWorkflowStore
from services.project_service import ProjectService

try:
    from logging_system.services.audit_service import safe_log_mutation
except Exception:  # pragma: no cover
    safe_log_mutation = None  # type: ignore[assignment]


class ProjectMutationService:
    """Mutation-focused service extracted from project view handlers."""

    def __init__(self, db: Any, *, actor_user_id: int | None, logger: Any = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id
        self.logger = logger
        self.projects = ProjectService(db)

<<<<<<< Updated upstream
    def _ensure_project_risk_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_risk (
                risk_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                category TEXT,
                severity TEXT,
                status TEXT,
                trigger TEXT,
                mitigation TEXT,
                owner TEXT,
                linked_flow TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_document_entry_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_document_entry (
                document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                revision TEXT,
                status TEXT,
                approval TEXT,
                linked_area TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_change_order_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_change_order (
                change_order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                reference TEXT,
                title TEXT NOT NULL,
                source TEXT,
                status TEXT,
                value REAL,
                impact TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_supplier_signal_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_supplier_signal (
                supplier_signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                supplier TEXT NOT NULL,
                signal_type TEXT,
                status TEXT,
                owner TEXT,
                next_step TEXT,
                impact TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_production_checklist_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_production_checklist (
                checklist_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                area TEXT,
                checklist TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                next_step TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_quality_observation_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_quality_observation (
                observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                area TEXT,
                title TEXT NOT NULL,
                severity TEXT,
                status TEXT,
                note TEXT,
                owner TEXT,
                linked_flow TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_resource_request_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_resource_request (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                request_type TEXT,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                needed_by TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_contract_decision_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_contract_decision (
                decision_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                due_date TEXT,
                impact TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_corporate_signal_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_corporate_signal (
                signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                linked_level TEXT,
                note TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_wbs_entry_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_wbs_entry (
                wbs_entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                phase TEXT,
                sub_area TEXT,
                work_package TEXT,
                activity TEXT NOT NULL,
                status TEXT,
                progress INTEGER,
                start_date TEXT,
                end_date TEXT,
                owner TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_lifecycle_event_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_lifecycle_event (
                lifecycle_event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                stage TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                target_date TEXT,
                note TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_command_signal_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_command_signal (
                command_signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                domain TEXT,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                destination TEXT,
                next_step TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_command_override_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_command_override (
                command_override_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                domain TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                destination TEXT,
                note TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_lifecycle_stage_override_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_lifecycle_stage_override (
                lifecycle_stage_override_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                stage TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                note TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_reporting_signal_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_reporting_signal (
                reporting_signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                stream TEXT,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                next_step TEXT,
                impact TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

    def _ensure_project_schedule_signal_table(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS project_schedule_signal (
                schedule_signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                area TEXT,
                title TEXT NOT NULL,
                status TEXT,
                owner TEXT,
                needed_by TEXT,
                next_step TEXT,
                source TEXT,
                created_at TEXT,
                created_by INTEGER
            )
            """
        )
        self.db.commit()

=======
>>>>>>> Stashed changes
    def create_project(
        self,
        payload: dict[str, Any] | None,
        *,
        auto_create_account: bool = True,
        project_account_start_at: int = 5000,
    ) -> dict[str, Any]:
        pid = self.projects.create_project(payload)
        project = self.projects.get_project(pid)

        project_account = None
        warning = None
        if auto_create_account:
            try:
                store = AccountsStore(self.db)
                project_account = store.ensure_project_account(
                    pid,
                    project_name=(project or {}).get("project") or (project or {}).get("name"),
                    updated_by=self.actor_user_id,
                    start_at=project_account_start_at,
                )
                if project is not None and project_account and project_account.get("account_number"):
                    project["project_account_number"] = project_account.get("account_number")
            except Exception:
                warning = "Project created, but project account allocation failed. You can set it manually under Settings → Economy."

        self._log(
            entity_type="project",
            entity_id=str(pid),
            action="project.created",
            before=None,
            after={"project_id": pid},
            meta={"changed_fields": list((payload or {}).keys())},
        )
        return {
            "status": "success",
            "message": "Projekt skapat",
            "project": project,
            "project_account": project_account,
            "warning": warning,
        }

    def update_project(self, pid: int, payload: dict[str, Any] | None) -> dict[str, Any]:
        updated = self.projects.update_project(pid, payload)
        self._log(
            entity_type="project",
            entity_id=str(pid),
            action="project.updated",
            before=None,
            after={"project_id": pid},
            meta={"changed_fields": list((payload or {}).keys())},
        )
        return {
            "status": "success",
            "message": "Projekt uppdaterat",
            "project": updated,
        }

    def delete_project(self, pid: int) -> dict[str, Any]:
        self.projects.delete_project(pid)
        self._log(
            entity_type="project",
            entity_id=str(pid),
            action="project.deleted",
            before=None,
            after=None,
            meta=None,
        )
        return {"status": "success", "deleted_id": pid}

    def create_schedule_task(self, pid: int, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        task = self.projects.create_task(pid, payload or {})
        summary = self.projects.get_project_summary(pid)
        return {"status": "success", "task": task, "summary": summary}, 201

    def update_schedule_task(self, task_id: int, payload: dict[str, Any] | None) -> dict[str, Any]:
        task = self.projects.update_task(task_id, payload or {})
        summary = self.projects.get_project_summary(task["project_id"])
        return {"status": "success", "task": task, "summary": summary}

    def delete_schedule_task(self, task_id: int) -> dict[str, Any]:
        task = self.projects.get_task(task_id)
        if not task:
            raise LookupError("Task not found")
        self.projects.delete_task(task_id)
        summary = self.projects.get_project_summary(task["project_id"])
        return {"status": "success", "deleted_id": task_id, "summary": summary}

    def reorder_schedule_tasks(self, pid: int, order: list[Any]) -> dict[str, Any]:
        self.projects.reorder_tasks(pid, order)
        tasks = self.projects.get_tasks(pid)
        summary = self.projects.get_project_summary(pid)
        return {"status": "success", "tasks": tasks, "summary": summary}

<<<<<<< Updated upstream
    def create_project_risk(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Risk title required"}

        self._ensure_project_risk_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_risk (
                project_id, title, category, severity, status, trigger, mitigation, owner, linked_flow, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                title,
                (data.get("category") or "").strip() or "Project / General",
                (data.get("severity") or "").strip() or "Medium",
                (data.get("status") or "").strip() or "Open",
                (data.get("trigger") or "").strip(),
                (data.get("mitigation") or "").strip(),
                (data.get("owner") or "").strip(),
                (data.get("linked_flow") or "").strip(),
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        risk_id = int(cur.lastrowid)
        self._log(
            entity_type="project_risk",
            entity_id=str(risk_id),
            action="project.risk.created",
            before=None,
            after={"project_id": pid, "risk_id": risk_id, "title": title},
            meta={"changed_fields": ["title", "category", "severity", "status", "trigger", "mitigation", "owner", "linked_flow"]},
        )
        return {"status": "success", "project_id": pid, "risk_id": risk_id}

    def create_project_document(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Document title required"}

        self._ensure_project_document_entry_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_document_entry (
                project_id, kind, title, revision, status, approval, linked_area, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("kind") or "").strip() or "Dokument",
                title,
                (data.get("revision") or "").strip() or "Rev A",
                (data.get("status") or "").strip() or "Shared",
                (data.get("approval") or "").strip() or "Pending review",
                (data.get("linked_area") or "").strip() or "Project workspace",
                (data.get("source") or "").strip() or "Project workspace",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        document_id = int(cur.lastrowid)
        self._log(
            entity_type="project_document_entry",
            entity_id=str(document_id),
            action="project.document.created",
            before=None,
            after={"project_id": pid, "document_id": document_id, "title": title},
            meta={"changed_fields": ["kind", "title", "revision", "status", "approval", "linked_area", "source"]},
        )
        return {"status": "success", "project_id": pid, "document_id": document_id}

    def create_project_change_order(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Change order title required"}

        self._ensure_project_change_order_table()
        now = datetime.now(timezone.utc).isoformat()
        value_raw = (data.get("value") or "").strip()
        try:
            value = float(value_raw) if value_raw else 0.0
        except Exception:
            value = 0.0
        cur = self.db.execute(
            """
            INSERT INTO project_change_order (
                project_id, reference, title, source, status, value, impact, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("reference") or "").strip() or None,
                title,
                (data.get("source") or "").strip() or "Project / Change",
                (data.get("status") or "").strip() or "draft",
                value,
                (data.get("impact") or "").strip() or "Pending economic follow-up",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        change_order_id = int(cur.lastrowid)
        self._log(
            entity_type="project_change_order",
            entity_id=str(change_order_id),
            action="project.change_order.created",
            before=None,
            after={"project_id": pid, "change_order_id": change_order_id, "title": title},
            meta={"changed_fields": ["reference", "title", "source", "status", "value", "impact"]},
        )
        return {"status": "success", "project_id": pid, "change_order_id": change_order_id}

    def create_project_supplier_signal(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        supplier = (data.get("supplier") or "").strip()
        if not supplier:
            return {"status": "validation_error", "error": "Supplier signal requires supplier name"}

        self._ensure_project_supplier_signal_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_supplier_signal (
                project_id, supplier, signal_type, status, owner, next_step, impact, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                supplier,
                (data.get("signal_type") or "").strip() or "Supplier alignment",
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Procurement Lead",
                (data.get("next_step") or "").strip() or "Review in supplier forum",
                (data.get("impact") or "").strip() or "Feeds procurement and UE alignment follow-up",
                (data.get("source") or "").strip() or "Project procurement / Supplier signal",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        supplier_signal_id = int(cur.lastrowid)
        self._log(
            entity_type="project_supplier_signal",
            entity_id=str(supplier_signal_id),
            action="project.supplier_signal.created",
            before=None,
            after={"project_id": pid, "supplier_signal_id": supplier_signal_id, "supplier": supplier},
            meta={"changed_fields": ["supplier", "signal_type", "status", "owner", "next_step", "impact", "source"]},
        )
        return {"status": "success", "project_id": pid, "supplier_signal_id": supplier_signal_id}

    def create_project_production_checklist(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        checklist = (data.get("checklist") or "").strip()
        if not checklist:
            return {"status": "validation_error", "error": "Checklist required"}

        self._ensure_project_production_checklist_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_production_checklist (
                project_id, area, checklist, status, owner, next_step, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("area") or "").strip() or "Project area",
                checklist,
                (data.get("status") or "").strip() or "Planned",
                (data.get("owner") or "").strip() or "Site Manager",
                (data.get("next_step") or "").strip() or "Follow up in production meeting",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        checklist_id = int(cur.lastrowid)
        self._log(
            entity_type="project_production_checklist",
            entity_id=str(checklist_id),
            action="project.production_checklist.created",
            before=None,
            after={"project_id": pid, "checklist_id": checklist_id, "checklist": checklist},
            meta={"changed_fields": ["area", "checklist", "status", "owner", "next_step"]},
        )
        return {"status": "success", "project_id": pid, "checklist_id": checklist_id}

    def create_project_quality_observation(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Quality observation title required"}

        self._ensure_project_quality_observation_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_quality_observation (
                project_id, area, title, severity, status, note, owner, linked_flow, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("area") or "").strip() or "Quality / General",
                title,
                (data.get("severity") or "").strip() or "Medium",
                (data.get("status") or "").strip() or "Open",
                (data.get("note") or "").strip(),
                (data.get("owner") or "").strip() or "Quality Lead",
                (data.get("linked_flow") or "").strip() or "Quality / Reporting",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        observation_id = int(cur.lastrowid)
        self._log(
            entity_type="project_quality_observation",
            entity_id=str(observation_id),
            action="project.quality_observation.created",
            before=None,
            after={"project_id": pid, "observation_id": observation_id, "title": title},
            meta={"changed_fields": ["area", "title", "severity", "status", "note", "owner", "linked_flow"]},
        )
        return {"status": "success", "project_id": pid, "observation_id": observation_id}

    def create_project_resource_request(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Resource request title required"}

        self._ensure_project_resource_request_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_resource_request (
                project_id, request_type, title, status, owner, needed_by, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("request_type") or "").strip() or "Staffing",
                title,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Resource Coordinator",
                (data.get("needed_by") or "").strip() or None,
                (data.get("source") or "").strip() or "Resources / Production",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        request_id = int(cur.lastrowid)
        self._log(
            entity_type="project_resource_request",
            entity_id=str(request_id),
            action="project.resource_request.created",
            before=None,
            after={"project_id": pid, "request_id": request_id, "title": title},
            meta={"changed_fields": ["request_type", "title", "status", "owner", "needed_by", "source"]},
        )
        return {"status": "success", "project_id": pid, "request_id": request_id}

    def create_project_contract_decision(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Contract decision title required"}

        self._ensure_project_contract_decision_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_contract_decision (
                project_id, title, status, owner, due_date, impact, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                title,
                (data.get("status") or "").strip() or "Pending approval",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("due_date") or "").strip() or None,
                (data.get("impact") or "").strip() or "Contract/governance follow-up",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        decision_id = int(cur.lastrowid)
        self._log(
            entity_type="project_contract_decision",
            entity_id=str(decision_id),
            action="project.contract_decision.created",
            before=None,
            after={"project_id": pid, "decision_id": decision_id, "title": title},
            meta={"changed_fields": ["title", "status", "owner", "due_date", "impact"]},
        )
        return {"status": "success", "project_id": pid, "decision_id": decision_id}

    def create_project_corporate_signal(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Corporate signal title required"}

        self._ensure_project_corporate_signal_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_corporate_signal (
                project_id, title, status, owner, linked_level, note, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                title,
                (data.get("status") or "").strip() or "Open",
                (data.get("owner") or "").strip() or "Portfolio Manager",
                (data.get("linked_level") or "").strip() or "Portfolio / Region",
                (data.get("note") or "").strip() or "Corporate alignment follow-up",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        signal_id = int(cur.lastrowid)
        self._log(
            entity_type="project_corporate_signal",
            entity_id=str(signal_id),
            action="project.corporate_signal.created",
            before=None,
            after={"project_id": pid, "signal_id": signal_id, "title": title},
            meta={"changed_fields": ["title", "status", "owner", "linked_level", "note"]},
        )
        return {"status": "success", "project_id": pid, "signal_id": signal_id}

    def create_project_wbs_entry(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        activity = (data.get("activity") or data.get("title") or "").strip()
        if not activity:
            return {"status": "validation_error", "error": "WBS activity required"}

        progress_raw = (data.get("progress") or "").strip()
        try:
            progress = int(float(progress_raw)) if progress_raw else 0
        except Exception:
            progress = 0
        progress = max(0, min(100, progress))

        self._ensure_project_wbs_entry_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_wbs_entry (
                project_id, phase, sub_area, work_package, activity, status, progress,
                start_date, end_date, owner, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("phase") or "").strip() or "Execution",
                (data.get("sub_area") or "").strip() or "Main Area",
                (data.get("work_package") or "").strip() or "WP-MAN",
                activity,
                (data.get("status") or "").strip() or "Planned",
                progress,
                (data.get("start_date") or "").strip() or None,
                (data.get("end_date") or "").strip() or None,
                (data.get("owner") or "").strip() or "Planning Lead",
                (data.get("source") or "").strip() or "WBS / Planning",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        wbs_entry_id = int(cur.lastrowid)
        self._log(
            entity_type="project_wbs_entry",
            entity_id=str(wbs_entry_id),
            action="project.wbs_entry.created",
            before=None,
            after={"project_id": pid, "wbs_entry_id": wbs_entry_id, "activity": activity},
            meta={
                "changed_fields": [
                    "phase",
                    "sub_area",
                    "work_package",
                    "activity",
                    "status",
                    "progress",
                    "start_date",
                    "end_date",
                    "owner",
                    "source",
                ]
            },
        )
        return {"status": "success", "project_id": pid, "wbs_entry_id": wbs_entry_id}

    def create_project_lifecycle_event(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        stage = (data.get("stage") or "").strip()
        if not stage:
            return {"status": "validation_error", "error": "Lifecycle stage required"}

        self._ensure_project_lifecycle_event_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_lifecycle_event (
                project_id, stage, status, owner, target_date, note, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                stage,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("target_date") or "").strip() or None,
                (data.get("note") or "").strip() or "Lifecycle follow-up",
                (data.get("source") or "").strip() or "Project structure / Governance",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        lifecycle_event_id = int(cur.lastrowid)
        self._log(
            entity_type="project_lifecycle_event",
            entity_id=str(lifecycle_event_id),
            action="project.lifecycle_event.created",
            before=None,
            after={"project_id": pid, "lifecycle_event_id": lifecycle_event_id, "stage": stage},
            meta={"changed_fields": ["stage", "status", "owner", "target_date", "note", "source"]},
        )
        return {"status": "success", "project_id": pid, "lifecycle_event_id": lifecycle_event_id}

    def create_project_command_signal(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Command signal title required"}

        self._ensure_project_command_signal_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_command_signal (
                project_id, domain, title, status, owner, destination, next_step, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("domain") or "").strip() or "Governance",
                title,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("destination") or "").strip() or f"/project/{pid}/reporting",
                (data.get("next_step") or "").strip() or "Resolve in command forum",
                (data.get("source") or "").strip() or "Project structure / Command",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        command_signal_id = int(cur.lastrowid)
        self._log(
            entity_type="project_command_signal",
            entity_id=str(command_signal_id),
            action="project.command_signal.created",
            before=None,
            after={"project_id": pid, "command_signal_id": command_signal_id, "title": title},
            meta={"changed_fields": ["domain", "title", "status", "owner", "destination", "next_step", "source"]},
        )
        return {"status": "success", "project_id": pid, "command_signal_id": command_signal_id}

    def create_project_command_override(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        domain = (data.get("domain") or "").strip()
        if not domain:
            return {"status": "validation_error", "error": "Command override domain required"}

        self._ensure_project_command_override_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_command_override (
                project_id, domain, status, owner, destination, note, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                domain,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("destination") or "").strip() or f"/project/{pid}/reporting",
                (data.get("note") or "").strip() or "Command ownership override",
                (data.get("source") or "").strip() or "Project structure / Command ownership",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        command_override_id = int(cur.lastrowid)
        self._log(
            entity_type="project_command_override",
            entity_id=str(command_override_id),
            action="project.command_override.created",
            before=None,
            after={"project_id": pid, "command_override_id": command_override_id, "domain": domain},
            meta={"changed_fields": ["domain", "status", "owner", "destination", "note", "source"]},
        )
        return {"status": "success", "project_id": pid, "command_override_id": command_override_id}

    def create_project_lifecycle_stage_override(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        stage = (data.get("stage") or "").strip()
        if not stage:
            return {"status": "validation_error", "error": "Lifecycle stage override requires stage"}

        self._ensure_project_lifecycle_stage_override_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_lifecycle_stage_override (
                project_id, stage, status, owner, note, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                stage,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("note") or "").strip() or "Lifecycle stage override",
                (data.get("source") or "").strip() or "Project structure / Lifecycle status",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        lifecycle_stage_override_id = int(cur.lastrowid)
        self._log(
            entity_type="project_lifecycle_stage_override",
            entity_id=str(lifecycle_stage_override_id),
            action="project.lifecycle_stage_override.created",
            before=None,
            after={
                "project_id": pid,
                "lifecycle_stage_override_id": lifecycle_stage_override_id,
                "stage": stage,
            },
            meta={"changed_fields": ["stage", "status", "owner", "note", "source"]},
        )
        return {
            "status": "success",
            "project_id": pid,
            "lifecycle_stage_override_id": lifecycle_stage_override_id,
        }

    def create_project_reporting_signal(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Reporting signal title required"}

        self._ensure_project_reporting_signal_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_reporting_signal (
                project_id, stream, title, status, owner, next_step, impact, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("stream") or "").strip() or "Project command center",
                title,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Project Manager",
                (data.get("next_step") or "").strip() or "Review in reporting forum",
                (data.get("impact") or "").strip() or "Feeds command center follow-up",
                (data.get("source") or "").strip() or "Project reporting / Manual signal",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        reporting_signal_id = int(cur.lastrowid)
        self._log(
            entity_type="project_reporting_signal",
            entity_id=str(reporting_signal_id),
            action="project.reporting_signal.created",
            before=None,
            after={"project_id": pid, "reporting_signal_id": reporting_signal_id, "title": title},
            meta={"changed_fields": ["stream", "title", "status", "owner", "next_step", "impact", "source"]},
        )
        return {"status": "success", "project_id": pid, "reporting_signal_id": reporting_signal_id}

    def create_project_schedule_signal(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        title = (data.get("title") or "").strip()
        if not title:
            return {"status": "validation_error", "error": "Schedule signal title required"}

        self._ensure_project_schedule_signal_table()
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO project_schedule_signal (
                project_id, area, title, status, owner, needed_by, next_step, source, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid,
                (data.get("area") or "").strip() or "Planning",
                title,
                (data.get("status") or "").strip() or "Pending",
                (data.get("owner") or "").strip() or "Planner",
                (data.get("needed_by") or "").strip() or "",
                (data.get("next_step") or "").strip() or "Review in lookahead forum",
                (data.get("source") or "").strip() or "Project schedule / Planning signal",
                now,
                self.actor_user_id,
            ),
        )
        self.db.commit()
        schedule_signal_id = int(cur.lastrowid)
        self._log(
            entity_type="project_schedule_signal",
            entity_id=str(schedule_signal_id),
            action="project.schedule_signal.created",
            before=None,
            after={"project_id": pid, "schedule_signal_id": schedule_signal_id, "title": title},
            meta={"changed_fields": ["area", "title", "status", "owner", "needed_by", "next_step", "source"]},
        )
        return {"status": "success", "project_id": pid, "schedule_signal_id": schedule_signal_id}

=======
>>>>>>> Stashed changes
    def set_invoice_approvers(
        self,
        pid: int,
        *,
        team_leader_user_id: int | None,
        project_manager_user_id: int | None,
    ) -> dict[str, Any]:
        wf_store = IncomingWorkflowStore(self.db)
        wf_store.set_project_approvers(
            pid,
            team_leader_user_id=team_leader_user_id,
            project_manager_user_id=project_manager_user_id,
            updated_by=self.actor_user_id,
        )
        wf_store.apply_project_mapping_to_pending_workflows(pid, actor_user_id=self.actor_user_id)
        return {"status": "success", "project_id": pid}

    def create_project_budget(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        total_amount_raw = data.get("total_amount")
        try:
            total_amount = float(total_amount_raw)
        except (TypeError, ValueError):
            total_amount = None
        currency = data.get("currency", "SEK")
        expected_profit_raw = data.get("expected_profit")
        try:
            expected_profit = float(expected_profit_raw)
        except (TypeError, ValueError):
            expected_profit = None
        expected_revenue = None
        if total_amount is not None and expected_profit is not None:
            expected_revenue = total_amount * (expected_profit / 100.0)
        fixed_costs = data.get("fixed_costs")
        variable_costs = data.get("variable_costs")
        notes = data.get("notes")

        if total_amount is None:
            return {
                "status": "validation_error",
                "project": project,
                "error": "Totalbelopp krävs",
                "categories": BudgetCategoryDAO(self.db).all(),
                "items": [],
                "summary": {"total": 0, "count": 0},
                "items_by_cat": {},
            }

        dao = BudgetDAO(self.db)
        budget_id = dao.create(
            total_amount,
            currency,
            expected_revenue,
            expected_profit,
            fixed_costs,
            variable_costs,
            notes,
            data.get("created_at"),
            data.get("updated_at"),
            data.get("created_by"),
            data.get("updated_by"),
        )

        try:
            self.db.execute("UPDATE project SET budget_id=? WHERE project_id=?", (budget_id, pid))
            self.db.commit()
        except Exception:
            pass

        categories = BudgetCategoryDAO(self.db).all()
        item_dao = BudgetItemDAO(self.db)
        for cat in categories:
            item_dao.create(
                budget_id,
                (cat["name"] if "name" in cat.keys() else ""),
                0,
                0,
                cat["category_id"],
            )

        try:
            self.projects.sync_budget_tasks(pid)
        except Exception:
            pass

        return {"status": "success", "budget_id": budget_id, "project_id": pid}

    def add_budget_items(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        budget_id = (project.get("raw") or {}).get("budget_id")
        if not budget_id:
            return {"status": "missing_budget", "project_id": pid}

        categories = BudgetCategoryDAO(self.db).all()
        item_dao = BudgetItemDAO(self.db)

        for cat in categories:
            cid = cat["category_id"]
            unit_cost = data.get(f"unit_cost_{cid}")
            unit_cost_val = 0
            if unit_cost not in (None, ""):
                try:
                    unit_cost_val = float(unit_cost)
                except ValueError:
                    pass
            line_total = unit_cost_val

            existing = self.db.execute(
                "SELECT budget_item_id FROM budget_item WHERE budget_id=? AND budget_category_id=?",
                (budget_id, cid),
            ).fetchone()

            cat_name = None
            try:
                cat_name = cat["name"]
            except Exception:
                cat_name = None
            cat_name = cat_name or ""

            if existing:
                item_dao.update(
                    existing["budget_item_id"],
                    budget_id,
                    cat_name,
                    unit_cost_val,
                    line_total,
                    cid,
                )
            else:
                item_dao.create(
                    budget_id,
                    cat_name,
                    unit_cost_val,
                    line_total,
                    cid,
                )

        try:
            self.projects.sync_budget_tasks(pid)
        except Exception:
            pass

        return {"status": "success", "project_id": pid, "budget_id": budget_id}

    def cleanup_budget_items(self, pid: int) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        budget_id = (project.get("raw") or {}).get("budget_id")
        if not budget_id:
            return {"status": "error", "message": "No budget"}, 400
        self.db.execute("DELETE FROM budget_item WHERE budget_id=? AND COALESCE(line_total,0)=0", (budget_id,))
        self.db.commit()
        try:
            self.projects.sync_budget_tasks(pid)
        except Exception:
            pass
        return {"status": "success"}, 200

    def restore_budget_defaults(self, pid: int) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        budget_id = (project.get("raw") or {}).get("budget_id")
        if not budget_id:
            return {"status": "error", "message": "No budget"}, 400

        categories = BudgetCategoryDAO(self.db).all()
        total_amount = 0
        try:
            total_amount = BudgetDAO(self.db).get(budget_id)["total_amount"] or 0
        except Exception:
            total_amount = 0

        perc_map = {
            "Projektering": 5,
            "Mark & Grund": 10,
            "Stomme": 17,
            "Yttertak & Tätt hus": 8,
            "Fönster & Dörrar": 4,
            "Invändiga ytskikt": 13,
            "VVS": 9,
            "El & Tele": 9,
            "Styr & Regler": 3,
            "Fast inredning": 5,
            "Hissar & Transport": 2,
            "Utemiljö": 3,
            "Tillfälliga arbeten": 4,
            "Byggledning & Administration": 3,
            "Oförutsett": 5,
        }
        mapped_total_perc = sum(perc_map.get(c["name"], 0) for c in categories)
        other_cats = [c for c in categories if c["name"] not in perc_map]
        remaining_amount = max(0.0, total_amount * (1 - mapped_total_perc / 100.0)) if total_amount else 0
        other_share = (remaining_amount / len(other_cats)) if other_cats else 0

        item_dao = BudgetItemDAO(self.db)
        for c in categories:
            existing = self.db.execute(
                "SELECT budget_item_id FROM budget_item WHERE budget_id=? AND budget_category_id=?",
                (budget_id, c["category_id"]),
            ).fetchone()
            if existing:
                continue
            pct = perc_map.get(c["name"])
            alloc = total_amount * (pct / 100.0) if pct is not None else other_share
            item_dao.create(
                budget_id,
                (c["name"] if "name" in c.keys() else ""),
                "",
                "",
                alloc,
                alloc,
                c["category_id"],
            )
        try:
            self.projects.sync_budget_tasks(pid)
        except Exception:
            pass
        return {"status": "success"}, 200

    def create_project_cost_estimate(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        total_amount = data.get("total_amount")
        currency = data.get("currency", "SEK")
        notes = data.get("notes")

        budget_id = (project.get("raw") or {}).get("budget_id")
        if budget_id:
            budget = BudgetDAO(self.db).get(budget_id)
            if budget is not None:
                try:
                    budget_total = budget["total_amount"]
                except Exception:
                    budget_total = None
                if budget_total is not None:
                    total_amount = budget_total

        if total_amount in (None, ""):
            return {"status": "missing_total", "project_id": pid}

        dao = CostEstimateDAO(self.db)
        ce_id = dao.create(
            total_amount,
            currency,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            notes,
            data.get("created_at"),
            data.get("updated_at"),
            data.get("created_by"),
            data.get("updated_by"),
        )

        try:
            self.db.execute("UPDATE project SET cost_estimate_id=? WHERE project_id=?", (ce_id, pid))
            self.db.commit()
        except Exception:
            pass

        return {"status": "success", "cost_estimate_id": ce_id, "project_id": pid}

    def add_cost_estimate_items(self, pid: int, data: Any) -> dict[str, Any]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "missing_project"}

        ce_id = (project.get("raw") or {}).get("cost_estimate_id")
        if not ce_id:
            return {"status": "missing_cost_estimate", "project_id": pid}

        cost_categories = self.db.execute(
            "SELECT * FROM cost_category ORDER BY name"
        ).fetchall()
        item_dao = CostEstimateItemDAO(self.db)

        for cc in cost_categories:
            ccid = cc["category_id"]
            name = data.get(f"item_name_{ccid}") or ""
            desc = data.get(f"item_description_{ccid}") or ""
            unit = data.get(f"unit_{ccid}") or ""
            quantity = data.get(f"quantity_{ccid}")
            unit_cost = data.get(f"unit_cost_{ccid}")

            if not any([name, desc, quantity, unit_cost]):
                continue

            qty_val = 0
            cost_val = 0
            if quantity not in (None, ""):
                try:
                    qty_val = float(quantity)
                except ValueError:
                    pass
            if unit_cost not in (None, ""):
                try:
                    cost_val = float(unit_cost)
                except ValueError:
                    pass
            line_total = qty_val * cost_val

            existing = self.db.execute(
                "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? AND item_category=?",
                (ce_id, str(ccid)),
            ).fetchone()

            if existing:
                item_dao.update(
                    existing["cost_estimate_item_id"],
                    ce_id,
                    name,
                    desc,
                    str(ccid),
                    unit,
                    qty_val,
                    cost_val,
                    line_total,
                )
            else:
                item_dao.create(
                    ce_id,
                    name,
                    desc,
                    str(ccid),
                    unit,
                    qty_val,
                    cost_val,
                    line_total,
                )

        return {"status": "success", "project_id": pid, "cost_estimate_id": ce_id}

    def add_cost_estimate_item_single(self, pid: int, data: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404

        ce_id = (project.get("raw") or {}).get("cost_estimate_id")
        if not ce_id:
            return {"status": "error", "message": "Cost estimate missing"}, 400

        payload = data or {}
        try:
            cid = int(payload.get("category_id"))
        except (TypeError, ValueError):
            return {"status": "error", "message": "Invalid category"}, 400

        name = (payload.get("item_name") or "").strip()
        desc = payload.get("item_description") or ""
        unit = payload.get("unit") or ""
        quantity = payload.get("quantity")
        unit_cost = payload.get("unit_cost")
        account_number = (payload.get("account_number") or "").strip() or None

        qty_val = 0
        cost_val = 0
        try:
            if quantity not in (None, ""):
                qty_val = float(quantity)
        except ValueError:
            pass
        try:
            if unit_cost not in (None, ""):
                cost_val = float(unit_cost)
        except ValueError:
            pass
        line_total = qty_val * cost_val

        CostEstimateItemDAO(self.db).create(
            ce_id,
            name or "Ny post",
            desc,
            str(cid),
            unit,
            qty_val,
            cost_val,
            line_total,
        )

        try:
            accounts_store = AccountsStore(self.db)
            defaults = accounts_store.get_settings()
            default_acct = account_number or (
                accounts_store.get_project_account(pid)
                or defaults.get("default_misc_account")
                or defaults.get("default_main_account")
            )
            if default_acct:
                row = self.db.execute(
                    "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? ORDER BY cost_estimate_item_id DESC LIMIT 1",
                    (ce_id,),
                ).fetchone()
                if row:
                    self.db.execute(
                        "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
                        (default_acct, row["cost_estimate_item_id"]),
                    )
                    self.db.commit()
        except Exception:
            pass

        return {"status": "success"}, 200

    def delete_cost_estimate_item(self, item_id: int) -> tuple[dict[str, Any], int]:
        ce_item_dao = CostEstimateItemDAO(self.db)
        item = ce_item_dao.get(item_id)
        if not item:
            return {"status": "error", "message": "Item not found"}, 404

        ce_item_dao.delete(item_id)
        return {"status": "success", "deleted_id": item_id}, 200

    def update_cost_estimate_item_account(self, item_id: int, account_number: str | None) -> tuple[dict[str, Any], int]:
        ce_item_dao = CostEstimateItemDAO(self.db)
        item = ce_item_dao.get(item_id)
        if not item:
            return {"status": "error", "message": "Item not found"}, 404

        if account_number:
            row = self.db.execute(
                "SELECT account_number FROM account WHERE account_number=? AND is_active=1",
                (account_number,),
            ).fetchone()
            if not row:
                return {"status": "error", "message": "Account not found or inactive"}, 400

        self.db.execute(
            "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
            (account_number, item_id),
        )
        self.db.commit()

        pid_row = self.db.execute(
            "SELECT project_id FROM project WHERE cost_estimate_id=?",
            (item["cost_estimate_id"],),
        ).fetchone()
        pid = pid_row["project_id"] if pid_row else None
        return {"status": "success", "item_id": item_id, "account_number": account_number, "project_id": pid}, 200

    def cleanup_cost_estimate(self, pid: int) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        ce_id = (project.get("raw") or {}).get("cost_estimate_id")
        if not ce_id:
            return {"status": "error", "message": "No cost estimate"}, 400
        self.db.execute("DELETE FROM cost_estimate_item WHERE cost_estimate_id=? AND COALESCE(line_total,0)=0", (ce_id,))
        self.db.commit()
        return {"status": "success"}, 200

    def restore_cost_defaults(self, pid: int) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        ce_id = (project.get("raw") or {}).get("cost_estimate_id")
        if not ce_id:
            return {"status": "error", "message": "No cost estimate"}, 400

        categories = BudgetCategoryDAO(self.db).all()
        cost_categories = self.db.execute("SELECT * FROM cost_category").fetchall()
        budget_totals_by_cat: dict[Any, Any] = {}
        budget_id = (project.get("raw") or {}).get("budget_id")
        if budget_id:
            rows = self.db.execute(
                "SELECT budget_category_id, SUM(line_total) AS total FROM budget_item WHERE budget_id=? GROUP BY budget_category_id",
                (budget_id,),
            ).fetchall()
            for r in rows:
                budget_totals_by_cat[r["budget_category_id"]] = r["total"] or 0

        ce_item_dao = CostEstimateItemDAO(self.db)
        default_acct = None
        try:
            accounts_store = AccountsStore(self.db)
            defaults = accounts_store.get_settings()
            default_acct = (
                accounts_store.get_project_account(pid)
                or defaults.get("default_misc_account")
                or defaults.get("default_main_account")
            )
        except Exception:
            default_acct = None
        for cc in cost_categories:
            bcat = next((c for c in categories if c["name"] == cc["budget_category_key"]), None)
            if bcat and budget_totals_by_cat.get(bcat["category_id"], 0) > 0:
                existing = self.db.execute(
                    "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? AND item_category=?",
                    (ce_id, str(cc["category_id"])),
                ).fetchone()
                if existing:
                    continue
                ce_item_dao.create(
                    ce_id,
                    cc["name"],
                    cc["description"] or "",
                    str(cc["category_id"]),
                    "",
                    0,
                    0,
                    0,
                )
                if default_acct:
                    try:
                        row = self.db.execute(
                            "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? AND item_category=? ORDER BY cost_estimate_item_id DESC LIMIT 1",
                            (ce_id, str(cc["category_id"])),
                        ).fetchone()
                        if row:
                            self.db.execute(
                                "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
                                (default_acct, row["cost_estimate_item_id"]),
                            )
                            self.db.commit()
                    except Exception:
                        pass

        return {"status": "success"}, 200

    def create_project_time_entry(
        self,
        pid: int,
        payload: dict[str, Any] | None,
        current_user: dict[str, Any] | None,
    ) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        try:
            entry = self.projects.create_time_entry(pid, payload or {}, current_user)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}, 400
        return {"status": "success", "entry": entry}, 201

    def update_time_entry(self, entry_id: int, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        try:
            entry = self.projects.update_time_entry(entry_id, payload or {})
        except LookupError:
            return {"status": "error", "message": "Time entry not found"}, 404
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}, 400
        return {"status": "success", "entry": entry}, 200

    def delete_time_entry(self, entry_id: int) -> tuple[dict[str, Any], int]:
        try:
            self.projects.delete_time_entry(entry_id)
        except LookupError:
            return {"status": "error", "message": "Time entry not found"}, 404
        return {"status": "success", "deleted_id": entry_id}, 200

    def create_project_diary_entry(
        self,
        pid: int,
        payload: dict[str, Any] | None,
        current_user: dict[str, Any] | None,
    ) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404
        try:
            entry = self.projects.create_diary_entry(pid, payload or {}, current_user)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}, 400
        return {"status": "success", "entry": entry}, 201

    def update_diary_entry(self, diary_id: int, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        try:
            entry = self.projects.update_diary_entry(diary_id, payload or {})
        except LookupError:
            return {"status": "error", "message": "Diary entry not found"}, 404
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}, 400
        return {"status": "success", "entry": entry}, 200

    def delete_diary_entry(self, diary_id: int) -> tuple[dict[str, Any], int]:
        try:
            self.projects.delete_diary_entry(diary_id)
        except LookupError:
            return {"status": "error", "message": "Diary entry not found"}, 404
        return {"status": "success", "deleted_id": diary_id}, 200

    def create_issue(
        self,
        pid: int,
        payload: dict[str, Any] | None,
        current_user: dict[str, Any] | None,
    ) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404

        data = payload or {}
        title = (data.get("issue_title") or data.get("title") or "").strip()
        desc = (data.get("issue_description") or data.get("description") or "").strip()
        issue_date = data.get("issue_date") or datetime.now(timezone.utc).date().isoformat()
        owner = (current_user or {}).get("user_id")
        if not title:
            return {"status": "error", "message": "Titel kravs"}, 400
        self.db.execute(
            """
            INSERT INTO issues (issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar, project_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (title, desc, issue_date, owner, data.get("issue_status"), data.get("issue_calendar"), pid),
        )
        self.db.commit()
        return {"status": "success"}, 200

    def delete_issue(self, pid: int, issue_id: int) -> tuple[dict[str, Any], int]:
        row = self.db.execute(
            "SELECT issue_id FROM issues WHERE issue_id=? AND project_id=?",
            (issue_id, pid),
        ).fetchone()
        if not row:
            return {"status": "error", "message": "Issue not found"}, 404
        self.db.execute("DELETE FROM issues WHERE issue_id=?", (issue_id,))
        self.db.commit()
        return {"status": "success", "deleted_id": issue_id}, 200

    def toggle_deviation(self, pid: int) -> tuple[dict[str, Any], int]:
        row = self.db.execute("SELECT project_id, diviation_exist FROM project WHERE project_id=?", (pid,)).fetchone()
        if not row:
            return {"status": "error", "message": "Project not found"}, 404
        current = row["diviation_exist"] or 0
        new_val = 0 if current else 1
        self.db.execute("UPDATE project SET diviation_exist=? WHERE project_id=?", (new_val, pid))
        self.db.commit()
        return {"status": "success", "project_id": pid, "diviation_exist": new_val}, 200

    def create_deviation(
        self,
        pid: int,
        payload: dict[str, Any] | None,
        current_user: dict[str, Any] | None,
    ) -> tuple[dict[str, Any], int]:
        project = self.projects.get_project(pid)
        if not project:
            return {"status": "error", "message": "Project not found"}, 404

        data = payload or {}
        title = (data.get("title") or "").strip()
        desc = (data.get("description") or "").strip()
        impact = (data.get("impact") or "").strip()
        creator = (current_user or {}).get("user_id")
        if not title:
            return {"status": "error", "message": "Titel kravs"}, 400
        self.db.execute(
            """
            INSERT INTO project_deviation (project_id, title, description, impact, created_by)
            VALUES (?, ?, ?, ?, ?)
            """,
            (pid, title, desc, impact, creator),
        )
        self.db.commit()
        return {"status": "success"}, 200

    def delete_deviation(self, pid: int, deviation_id: int) -> tuple[dict[str, Any], int]:
        row = self.db.execute(
            "SELECT deviation_id FROM project_deviation WHERE deviation_id=? AND project_id=?",
            (deviation_id, pid),
        ).fetchone()
        if not row:
            return {"status": "error", "message": "Deviation not found"}, 404
        self.db.execute("DELETE FROM project_deviation WHERE deviation_id=?", (deviation_id,))
        self.db.commit()
        return {"status": "success", "deleted_id": deviation_id}, 200

    def create_deviation_note(
        self,
        pid: int,
        deviation_id: int,
        payload: dict[str, Any] | None,
        current_user: dict[str, Any] | None,
    ) -> tuple[dict[str, Any], int]:
        dev = self.db.execute(
            "SELECT deviation_id FROM project_deviation WHERE deviation_id=? AND project_id=?",
            (deviation_id, pid),
        ).fetchone()
        if not dev:
            return {"status": "error", "message": "Deviation not found"}, 404

        data = payload or {}
        note_text = (data.get("note") or "").strip()
        if not note_text:
            return {"status": "error", "message": "Anteckning kravs"}, 400
        creator = (current_user or {}).get("user_id")
        cur = self.db.execute(
            """
            INSERT INTO project_deviation_note (deviation_id, note, created_by)
            VALUES (?, ?, ?)
            """,
            (deviation_id, note_text, creator),
        )
        self.db.commit()
        note_id = cur.lastrowid
        note_row = self.db.execute(
            """
            SELECT n.*, u.username AS creator_name
              FROM project_deviation_note n
              LEFT JOIN user u ON u.user_id = n.created_by
             WHERE n.note_id=?
            """,
            (note_id,),
        ).fetchone()
        fallback = {"note_id": note_id, "note": note_text}
        return {"status": "success", "note": dict(note_row) if note_row else fallback}, 201

    def delete_deviation_note(self, deviation_id: int, note_id: int) -> tuple[dict[str, Any], int]:
        row = self.db.execute(
            "SELECT note_id FROM project_deviation_note WHERE note_id=? AND deviation_id=?",
            (note_id, deviation_id),
        ).fetchone()
        if not row:
            return {"status": "error", "message": "Note not found"}, 404
        self.db.execute("DELETE FROM project_deviation_note WHERE note_id=?", (note_id,))
        self.db.commit()
        return {"status": "success", "deleted_id": note_id}, 200

    def _log(
        self,
        *,
        entity_type: str,
        entity_id: str,
        action: str,
        before: dict[str, Any] | None,
        after: dict[str, Any] | None,
        meta: dict[str, Any] | None,
    ) -> None:
        if not safe_log_mutation or not self.logger:
            return
        safe_log_mutation(
            logger=self.logger,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            actor_user_id=self.actor_user_id,
            before=before,
            after=after,
            meta=meta,
        )
