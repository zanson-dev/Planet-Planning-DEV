from __future__ import annotations

<<<<<<< Updated upstream
import importlib.util
from typing import Any
from pathlib import Path
=======
from typing import Any
>>>>>>> Stashed changes

from dao.budget_category_dao import BudgetCategoryDAO
from dao.generated_daos import BudgetDAO, CostEstimateDAO
from invoices.models.accounting import AccountsStore
from invoices.models.workflow import IncomingWorkflowStore
from services.project_service import ProjectService


class ProjectQueryService:
    """Query-oriented service for project views during ERP refactor."""

    _BUDGET_PERCENT_BLUEPRINT = {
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

    _DEMO_PROJECT_DOCUMENTS = [
        {
            "kind": "Ritning",
            "title": "A-101 Plan 01 Samordning",
            "revision": "Rev B",
            "status": "Godkänd för produktion",
            "approval": "Produktionsgodkand av projektledning",
            "linked_area": "Etapp 1 / Installation",
            "source": "Autodesk ACC-motsvarighet",
        },
        {
            "kind": "Modell",
            "title": "MEP Coordination Modell",
            "revision": "v3",
            "status": "Granskad",
            "approval": "Samgranskad med installation och VS",
            "linked_area": "Ventilation zon B",
            "source": "BIM Collaborate-motsvarighet",
        },
        {
            "kind": "Dokument",
            "title": "APD-plan och arbetsberedning",
            "revision": "Rev A",
            "status": "Delad med produktion",
            "approval": "Redo for arbetsberedning",
            "linked_area": "Platslogistik / Dagbok",
            "source": "Docs-motsvarighet",
        },
    ]

    _DEMO_PROJECT_DOCUMENT_REVISION_LOG = [
        {
            "document_title": "A-101 Plan 01 Samordning",
            "revision": "Rev A",
            "event": "Publicerad for samgranskning",
            "owner": "Projektering",
            "linked_flow": "Tidsplan / Etapp 1",
        },
        {
            "document_title": "A-101 Plan 01 Samordning",
            "revision": "Rev B",
            "event": "Godkand for produktion efter platsmote",
            "owner": "Projektledning",
            "linked_flow": "Produktion / Installation",
        },
        {
            "document_title": "MEP Coordination Modell",
            "revision": "v3",
            "event": "Samgranskad och frislappt till arbetsberedning",
            "owner": "Samordning BIM",
            "linked_flow": "Dagbok / Ventilation zon B",
        },
    ]

    _DEMO_PROJECT_DOCUMENT_LINKS = [
        {
            "surface": "Huvudtidplan",
            "destination": "Kopplad till etapp och arbetsmoment i ganttplanen",
        },
        {
            "surface": "Dagbok",
            "destination": "Anvands som underlag vid daglig uppfoljning och arbetsberedning",
        },
        {
            "surface": "Arenden och avvikelser",
            "destination": "Kan forklaras som beslutsunderlag vid samordning, RFI och andringar",
        },
    ]
<<<<<<< Updated upstream
    _DEMO_PROJECT_DOCUMENT_APPROVALS = [
        {
            "document_title": "A-101 Plan 01 Samordning",
            "gate": "Production release",
            "status": "Approved",
            "owner": "Projectledning",
            "next_step": "Frisläppt till site execution och arbetsberedning",
        },
        {
            "document_title": "MEP Coordination Modell",
            "gate": "Coordination review",
            "status": "Reviewed",
            "owner": "BIM samordning",
            "next_step": "Används som underlag vid zonplanering och avstämning",
        },
        {
            "document_title": "APD-plan och arbetsberedning",
            "gate": "Site readiness",
            "status": "Shared",
            "owner": "Platsledning",
            "next_step": "Bekräfta safe start och daglig genomgång",
        },
    ]
=======
>>>>>>> Stashed changes

    _DEMO_PROJECT_CORPORATE_CONTEXT = {
        "company": "Kalkyl Construction Group",
        "business_area": "Building Sweden",
        "region": "Region West",
        "department": "Goteborg Department",
        "portfolio": "Residential Portfolio",
    }

    _DEMO_PROJECT_LIFECYCLE = [
        {"stage": "Market / Opportunity", "status": "done"},
        {"stage": "Tender / Estimating", "status": "done"},
        {"stage": "Contract Signing", "status": "done"},
        {"stage": "Project Start", "status": "done"},
        {"stage": "Planning", "status": "active"},
        {"stage": "Procurement", "status": "next"},
        {"stage": "Production", "status": "next"},
        {"stage": "Monitoring & Reporting", "status": "next"},
        {"stage": "Completion", "status": "future"},
        {"stage": "Warranty / Aftermarket", "status": "future"},
    ]

    _DEMO_PROJECT_PROCUREMENT = [
        {
            "supplier": "DEMO Incoming Approved Leverantor AB",
            "category": "Materials",
            "type": "Supplier invoice / materials",
            "status": "approved",
            "purchase_ref": "PO-2401",
            "value": 184000.0,
            "next_step": "Allocated to project economy",
        },
        {
            "supplier": "DEMO Incoming Pending Leverantor AB",
            "category": "Subcontractors",
            "type": "Pending incoming approval",
            "status": "pending",
            "purchase_ref": "PO-2402",
            "value": 92000.0,
            "next_step": "Awaiting project approval and account mapping",
        },
        {
            "supplier": "DEMO Ramavtal VS installation",
            "category": "Framework contract",
            "type": "Subcontractor agreement",
            "status": "active",
            "purchase_ref": "AGR-1001",
            "value": 1850000.0,
            "next_step": "Feeds procurement and production planning",
        },
    ]
<<<<<<< Updated upstream
    _DEMO_PROJECT_PURCHASE_ORDERS = [
        {
            "reference": "PO-2401",
            "supplier": "DEMO Incoming Approved Leverantor AB",
            "package": "Ventilation och installationsmaterial",
            "status": "allocated",
            "value": 184000.0,
            "linked_flow": "Incoming invoice approved and allocated",
        },
        {
            "reference": "PO-2402",
            "supplier": "DEMO Incoming Pending Leverantor AB",
            "package": "Montage och site support",
            "status": "pending_approval",
            "value": 92000.0,
            "linked_flow": "Waiting for project approval and account mapping",
        },
    ]
    _DEMO_PROJECT_SUBCONTRACTORS = [
        {
            "name": "DEMO Ramavtal VS installation",
            "discipline": "VVS / UE",
            "contract_ref": "AGR-1001",
            "status": "mobilized",
            "scope": "VS installation package",
            "next_step": "Feeds lookahead planning and site coordination",
        },
        {
            "name": "DEMO Incoming Pending Leverantor AB",
            "discipline": "Site logistics",
            "contract_ref": "UE-2402",
            "status": "pending_start",
            "scope": "Temporary site support and lifts",
            "next_step": "Start after approval and PO release",
        },
    ]
    _DEMO_PROJECT_CHANGE_ORDERS = [
        {
            "reference": "ATA-2403",
            "title": "Extra kabeldragning zon B",
            "source": "Deviation / omprojektering",
            "status": "customer_approved",
            "value": 18000.0,
            "impact": "Should feed project economy and invoice basis",
        },
        {
            "reference": "CO-2404",
            "title": "Tillkommande montage runt ventilationsschakt",
            "source": "Site coordination / procurement",
            "status": "draft",
            "value": 24000.0,
            "impact": "Pending pricing and customer confirmation",
        },
    ]
    _DEMO_PROJECT_RECENT_ACTIVITY = [
        {
            "when": "2026-03-11",
            "stream": "Diary",
            "title": "Dagbok uppdaterad för etapp 1",
            "impact": "Feeds project status and safety follow-up",
        },
        {
            "when": "2026-03-11",
            "stream": "Time",
            "title": "3.5h logged on extra cable routing",
            "impact": "Feeds pricing, invoice basis and actual cost",
        },
        {
            "when": "2026-03-10",
            "stream": "Deviation",
            "title": "Extra kabeldragning registrerad",
            "impact": "Feeds ÄTA and customer approval dialogue",
        },
        {
            "when": "2026-03-09",
            "stream": "Documents",
            "title": "A-101 revision approved for production",
            "impact": "Feeds planning and production execution",
        },
    ]
    _DEMO_PROJECT_RISKS = [
        {
            "id": "R-2401",
            "title": "Kabelomdragning kan ge ÄTA och tidplanstapp",
            "category": "Production / Change",
            "severity": "High",
            "status": "Open",
            "trigger": "Extra kabeldragning i zon B och pågående omprojektering.",
            "mitigation": "Lås underlag via ritningsrevision, prissäkra ÄTA och följ upp i veckorapport.",
            "owner": "Project Manager",
            "linked_flow": "Procurement / Reporting / Deviations",
        },
        {
            "id": "R-2402",
            "title": "Pending supplier approval kan stoppa site support",
            "category": "Procurement / Supplier",
            "severity": "Medium",
            "status": "Watching",
            "trigger": "PO-2402 väntar på approval och account mapping.",
            "mitigation": "Frigör approval chain och koppla konto/projekt innan startfönster.",
            "owner": "Team Leader",
            "linked_flow": "Incoming invoice workflow / Procurement",
        },
        {
            "id": "R-2403",
            "title": "Dokumentrevision måste vara låst före nästa etappstart",
            "category": "Documents / Planning",
            "severity": "Medium",
            "status": "Mitigating",
            "trigger": "Produktion är beroende av A-101 och samgranskad modell.",
            "mitigation": "Behåll produktionsgodkänd revision som enda utförandeunderlag i fält.",
            "owner": "Document Controller",
            "linked_flow": "Documents / Schedule / Diary",
        },
    ]
    _DEMO_PROJECT_RISK_SIGNALS = [
        {
            "source": "Deviation",
            "signal": "ÄTA-risk från extra kabeldragning",
            "effect": "Kan påverka marginal, fakturaunderlag och kunddialog.",
        },
        {
            "source": "Incoming workflow",
            "signal": "Leverantörsflöde väntar på godkännande",
            "effect": "Kan försena site support och procurement-release.",
        },
        {
            "source": "Documents",
            "signal": "Ritningsrevision kräver fortsatt låsning mot produktion",
            "effect": "Minskar risk för omtag och fel i utförande.",
        },
    ]

    def _load_companion_mock_gateway(self):
        module_path = (
            Path(__file__).resolve().parents[2]
            / "pp_mobile_companion"
            / "backend"
            / "app"
            / "integrations"
            / "main_app"
            / "mock_gateway.py"
        )
        if not module_path.is_file():
            return None
        spec = importlib.util.spec_from_file_location("pp_mobile_companion_mock_gateway_reporting", module_path)
        if not spec or not spec.loader:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _build_mobile_companion_handoff(self) -> list[dict[str, str]]:
        companion_gateway = self._load_companion_mock_gateway()
        if companion_gateway is None:
            return []

        try:
            work_orders = companion_gateway.list_mobile_work_orders_for_user(external_user_id="1")
        except Exception:
            work_orders = []
        try:
            mobile_time_entry = companion_gateway.create_mobile_time_entry_for_user(
                external_user_id="1",
                payload={
                    "work_order_id": 101,
                    "entry_type": "work",
                    "started_at": "2026-03-23T07:00:00",
                    "ended_at": "2026-03-23T10:30:00",
                    "status": "submitted",
                    "comment": "Field handoff to web reporting",
                },
            )
        except Exception:
            mobile_time_entry = None

        handoff: list[dict[str, str]] = []
        if work_orders:
            first = work_orders[0]
            handoff.append(
                {
                    "step": "Work order assigned",
                    "status": str(first.get("title") or "-"),
                    "detail": f"{first.get('project_name') or '-'} / {first.get('external_project_id') or '-'}",
                }
            )
        if mobile_time_entry:
            handoff.append(
                {
                    "step": "Time entry created",
                    "status": str(mobile_time_entry.get("status") or "-"),
                    "detail": f"{mobile_time_entry.get('work_order_title') or '-'} / {mobile_time_entry.get('external_project_id') or '-'}",
                }
            )
        if work_orders or mobile_time_entry:
            handoff.append(
                {
                    "step": "Web impact",
                    "status": "Ready for reporting",
                    "detail": "Field signals are prepared to flow into project reporting, production and analytics.",
                }
            )
        return handoff
    _DEMO_PROJECT_CHECKLISTS = [
        {
            "area": "Installationszon B",
            "checklist": "Daglig produktionskontroll",
            "status": "Completed",
            "owner": "Site Manager",
            "next_step": "Used in daily report and quality review",
        },
        {
            "area": "Ventilationsschakt",
            "checklist": "Arbetsberedning / safe start",
            "status": "In review",
            "owner": "Production Manager",
            "next_step": "Lock revision and release next work package",
        },
    ]
=======
>>>>>>> Stashed changes

    _DEMO_PROJECT_RESOURCES = {
        "staffing": [
            {
                "resource": "Project Manager",
                "owner": "demo_admin",
                "allocation": "100%",
                "source": "Governance and finance coordination",
            },
            {
                "resource": "Site Manager",
                "owner": "demo_pm",
                "allocation": "80%",
                "source": "Production and diary follow-up",
            },
            {
                "resource": "Project Engineer",
                "owner": "demo_eng",
                "allocation": "60%",
                "source": "Time, issues and document coordination",
            },
        ],
        "machines": [
            {
                "asset": "Tower Crane KC-12",
                "status": "Booked",
                "window": "Phase 2-4",
                "source": "Production planning",
            },
            {
                "asset": "Telehandler 18m",
                "status": "Active on site",
                "window": "Current week",
                "source": "Site logistics",
            },
        ],
        "materials": [
            {
                "category": "Concrete and rebar",
                "status": "Secured",
                "coverage": "Foundation package",
                "source": "Procurement / approved invoice",
            },
            {
                "category": "VS installation package",
                "status": "Planned",
                "coverage": "Main installation stage",
                "source": "Framework agreement",
            },
        ],
    }

    def __init__(self, db: Any) -> None:
        self.db = db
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

    def _build_project_documents(self, project: dict[str, Any] | None) -> list[dict[str, Any]]:
        if not project:
            return []
        self._ensure_project_document_entry_table()
        project_name = str(project.get("project") or project.get("name") or "").strip()
        documents: list[dict[str, Any]] = []
        rows = self.db.execute(
            """
            SELECT kind, title, revision, status, approval, linked_area, source
              FROM project_document_entry
             WHERE project_id=?
             ORDER BY document_id DESC
            """,
            (project.get("id"),),
        ).fetchall()
        for row in rows:
            enriched = dict(row)
            enriched["project_name"] = project_name
            documents.append(enriched)
        if not project_name.startswith("DEMO -"):
            return documents
=======
    def _build_project_documents(self, project: dict[str, Any] | None) -> list[dict[str, Any]]:
        if not project:
            return []
        project_name = str(project.get("project") or project.get("name") or "").strip()
        if not project_name.startswith("DEMO -"):
            return []
        documents: list[dict[str, Any]] = []
>>>>>>> Stashed changes
        for item in self._DEMO_PROJECT_DOCUMENTS:
            enriched = dict(item)
            enriched["project_name"] = project_name
            documents.append(enriched)
        return documents

    def _build_project_corporate_context(self, project: dict[str, Any]) -> dict[str, Any]:
        raw = project.get("raw") or {}
        client_row = None
        if project.get("client_id"):
            client_row = self.db.execute(
                """
                SELECT cl.fullname AS client_name,
                       COALESCE(co.company_name, cl.company_name) AS company_name
                  FROM clientlist cl
                  LEFT JOIN companies co ON co.company_id = cl.company_id
                 WHERE cl.client_id=?
                """,
                (project.get("client_id"),),
            ).fetchone()

        context = dict(self._DEMO_PROJECT_CORPORATE_CONTEXT)
        if client_row:
            context["client_name"] = client_row["client_name"]
            context["customer_company"] = client_row["company_name"]
        else:
            context["client_name"] = None
            context["customer_company"] = None
        context["project_name"] = project.get("project") or project.get("name")
        context["project_id"] = project.get("id")
        context["description"] = raw.get("description") or project.get("description") or ""
        return context

    def _build_project_command_structure(self, project: dict[str, Any]) -> list[dict[str, Any]]:
        pid = project.get("id")
        wf_store = IncomingWorkflowStore(self.db)
        approvers = (wf_store.get_project_approvers(int(pid)) or {}) if pid else {}
        user_ids = [
            approvers.get("team_leader_user_id"),
            approvers.get("project_manager_user_id"),
        ]
        user_rows = []
        if any(user_ids):
            placeholders = ",".join("?" for _ in [uid for uid in user_ids if uid])
            user_rows = self.db.execute(
                f"SELECT user_id, username FROM user WHERE user_id IN ({placeholders})",
                tuple(uid for uid in user_ids if uid),
            ).fetchall()
        users_by_id = {row["user_id"]: row["username"] for row in user_rows}

        return [
            {
                "domain": "Governance",
                "owner": users_by_id.get(approvers.get("project_manager_user_id")) or "Project Manager pending",
                "status": "Active",
                "destination": f"/project/{project['id']}/details",
            },
            {
                "domain": "Contract",
                "owner": "Linked to client and company contracts",
                "status": "Mapped",
                "destination": f"/project/{project['id']}/contract",
            },
            {
                "domain": "Finance",
                "owner": "Budget / Cost estimate / Invoices",
                "status": "Active",
                "destination": f"/project/{project['id']}/budget",
            },
            {
                "domain": "Planning",
                "owner": "Gantt / Main schedule",
                "status": "Active",
                "destination": f"/project/{project['id']}/schedule",
            },
            {
<<<<<<< Updated upstream
                "domain": "Production",
                "owner": "Daily logs / site reports / checklists",
                "status": "Active",
                "destination": f"/project/{project['id']}/production",
            },
            {
=======
>>>>>>> Stashed changes
                "domain": "Documents & Drawings",
                "owner": "Document controller equivalent",
                "status": "Active",
                "destination": f"/project/{project['id']}/documents",
            },
            {
                "domain": "Quality & Safety",
                "owner": "Issues / Deviations / Diary",
                "status": "Active",
<<<<<<< Updated upstream
                "destination": f"/project/{project['id']}/quality",
=======
                "destination": f"/project/{project['id']}/deviations",
>>>>>>> Stashed changes
            },
            {
                "domain": "Resources",
                "owner": "Staffing / Machines / Materials",
                "status": "Active",
                "destination": f"/project/{project['id']}/resources",
            },
            {
<<<<<<< Updated upstream
                "domain": "Risks",
                "owner": "Risk register / mitigations / triggers",
                "status": "Active",
                "destination": f"/project/{project['id']}/risks",
            },
            {
                "domain": "Reporting",
                "owner": "Dashboard and economy follow-up",
                "status": "Active",
                "destination": f"/project/{project['id']}/reporting",
=======
                "domain": "Reporting",
                "owner": "Dashboard and economy follow-up",
                "status": "Active",
                "destination": "/dashboards",
>>>>>>> Stashed changes
            },
        ]

    def _build_project_wbs_preview(self, project: dict[str, Any]) -> list[dict[str, Any]]:
        pid = project.get("id")
        tasks = self.projects.get_tasks(pid) if pid else []
        preview: list[dict[str, Any]] = []
        for index, task in enumerate(tasks[:3], start=1):
            preview.append(
                {
                    "phase": "Execution" if index > 1 else "Planning",
                    "sub_area": "Main Area",
                    "work_package": f"WP-{index:02d}",
                    "activity": task.get("name") or f"Activity {index}",
                }
            )
        return preview

<<<<<<< Updated upstream
    def _build_project_wbs_breakdown(self, project: dict[str, Any]) -> list[dict[str, Any]]:
        pid = project.get("id")
        tasks = self.projects.get_tasks(pid) if pid else []
        breakdown: list[dict[str, Any]] = []
        for index, task in enumerate(tasks[:6], start=1):
            progress = int(task.get("progress") or 0)
            if index == 1:
                phase = "Planning"
                sub_area = "Mobilisering"
            elif index in {2, 3}:
                phase = "Execution"
                sub_area = "Installation"
            else:
                phase = "Execution"
                sub_area = "Completion & Handover"

            breakdown.append(
                {
                    "phase": phase,
                    "sub_area": sub_area,
                    "work_package": f"WP-{index:02d}",
                    "activity": task.get("name") or f"Activity {index}",
                    "task_name": task.get("name") or f"Task {index}",
                    "start_date": task.get("start_date") or "-",
                    "end_date": task.get("end_date") or "-",
                    "progress": progress,
                    "status": "done" if progress >= 100 else "active" if progress > 0 else "planned",
                }
            )
        return breakdown

    def _load_project_wbs_entries(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_wbs_entry_table()
        rows = self.db.execute(
            """
            SELECT phase, sub_area, work_package, activity, status, progress,
                   start_date, end_date, owner, source, created_at
              FROM project_wbs_entry
             WHERE project_id=?
             ORDER BY wbs_entry_id DESC
            """,
            (pid,),
        ).fetchall()
        mapped: list[dict[str, Any]] = []
        for row in rows:
            try:
                progress = int(row["progress"] or 0)
            except Exception:
                progress = 0
            mapped.append(
                {
                    "phase": row["phase"] or "Execution",
                    "sub_area": row["sub_area"] or "Main Area",
                    "work_package": row["work_package"] or "WP-MAN",
                    "activity": row["activity"] or "-",
                    "task_name": row["activity"] or "-",
                    "start_date": row["start_date"] or "-",
                    "end_date": row["end_date"] or "-",
                    "progress": max(0, min(100, progress)),
                    "status": row["status"] or "Planned",
                    "owner": row["owner"] or "-",
                    "source": row["source"] or "-",
                    "created_at": row["created_at"] or "-",
                }
            )
        return mapped

    def _load_project_lifecycle_events(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_lifecycle_event_table()
        rows = self.db.execute(
            """
            SELECT stage, status, owner, target_date, note, source, created_at
              FROM project_lifecycle_event
             WHERE project_id=?
             ORDER BY lifecycle_event_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_command_signals(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_command_signal_table()
        rows = self.db.execute(
            """
            SELECT domain, title, status, owner, destination, next_step, source, created_at
              FROM project_command_signal
             WHERE project_id=?
             ORDER BY command_signal_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_command_overrides(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_command_override_table()
        rows = self.db.execute(
            """
            SELECT domain, status, owner, destination, note, source, created_at
              FROM project_command_override
             WHERE project_id=?
             ORDER BY command_override_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_lifecycle_stage_overrides(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_lifecycle_stage_override_table()
        rows = self.db.execute(
            """
            SELECT stage, status, owner, note, source, created_at
              FROM project_lifecycle_stage_override
             WHERE project_id=?
             ORDER BY lifecycle_stage_override_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_reporting_signals(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_reporting_signal_table()
        rows = self.db.execute(
            """
            SELECT stream, title, status, owner, next_step, impact, source, created_at
              FROM project_reporting_signal
             WHERE project_id=?
             ORDER BY reporting_signal_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_schedule_signals(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_schedule_signal_table()
        rows = self.db.execute(
            """
            SELECT area, title, status, owner, needed_by, next_step, source, created_at
              FROM project_schedule_signal
             WHERE project_id=?
             ORDER BY schedule_signal_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def _load_project_supplier_signals(self, pid: int) -> list[dict[str, Any]]:
        self._ensure_project_supplier_signal_table()
        rows = self.db.execute(
            """
            SELECT supplier, signal_type, status, owner, next_step, impact, source, created_at
              FROM project_supplier_signal
             WHERE project_id=?
             ORDER BY supplier_signal_id DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(row) for row in rows]

=======
>>>>>>> Stashed changes
    def _get_related_project_contracts(self, project: dict[str, Any]) -> list[dict[str, Any]]:
        client_id = project.get("client_id")
        if not client_id:
            return []
        rows = self.db.execute(
            """
            SELECT title, contract_type, status, start_date, end_date, contract_value
              FROM client_contracts
             WHERE client_id=?
             ORDER BY COALESCE(end_date, '9999-12-31') ASC, title COLLATE NOCASE
             LIMIT 3
            """,
            (client_id,),
        ).fetchall()
        return [dict(row) for row in rows]

<<<<<<< Updated upstream
    def _build_project_corporate_hierarchy(self, project: dict[str, Any]) -> list[dict[str, Any]]:
        context = self._build_project_corporate_context(project)
        return [
            {"level": "Corporation", "name": context["company"], "owner": "Group"},
            {"level": "Business Area", "name": context["business_area"], "owner": "Business Area Manager"},
            {"level": "Region", "name": context["region"], "owner": "Regional Manager"},
            {"level": "Department", "name": context["department"], "owner": "Department Manager"},
            {"level": "Portfolio", "name": context["portfolio"], "owner": "Portfolio lead"},
            {"level": "Project", "name": context["project_name"], "owner": "Project Manager"},
        ]

=======
>>>>>>> Stashed changes
    def get_project_schedule_bundle(self, pid: int) -> dict[str, Any] | None:
        self.projects.sync_budget_tasks(pid)
        project, tasks = self.projects.get_project_with_tasks(pid)
        if not project:
            return None
        summary = self.projects.get_project_summary(pid)
<<<<<<< Updated upstream
        schedule_signals = self._load_project_schedule_signals(pid)
        supplier_signals = self._load_project_supplier_signals(pid)
        wbs_rows = self._build_project_wbs_breakdown(project)
        docs = self._build_project_documents(project)
        demo_approvals = (
            [dict(row) for row in self._DEMO_PROJECT_DOCUMENT_APPROVALS]
            if str(project.get("project") or "").startswith("DEMO -")
            else []
        )
        document_readiness = {
            "approved": sum(1 for row in docs if str(row.get("status") or "").lower().startswith("godk")),
            "reviewed": sum(1 for row in docs if str(row.get("status") or "").lower() == "granskad"),
            "shared": sum(1 for row in docs if "delad" in str(row.get("status") or "").lower()),
            "gates": len(demo_approvals),
        }
        release_rows = []
        for doc in docs[:3]:
            gate_row = next(
                (row for row in demo_approvals if row.get("document_title") == doc.get("title")),
                None,
            )
            release_rows.append(
                {
                    "title": doc.get("title") or "-",
                    "revision": doc.get("revision") or "-",
                    "status": doc.get("status") or "-",
                    "linked_area": doc.get("linked_area") or "-",
                    "gate": (gate_row or {}).get("gate") or "Document control",
                    "next_step": (gate_row or {}).get("next_step")
                    or doc.get("approval")
                    or "Prepare planning handoff",
                }
            )
        wbs_summary = {
            "phases": len({row["phase"] for row in wbs_rows}),
            "work_packages": len({row["work_package"] for row in wbs_rows}),
            "active_packages": sum(1 for row in wbs_rows if row.get("status") == "active"),
            "schedule_signals": len(schedule_signals),
            "open_schedule_signals": sum(
                1
                for row in schedule_signals
                if str(row.get("status") or "").lower() in {"pending", "open", "planned", "active", "watching", "in progress"}
            ),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
        }
=======
>>>>>>> Stashed changes
        return {
            "project": project,
            "tasks": tasks,
            "summary": summary,
<<<<<<< Updated upstream
            "wbs_rows": wbs_rows[:5],
            "wbs_summary": wbs_summary,
            "document_readiness": document_readiness,
            "release_rows": release_rows,
            "schedule_signals": schedule_signals,
            "supplier_signals": supplier_signals,
        }

    def get_project_economy_overview_bundle(self) -> dict[str, Any]:
        self._ensure_project_change_order_table()
        self._ensure_project_supplier_signal_table()
        self._ensure_project_risk_table()
=======
        }

    def get_project_economy_overview_bundle(self) -> dict[str, Any]:
>>>>>>> Stashed changes
        rows = self.db.execute(
            """
            WITH p AS (
              SELECT project_id, project, budget_id, cost_estimate_id
                FROM project
               WHERE archive_id IS NULL
            ),
            bsum AS (
              SELECT b.budget_id AS budget_id,
                     COALESCE(SUM(COALESCE(bi.line_total, 0)), 0) AS budget_items_total
                FROM budget b
                LEFT JOIN budget_item bi ON bi.budget_id = b.budget_id
               GROUP BY b.budget_id
            ),
            csum AS (
              SELECT ce.cost_estimate_id AS cost_estimate_id,
                     COALESCE(SUM(COALESCE(cei.line_total, 0)), 0) AS cost_estimate_items_total
                FROM cost_estimate ce
                LEFT JOIN cost_estimate_item cei ON cei.cost_estimate_id = ce.cost_estimate_id
               GROUP BY ce.cost_estimate_id
            ),
            o AS (
              SELECT project_id,
                     COALESCE(SUM(CASE WHEN status='draft' THEN COALESCE(total_gross, 0) ELSE 0 END), 0) AS outgoing_draft_total,
                     COALESCE(SUM(CASE WHEN status='sent' THEN COALESCE(total_gross, 0) ELSE 0 END), 0) AS outgoing_sent_total,
                     COALESCE(SUM(CASE WHEN status='paid' THEN COALESCE(total_gross, 0) ELSE 0 END), 0) AS outgoing_paid_total
                FROM outgoing_invoice
               GROUP BY project_id
            ),
            ia AS (
              SELECT a.project_id AS project_id,
                     COALESCE(SUM(COALESCE(a.amount, 0)), 0) AS incoming_approved_total
                FROM incoming_invoice_allocation a
                JOIN incoming_invoice i ON i.incoming_id = a.incoming_id
               WHERE a.is_active=1
                 AND a.project_id IS NOT NULL
                 AND i.status='approved'
               GROUP BY a.project_id
            ),
            ip AS (
              SELECT w.project_id AS project_id,
                     COUNT(*) AS incoming_pending_count,
                     COALESCE(SUM(COALESCE(i.amount, 0)), 0) AS incoming_pending_total
                FROM incoming_invoice_workflow w
                JOIN incoming_invoice i ON i.incoming_id = w.incoming_id
               WHERE w.state='pending'
                 AND w.project_id IS NOT NULL
                 AND COALESCE(i.status, '') NOT IN ('rejected', 'archived')
               GROUP BY w.project_id
<<<<<<< Updated upstream
            ),
            co AS (
              SELECT project_id,
                     COUNT(*) AS change_order_count,
                     COALESCE(SUM(COALESCE(value, 0)), 0) AS change_order_value
                FROM project_change_order
               GROUP BY project_id
            ),
            ss AS (
              SELECT project_id,
                     COUNT(*) AS supplier_signal_count,
                     COALESCE(
                       SUM(
                         CASE WHEN LOWER(COALESCE(status, '')) IN ('open','pending','planned','active','watching','in progress')
                           THEN 1 ELSE 0 END
                       ),
                       0
                     ) AS open_supplier_signal_count
                FROM project_supplier_signal
               GROUP BY project_id
            ),
            rk AS (
              SELECT project_id,
                     COUNT(*) AS risk_count,
                     COALESCE(SUM(CASE WHEN LOWER(COALESCE(status, '')) IN ('open','watching') THEN 1 ELSE 0 END), 0) AS open_risk_count
                FROM project_risk
               GROUP BY project_id
=======
>>>>>>> Stashed changes
            )
            SELECT p.project_id,
                   p.project AS project_name,
                   p.budget_id,
                   p.cost_estimate_id,
                   COALESCE(bsum.budget_items_total, 0) AS budget_total,
                   COALESCE(csum.cost_estimate_items_total, 0) AS cost_estimate_total,
                   COALESCE(o.outgoing_draft_total, 0) AS outgoing_draft_total,
                   COALESCE(o.outgoing_sent_total, 0) AS outgoing_sent_total,
                   COALESCE(o.outgoing_paid_total, 0) AS outgoing_paid_total,
                   COALESCE(ia.incoming_approved_total, 0) AS incoming_approved_total,
                   COALESCE(ip.incoming_pending_count, 0) AS incoming_pending_count,
<<<<<<< Updated upstream
                   COALESCE(ip.incoming_pending_total, 0) AS incoming_pending_total,
                   COALESCE(co.change_order_count, 0) AS change_order_count,
                   COALESCE(co.change_order_value, 0) AS change_order_value,
                   COALESCE(ss.supplier_signal_count, 0) AS supplier_signal_count,
                   COALESCE(ss.open_supplier_signal_count, 0) AS open_supplier_signal_count,
                   COALESCE(rk.risk_count, 0) AS risk_count,
                   COALESCE(rk.open_risk_count, 0) AS open_risk_count
=======
                   COALESCE(ip.incoming_pending_total, 0) AS incoming_pending_total
>>>>>>> Stashed changes
              FROM p
              LEFT JOIN bsum ON bsum.budget_id = p.budget_id
              LEFT JOIN csum ON csum.cost_estimate_id = p.cost_estimate_id
              LEFT JOIN o ON o.project_id = p.project_id
              LEFT JOIN ia ON ia.project_id = p.project_id
              LEFT JOIN ip ON ip.project_id = p.project_id
<<<<<<< Updated upstream
              LEFT JOIN co ON co.project_id = p.project_id
              LEFT JOIN ss ON ss.project_id = p.project_id
              LEFT JOIN rk ON rk.project_id = p.project_id
=======
>>>>>>> Stashed changes
             ORDER BY p.project_id DESC
            """
        ).fetchall()

        projects = [dict(r) for r in rows]
        summary = {
            "projects": len(projects),
            "budget_total": sum(float(p.get("budget_total") or 0) for p in projects),
            "cost_estimate_total": sum(float(p.get("cost_estimate_total") or 0) for p in projects),
            "outgoing_total": sum(
                float(p.get("outgoing_draft_total") or 0)
                + float(p.get("outgoing_sent_total") or 0)
                + float(p.get("outgoing_paid_total") or 0)
                for p in projects
            ),
            "incoming_approved_total": sum(float(p.get("incoming_approved_total") or 0) for p in projects),
            "incoming_pending_total": sum(float(p.get("incoming_pending_total") or 0) for p in projects),
<<<<<<< Updated upstream
            "change_order_total": sum(float(p.get("change_order_value") or 0) for p in projects),
            "change_order_count": sum(int(p.get("change_order_count") or 0) for p in projects),
            "supplier_signal_count": sum(int(p.get("supplier_signal_count") or 0) for p in projects),
            "open_supplier_signal_count": sum(int(p.get("open_supplier_signal_count") or 0) for p in projects),
            "risk_count": sum(int(p.get("risk_count") or 0) for p in projects),
            "open_risk_count": sum(int(p.get("open_risk_count") or 0) for p in projects),
=======
>>>>>>> Stashed changes
        }
        return {"projects": projects, "summary": summary}

    def get_project_details_bundle(self, pid: int, *, include_invoice_controls: bool) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        issues = self.db.execute(
            """
            SELECT i.*, u.username AS owner_name
              FROM issues i
              LEFT JOIN user u ON u.user_id = i.issue_owner
             WHERE i.project_id=?
             ORDER BY date(i.issue_date) DESC, i.issue_id DESC
            """,
            (pid,),
        ).fetchall()

        deviations = self.db.execute(
            """
            SELECT d.*, u.username AS creator_name
              FROM project_deviation d
              LEFT JOIN user u ON u.user_id = d.created_by
             WHERE d.project_id=?
             ORDER BY date(d.created_at) DESC, d.deviation_id DESC
            """,
            (pid,),
        ).fetchall()

        invoice_approvers = None
        users: list[dict[str, Any]] = []
        if include_invoice_controls:
            wf_store = IncomingWorkflowStore(self.db)
            invoice_approvers = wf_store.get_project_approvers(pid) or {}
            user_rows = self.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()
            users = [dict(r) for r in user_rows]

        return {
            "project": project,
            "issues": issues,
            "diary_entries": self.projects.get_diary_entries(pid),
            "deviations": deviations,
            "project_documents": self._build_project_documents(project),
            "invoice_approvers": invoice_approvers,
            "users": users,
        }

    def get_project_documents_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        documents = self._build_project_documents(project)
<<<<<<< Updated upstream
        drawings = [dict(doc) for doc in documents if doc.get("kind") == "Ritning"]
        models = [dict(doc) for doc in documents if doc.get("kind") == "Modell"]
        workdocs = [dict(doc) for doc in documents if doc.get("kind") == "Dokument"]
        summary = {
            "documents": len(documents),
            "drawings": len(drawings),
            "models": len(models),
            "workdocs": len(workdocs),
=======
        summary = {
            "documents": len(documents),
            "drawings": sum(1 for doc in documents if doc.get("kind") == "Ritning"),
            "models": sum(1 for doc in documents if doc.get("kind") == "Modell"),
>>>>>>> Stashed changes
            "approved": sum(1 for doc in documents if "Godk" in str(doc.get("status") or "")),
        }
        return {
            "project": project,
            "documents": documents,
<<<<<<< Updated upstream
            "drawings": drawings,
            "models": models,
            "workdocs": workdocs,
            "summary": summary,
            "revision_log": list(self._DEMO_PROJECT_DOCUMENT_REVISION_LOG) if documents else [],
            "approvals": list(self._DEMO_PROJECT_DOCUMENT_APPROVALS) if documents else [],
=======
            "summary": summary,
            "revision_log": list(self._DEMO_PROJECT_DOCUMENT_REVISION_LOG) if documents else [],
>>>>>>> Stashed changes
            "linked_flows": list(self._DEMO_PROJECT_DOCUMENT_LINKS) if documents else [],
        }

    def get_project_structure_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
<<<<<<< Updated upstream
        base_command_structure = self._build_project_command_structure(project)
        lifecycle = [dict(row) for row in self._DEMO_PROJECT_LIFECYCLE]
        lifecycle_events = self._load_project_lifecycle_events(pid)
        lifecycle_stage_overrides = self._load_project_lifecycle_stage_overrides(pid)
        command_signals = self._load_project_command_signals(pid)
        command_overrides = self._load_project_command_overrides(pid)
        latest_lifecycle_override_by_stage: dict[str, dict[str, Any]] = {}
        for row in lifecycle_stage_overrides:
            stage_key = str(row.get("stage") or "").strip()
            if stage_key and stage_key not in latest_lifecycle_override_by_stage:
                latest_lifecycle_override_by_stage[stage_key] = row
        for row in lifecycle:
            override = latest_lifecycle_override_by_stage.get(str(row.get("stage") or "").strip())
            if override:
                row["status"] = override.get("status") or row.get("status")
                row["override_owner"] = override.get("owner") or ""
                row["override_note"] = override.get("note") or ""
                row["override_source"] = override.get("source") or ""
        latest_override_by_domain: dict[str, dict[str, Any]] = {}
        for row in command_overrides:
            domain_key = str(row.get("domain") or "").strip()
            if domain_key and domain_key not in latest_override_by_domain:
                latest_override_by_domain[domain_key] = row
        command_structure: list[dict[str, Any]] = []
        for row in base_command_structure:
            merged = dict(row)
            override = latest_override_by_domain.get(str(row.get("domain") or "").strip())
            if override:
                merged["owner"] = override.get("owner") or merged.get("owner")
                merged["status"] = override.get("status") or merged.get("status")
                merged["destination"] = override.get("destination") or merged.get("destination")
                merged["override_note"] = override.get("note") or ""
                merged["override_source"] = override.get("source") or ""
            command_structure.append(merged)
        open_lifecycle_events = sum(
            1
            for row in lifecycle_events
            if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        open_lifecycle_stage_overrides = sum(
            1
            for row in lifecycle_stage_overrides
            if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "next", "in progress"}
        )
        open_command_signals = sum(
            1
            for row in command_signals
            if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        open_command_overrides = sum(
            1
            for row in command_overrides
            if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        return {
            "project": project,
            "corporate_context": self._build_project_corporate_context(project),
            "command_structure": command_structure,
            "command_signals": command_signals,
            "command_overrides": command_overrides,
            "lifecycle": lifecycle,
            "lifecycle_events": lifecycle_events,
            "lifecycle_stage_overrides": lifecycle_stage_overrides,
            "wbs_preview": self._build_project_wbs_preview(project),
            "contracts": self._get_related_project_contracts(project),
            "summary": {
                "command_signals": len(command_signals),
                "open_command_signals": open_command_signals,
                "command_overrides": len(command_overrides),
                "open_command_overrides": open_command_overrides,
                "command_domains_overridden": len(latest_override_by_domain),
                "lifecycle_stages": len(lifecycle),
                "lifecycle_events": len(lifecycle_events),
                "open_lifecycle_events": open_lifecycle_events,
                "lifecycle_stage_overrides": len(lifecycle_stage_overrides),
                "open_lifecycle_stage_overrides": open_lifecycle_stage_overrides,
                "lifecycle_stages_overridden": len(latest_lifecycle_override_by_stage),
            },
        }

    def get_project_wbs_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        wbs_entries = self._load_project_wbs_entries(pid)
        rows = wbs_entries + self._build_project_wbs_breakdown(project)
        open_wbs_entries = sum(
            1
            for row in wbs_entries
            if str((row.get("status") or "")).lower() in {"open", "planned", "active", "in progress", "pending"}
        )
        summary = {
            "rows": len(rows),
            "phases": len({row["phase"] for row in rows}),
            "work_packages": len({row["work_package"] for row in rows}),
            "avg_progress": round(
                sum(int(row.get("progress") or 0) for row in rows) / len(rows),
                1,
            )
            if rows
            else 0.0,
            "wbs_entries": len(wbs_entries),
            "open_wbs_entries": open_wbs_entries,
        }
        return {
            "project": project,
            "rows": rows,
            "wbs_entries": wbs_entries,
            "summary": summary,
        }

    def get_project_corporate_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        self._ensure_project_corporate_signal_table()
        context = self._build_project_corporate_context(project)
        hierarchy = self._build_project_corporate_hierarchy(project)
        related_contracts = self._get_related_project_contracts(project)
        corporate_signals = [
            dict(row)
            for row in self.db.execute(
                """
                SELECT title, status, owner, linked_level, note, created_at
                  FROM project_corporate_signal
                 WHERE project_id=?
                 ORDER BY signal_id DESC
                """,
                (pid,),
            ).fetchall()
        ]
        portfolio_links = [
            {
                "surface": "Contract",
                "signal": "Kund och avtalsram följer med från portföljnivå till projekt.",
                "destination": f"/project/{project['id']}/contract",
            },
            {
                "surface": "Finance",
                "signal": "Budget, cost estimate och fakturaflöde ligger inom samma affärsområde.",
                "destination": f"/project/{project['id']}/budget",
            },
            {
                "surface": "Reporting",
                "signal": "Projektet rapporterar tillbaka upp i portfölj- och ledningsvyn.",
                "destination": f"/project/{project['id']}/reporting",
            },
        ]
        summary = {
            "levels": len(hierarchy),
            "has_customer": bool(context.get("customer_company")),
            "contracts": len(related_contracts),
            "portfolio": context.get("portfolio") or "-",
            "corporate_signals": len(corporate_signals),
            "open_corporate_signals": sum(
                1
                for row in corporate_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "in review", "active", "watching"}
            ),
        }

        return {
            "project": project,
            "corporate_context": context,
            "hierarchy": hierarchy,
            "portfolio_links": portfolio_links,
            "related_contracts": related_contracts,
            "corporate_signals": corporate_signals,
            "summary": summary,
=======
        return {
            "project": project,
            "corporate_context": self._build_project_corporate_context(project),
            "command_structure": self._build_project_command_structure(project),
            "lifecycle": list(self._DEMO_PROJECT_LIFECYCLE),
            "wbs_preview": self._build_project_wbs_preview(project),
            "contracts": self._get_related_project_contracts(project),
>>>>>>> Stashed changes
        }

    def get_project_contract_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
<<<<<<< Updated upstream

        self._ensure_project_contract_decision_table()
=======
>>>>>>> Stashed changes
        corporate_context = self._build_project_corporate_context(project)
        contracts = self._get_related_project_contracts(project)
        wf_store = IncomingWorkflowStore(self.db)
        approvers = (wf_store.get_project_approvers(int(project["id"])) or {}) if project.get("id") else {}
        usernames: dict[int, str] = {}
        user_ids = [approvers.get("team_leader_user_id"), approvers.get("project_manager_user_id")]
        valid_user_ids = [uid for uid in user_ids if uid]
        if valid_user_ids:
            placeholders = ",".join("?" for _ in valid_user_ids)
            rows = self.db.execute(
                f"SELECT user_id, username FROM user WHERE user_id IN ({placeholders})",
                tuple(valid_user_ids),
            ).fetchall()
            usernames = {int(row["user_id"]): row["username"] for row in rows}

        governance = [
            {
                "role": "Project Manager",
                "owner": usernames.get(int(approvers["project_manager_user_id"])) if approvers.get("project_manager_user_id") else "Pending assignment",
                "scope": "Governance, delivery, approvals",
            },
            {
                "role": "Team Leader",
                "owner": usernames.get(int(approvers["team_leader_user_id"])) if approvers.get("team_leader_user_id") else "Pending assignment",
                "scope": "Operational coordination and invoice approval step",
            },
            {
                "role": "Project Controller",
                "owner": "Finance / Economy flow",
                "scope": "Budget, cost estimate and invoice follow-up",
            },
            {
                "role": "Document Controller",
                "owner": "Documents & Drawings surface",
                "scope": "Revision handling and production-ready documentation",
            },
        ]

<<<<<<< Updated upstream
        contract_decisions = [
            dict(row)
            for row in self.db.execute(
                """
                SELECT title, status, owner, due_date, impact, created_at
                  FROM project_contract_decision
                 WHERE project_id=?
                 ORDER BY decision_id DESC
                """,
                (pid,),
            ).fetchall()
        ]

=======
>>>>>>> Stashed changes
        contract_summary = {
            "contracts": len(contracts),
            "active": sum(1 for row in contracts if str(row.get("status") or "") in {"active", "signed"}),
            "value": round(sum(float(row.get("contract_value") or 0) for row in contracts), 2),
<<<<<<< Updated upstream
            "decisions": len(contract_decisions),
            "open_decisions": sum(
                1
                for row in contract_decisions
                if str((row.get("status") or "")).lower() in {"pending approval", "pending", "open", "in review", "draft"}
            ),
=======
>>>>>>> Stashed changes
        }

        return {
            "project": project,
            "corporate_context": corporate_context,
            "contracts": contracts,
            "governance": governance,
<<<<<<< Updated upstream
            "contract_decisions": contract_decisions,
=======
>>>>>>> Stashed changes
            "contract_summary": contract_summary,
        }

    def get_project_procurement_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

<<<<<<< Updated upstream
        self._ensure_project_change_order_table()
        self._ensure_project_supplier_signal_table()
        procurement_items: list[dict[str, Any]] = []
        purchase_orders: list[dict[str, Any]] = []
        subcontractors: list[dict[str, Any]] = []
        change_orders: list[dict[str, Any]] = []
        supplier_signals = self._load_project_supplier_signals(pid)
        rows = self.db.execute(
            """
            SELECT change_order_id, reference, title, source, status, value, impact
              FROM project_change_order
             WHERE project_id=?
             ORDER BY change_order_id DESC
            """,
            (pid,),
        ).fetchall()
        for row in rows:
            change_orders.append(
                {
                    "reference": row["reference"] or f"CO-{int(row['change_order_id']):04d}",
                    "title": row["title"],
                    "source": row["source"] or "-",
                    "status": row["status"] or "draft",
                    "value": float(row["value"] or 0),
                    "impact": row["impact"] or "-",
                }
            )
        if str(project.get("project") or "").startswith("DEMO -"):
            procurement_items = [dict(row) for row in self._DEMO_PROJECT_PROCUREMENT]
            purchase_orders = [dict(row) for row in self._DEMO_PROJECT_PURCHASE_ORDERS]
            subcontractors = [dict(row) for row in self._DEMO_PROJECT_SUBCONTRACTORS]
            change_orders.extend(dict(row) for row in self._DEMO_PROJECT_CHANGE_ORDERS)
=======
        procurement_items: list[dict[str, Any]] = []
        if str(project.get("project") or "").startswith("DEMO -"):
            procurement_items = [dict(row) for row in self._DEMO_PROJECT_PROCUREMENT]
>>>>>>> Stashed changes

        summary = {
            "items": len(procurement_items),
            "pending": sum(1 for row in procurement_items if row.get("status") == "pending"),
            "active": sum(1 for row in procurement_items if row.get("status") in {"active", "approved"}),
            "value": round(sum(float(row.get("value") or 0) for row in procurement_items), 2),
<<<<<<< Updated upstream
            "purchase_orders": len(purchase_orders),
            "subcontractors": len(subcontractors),
            "change_orders": len(change_orders),
            "change_value": round(sum(float(row.get("value") or 0) for row in change_orders), 2),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
=======
>>>>>>> Stashed changes
        }

        return {
            "project": project,
            "procurement_items": procurement_items,
<<<<<<< Updated upstream
            "purchase_orders": purchase_orders,
            "subcontractors": subcontractors,
            "change_orders": change_orders,
            "supplier_signals": supplier_signals,
=======
>>>>>>> Stashed changes
            "summary": summary,
        }

    def get_project_resources_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

<<<<<<< Updated upstream
        self._ensure_project_resource_request_table()
        self._ensure_project_supplier_signal_table()
        resource_data = {"staffing": [], "machines": [], "materials": []}
        supplier_signals = self._load_project_supplier_signals(pid)
=======
        resource_data = {"staffing": [], "machines": [], "materials": []}
>>>>>>> Stashed changes
        if str(project.get("project") or "").startswith("DEMO -"):
            resource_data = {
                "staffing": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["staffing"]],
                "machines": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["machines"]],
                "materials": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["materials"]],
            }

<<<<<<< Updated upstream
        resource_requests = [
            dict(row)
            for row in self.db.execute(
                """
                SELECT request_type, title, status, owner, needed_by, source, created_at
                  FROM project_resource_request
                 WHERE project_id=?
                 ORDER BY request_id DESC
                """,
                (pid,),
            ).fetchall()
        ]
=======
>>>>>>> Stashed changes
        time_entries = self.projects.get_time_entries(pid)
        summary = {
            "staffing": len(resource_data["staffing"]),
            "machines": len(resource_data["machines"]),
            "materials": len(resource_data["materials"]),
            "hours_logged": round(sum(float(entry.get("hours") or 0) for entry in time_entries), 2),
<<<<<<< Updated upstream
            "resource_requests": len(resource_requests),
            "open_resource_requests": sum(
                1
                for row in resource_requests
                if str((row.get("status") or "")).lower() in {"pending", "open", "planned", "active", "in progress"}
            ),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
=======
>>>>>>> Stashed changes
        }

        return {
            "project": project,
            "staffing": resource_data["staffing"],
            "machines": resource_data["machines"],
            "materials": resource_data["materials"],
<<<<<<< Updated upstream
            "resource_requests": resource_requests,
            "supplier_signals": supplier_signals,
            "summary": summary,
        }

    def get_project_risks_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        self._ensure_project_risk_table()
        self._ensure_project_supplier_signal_table()
        risks: list[dict[str, Any]] = []
        signals: list[dict[str, Any]] = []
        supplier_signals = self._load_project_supplier_signals(pid)
        rows = self.db.execute(
            """
            SELECT risk_id, title, category, severity, status, trigger, mitigation, owner, linked_flow, created_at
              FROM project_risk
             WHERE project_id=?
             ORDER BY risk_id DESC
            """,
            (pid,),
        ).fetchall()
        for row in rows:
            risks.append(
                {
                    "id": f"R-{int(row['risk_id']):04d}",
                    "title": row["title"],
                    "category": row["category"] or "-",
                    "severity": row["severity"] or "-",
                    "status": row["status"] or "Open",
                    "trigger": row["trigger"] or "-",
                    "mitigation": row["mitigation"] or "-",
                    "owner": row["owner"] or "-",
                    "linked_flow": row["linked_flow"] or "-",
                    "created_at": row["created_at"] or "-",
                }
            )
        if str(project.get("project") or "").startswith("DEMO -"):
            risks.extend(dict(row) for row in self._DEMO_PROJECT_RISKS)
            signals = [dict(row) for row in self._DEMO_PROJECT_RISK_SIGNALS]
        for row in supplier_signals[:5]:
            signals.insert(
                0,
                {
                    "source": row.get("signal_type") or "Supplier alignment",
                    "signal": row.get("supplier") or "-",
                    "effect": row.get("impact") or row.get("next_step") or "-",
                },
            )

        procurement = self.get_project_procurement_bundle(pid) or {"summary": {}}
        reporting = self.get_project_reporting_bundle(pid) or {"pending_approvals": []}
        summary = {
            "risks": len(risks),
            "open": sum(1 for row in risks if row.get("status") in {"Open", "Watching"}),
            "high": sum(1 for row in risks if row.get("severity") == "High"),
            "pending_approvals": len(reporting.get("pending_approvals") or []),
            "change_orders": int(procurement.get("summary", {}).get("change_orders", 0) or 0),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
        }

        return {
            "project": project,
            "risks": risks,
            "signals": signals,
            "summary": summary,
        }

    def get_project_production_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        self._ensure_project_production_checklist_table()
        self._ensure_project_supplier_signal_table()
        diary_entries = self.projects.get_diary_entries(pid)
        time_entries = self.projects.get_time_entries(pid)
        schedule_summary = self.projects.get_project_summary(pid)
        docs = self._build_project_documents(project)
        supplier_signals = self._load_project_supplier_signals(pid)
        mobile_handoff = self._build_mobile_companion_handoff()

        site_reports: list[dict[str, Any]] = []
        for entry in diary_entries[:5]:
            site_reports.append(
                {
                    "date": entry.get("entry_date") or entry.get("created_at") or "-",
                    "headline": entry.get("headline") or "Daglig produktionsrapport",
                    "crew": entry.get("crew_count") or "-",
                    "progress": entry.get("progress_notes") or "-",
                    "blockers": entry.get("blockers") or "-",
                }
            )

        checklists: list[dict[str, Any]] = []
        rows = self.db.execute(
            """
            SELECT area, checklist, status, owner, next_step
              FROM project_production_checklist
             WHERE project_id=?
             ORDER BY checklist_id DESC
            """,
            (pid,),
        ).fetchall()
        checklists.extend(dict(row) for row in rows)
        if str(project.get("project") or "").startswith("DEMO -"):
            checklists.extend(dict(row) for row in self._DEMO_PROJECT_CHECKLISTS)
        workstreams = [
            {
                "stream": "Daily logs",
                "signal": f"{len(diary_entries)} diary entries linked to execution",
                "destination": f"/project/{pid}/diary",
            },
            {
                "stream": "Time reporting",
                "signal": f"{round(sum(float(row.get('hours') or 0) for row in time_entries), 1)}h logged",
                "destination": f"/project/{pid}/time",
            },
            {
                "stream": "Lookahead / main schedule",
                "signal": f"{int(schedule_summary.get('avg_progress', 0) or 0)}% schedule progress",
                "destination": f"/project/{pid}/schedule",
            },
            {
                "stream": "Documents ready for site",
                "signal": f"{sum(1 for row in docs if 'Godk' in str(row.get('status') or ''))} approved documents",
                "destination": f"/project/{pid}/documents",
            },
            {
                "stream": "Supplier / UE alignment",
                "signal": f"{len(supplier_signals)} supplier signals",
                "destination": f"/project/{pid}/procurement",
            },
        ]

        summary = {
            "site_reports": len(site_reports),
            "hours_logged": round(sum(float(row.get("hours") or 0) for row in time_entries), 2),
            "checklists": len(checklists),
            "schedule_progress": int(schedule_summary.get("avg_progress", 0) or 0),
            "mobile_steps": len(mobile_handoff),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
        }

        return {
            "project": project,
            "site_reports": site_reports,
            "checklists": checklists,
            "supplier_signals": supplier_signals,
            "workstreams": workstreams,
            "mobile_handoff": mobile_handoff,
            "summary": summary,
        }

    def get_project_reporting_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        self._ensure_project_risk_table()
        self._ensure_project_document_entry_table()
        self._ensure_project_change_order_table()
        self._ensure_project_supplier_signal_table()
        self._ensure_project_production_checklist_table()
        self._ensure_project_quality_observation_table()
        self._ensure_project_resource_request_table()
        self._ensure_project_contract_decision_table()
        self._ensure_project_corporate_signal_table()
        self._ensure_project_wbs_entry_table()
        self._ensure_project_lifecycle_event_table()
        self._ensure_project_command_signal_table()
        self._ensure_project_command_override_table()
        self._ensure_project_lifecycle_stage_override_table()
        self._ensure_project_reporting_signal_table()
        self._ensure_project_schedule_signal_table()
        schedule_summary = self.projects.get_project_summary(pid)
        issues = self.db.execute(
            "SELECT COUNT(*) FROM issues WHERE project_id=?",
            (pid,),
        ).fetchone()[0]
        deviations = self.db.execute(
            "SELECT COUNT(*) FROM project_deviation WHERE project_id=?",
            (pid,),
        ).fetchone()[0]
        diary_entries = self.projects.get_diary_entries(pid)
        time_entries = self.projects.get_time_entries(pid)
        docs = self._build_project_documents(project)
        procurement = self.get_project_procurement_bundle(pid) or {}
        supplier_signal_rows = list(procurement.get("supplier_signals") or [])
        risk_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_risk WHERE project_id=? ORDER BY risk_id DESC",
            (pid,),
        ).fetchall()
        document_rows = self.db.execute(
            "SELECT title, kind, created_at FROM project_document_entry WHERE project_id=? ORDER BY document_id DESC",
            (pid,),
        ).fetchall()
        change_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_change_order WHERE project_id=? ORDER BY change_order_id DESC",
            (pid,),
        ).fetchall()
        checklist_rows = self.db.execute(
            "SELECT checklist, status, created_at FROM project_production_checklist WHERE project_id=? ORDER BY checklist_id DESC",
            (pid,),
        ).fetchall()
        quality_observation_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_quality_observation WHERE project_id=? ORDER BY observation_id DESC",
            (pid,),
        ).fetchall()
        resource_request_rows = self.db.execute(
            "SELECT title, request_type, status, created_at FROM project_resource_request WHERE project_id=? ORDER BY request_id DESC",
            (pid,),
        ).fetchall()
        contract_decision_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_contract_decision WHERE project_id=? ORDER BY decision_id DESC",
            (pid,),
        ).fetchall()
        corporate_signal_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_corporate_signal WHERE project_id=? ORDER BY signal_id DESC",
            (pid,),
        ).fetchall()
        wbs_entry_rows = self.db.execute(
            "SELECT activity, status, created_at FROM project_wbs_entry WHERE project_id=? ORDER BY wbs_entry_id DESC",
            (pid,),
        ).fetchall()
        lifecycle_event_rows = self.db.execute(
            "SELECT stage, status, created_at FROM project_lifecycle_event WHERE project_id=? ORDER BY lifecycle_event_id DESC",
            (pid,),
        ).fetchall()
        command_signal_rows = self.db.execute(
            "SELECT title, status, created_at FROM project_command_signal WHERE project_id=? ORDER BY command_signal_id DESC",
            (pid,),
        ).fetchall()
        command_override_rows = self.db.execute(
            "SELECT domain, status, owner, created_at FROM project_command_override WHERE project_id=? ORDER BY command_override_id DESC",
            (pid,),
        ).fetchall()
        lifecycle_stage_override_rows = self.db.execute(
            "SELECT stage, status, owner, created_at FROM project_lifecycle_stage_override WHERE project_id=? ORDER BY lifecycle_stage_override_id DESC",
            (pid,),
        ).fetchall()
        reporting_signal_rows = self._load_project_reporting_signals(pid)
        schedule_signal_rows = self._load_project_schedule_signals(pid)
        production = self.get_project_production_bundle(pid) or {"checklists": [], "summary": {}}
        approved_docs = sum(1 for row in docs if str(row.get("status") or "").lower().startswith("godk"))
        reviewed_docs = sum(1 for row in docs if str(row.get("status") or "").lower() == "granskad")
        shared_docs = sum(1 for row in docs if "delad" in str(row.get("status") or "").lower())
        open_risks = sum(1 for row in risk_rows if str(row["status"] or "").lower() in {"open", "watching"})
        open_quality_observations = sum(
            1
            for row in quality_observation_rows
            if str(row["status"] or "").lower() in {"open", "watching", "active", "in progress"}
        )
        open_resource_requests = sum(
            1
            for row in resource_request_rows
            if str(row["status"] or "").lower() in {"pending", "open", "planned", "active", "in progress"}
        )
        open_contract_decisions = sum(
            1
            for row in contract_decision_rows
            if str(row["status"] or "").lower() in {"pending approval", "pending", "open", "in review", "draft"}
        )
        open_corporate_signals = sum(
            1
            for row in corporate_signal_rows
            if str(row["status"] or "").lower() in {"open", "pending", "in review", "active", "watching"}
        )
        open_wbs_entries = sum(
            1
            for row in wbs_entry_rows
            if str(row["status"] or "").lower() in {"open", "planned", "active", "in progress", "pending"}
        )
        open_lifecycle_events = sum(
            1
            for row in lifecycle_event_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        open_command_signals = sum(
            1
            for row in command_signal_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        open_command_overrides = sum(
            1
            for row in command_override_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "in progress"}
        )
        open_lifecycle_stage_overrides = sum(
            1
            for row in lifecycle_stage_override_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "next", "in progress"}
        )
        open_reporting_signals = sum(
            1
            for row in reporting_signal_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
        )
        open_schedule_signals = sum(
            1
            for row in schedule_signal_rows
            if str(row["status"] or "").lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
        )
        open_supplier_signals = int((procurement.get("summary") or {}).get("open_supplier_signals") or 0)
        active_checklists = sum(
            1
            for row in production.get("checklists") or []
            if str((row or {}).get("status") or "").lower() in {"planned", "open", "active", "in progress"}
        )
        mobile_handoff = self._build_mobile_companion_handoff()

        kpis = [
            {"label": "Schedule progress", "value": f"{int(schedule_summary.get('avg_progress', 0) or 0)}%", "detail": "Main schedule progress"},
            {"label": "Logged hours", "value": f"{round(sum(float(row.get('hours') or 0) for row in time_entries), 1)}h", "detail": "Reported production time"},
            {
                "label": "Open quality items",
                "value": int(issues) + int(deviations) + int(open_quality_observations),
                "detail": "Issues, deviations and quality observations combined",
            },
            {
                "label": "Resource requests",
                "value": int(open_resource_requests),
                "detail": "Open staffing, machine and material requests",
            },
            {
                "label": "Contract decisions",
                "value": int(open_contract_decisions),
                "detail": "Open governance and contract decisions",
            },
            {
                "label": "Corporate signals",
                "value": int(open_corporate_signals),
                "detail": "Open portfolio and corporate alignment signals",
            },
            {
                "label": "WBS entries",
                "value": int(open_wbs_entries),
                "detail": "Open WBS entries under planning and execution follow-up",
            },
            {
                "label": "Lifecycle signals",
                "value": int(open_lifecycle_events),
                "detail": "Open lifecycle and stage-alignment signals",
            },
            {
                "label": "Command signals",
                "value": int(open_command_signals),
                "detail": "Open project command and ownership alignment signals",
            },
            {
                "label": "Command overrides",
                "value": int(open_command_overrides),
                "detail": "Open command ownership/status overrides across domains",
            },
            {
                "label": "Lifecycle stage overrides",
                "value": int(open_lifecycle_stage_overrides),
                "detail": "Open lifecycle status overrides across lifecycle stages",
            },
            {
                "label": "Reporting signals",
                "value": int(open_reporting_signals),
                "detail": "Open manual command-center signals for reporting governance",
            },
            {
                "label": "Schedule signals",
                "value": int(open_schedule_signals),
                "detail": "Open planning alignment signals from schedule operations",
            },
            {
                "label": "Supplier signals",
                "value": int(open_supplier_signals),
                "detail": "Open supplier and subcontractor alignment signals in procurement flow",
            },
            {"label": "Approved docs", "value": approved_docs, "detail": "Documents ready for execution"},
            {"label": "Open risks", "value": open_risks, "detail": "Registered project risks under follow-up"},
            {"label": "Change orders", "value": len(procurement.get("change_orders") or []), "detail": "ÄTA and change orders in project flow"},
            {"label": "Production checklists", "value": len(checklist_rows), "detail": "Execution controls registered in production"},
        ]

        pending_approvals = [
            {
                "item": "Incoming invoice approval",
                "owner": "Project approval chain",
                "status": "pending" if procurement.get("summary", {}).get("pending", 0) else "clear",
                "next_step": "Release PO/account mapping for pending supplier flow",
            },
            {
                "item": "Resource mobilization",
                "owner": "Site Manager / Resource coordinator",
                "status": "pending" if open_resource_requests else "clear",
                "next_step": "Assign owner and lock needed-by date for open resource requests",
            },
            {
                "item": "Contract decisions",
                "owner": "Project Manager / Governance",
                "status": "pending" if open_contract_decisions else "clear",
                "next_step": "Close pending governance decisions before next steering checkpoint",
            },
            {
                "item": "Corporate alignment",
                "owner": "Portfolio / Region lead",
                "status": "pending" if open_corporate_signals else "clear",
                "next_step": "Close open corporate signals before next portfolio review",
            },
            {
                "item": "WBS alignment",
                "owner": "Planning / Production",
                "status": "pending" if open_wbs_entries else "clear",
                "next_step": "Close open WBS entries before next lookahead cycle",
            },
            {
                "item": "Lifecycle milestones",
                "owner": "Project Manager / Governance",
                "status": "pending" if open_lifecycle_events else "clear",
                "next_step": "Close open lifecycle signals before next steering checkpoint",
            },
            {
                "item": "Command alignment",
                "owner": "Project command structure",
                "status": "pending" if open_command_signals else "clear",
                "next_step": "Close open command signals before next command board",
            },
            {
                "item": "Command ownership",
                "owner": "Domain owners / governance",
                "status": "pending" if open_command_overrides else "clear",
                "next_step": "Close open command ownership overrides before next steering pulse",
            },
            {
                "item": "Lifecycle stage status",
                "owner": "Project governance / lifecycle owner",
                "status": "pending" if open_lifecycle_stage_overrides else "clear",
                "next_step": "Close open lifecycle stage overrides before next stage gate",
            },
            {
                "item": "Reporting governance",
                "owner": "Project command center owner",
                "status": "pending" if open_reporting_signals else "clear",
                "next_step": "Close or transfer open reporting signals into concrete delivery decisions",
            },
            {
                "item": "Planning alignment",
                "owner": "Planner / Site Manager",
                "status": "pending" if open_schedule_signals else "clear",
                "next_step": "Close open schedule signals before next lookahead planning cycle",
            },
            {
                "item": "Supplier alignment",
                "owner": "Procurement lead / UE coordinator",
                "status": "pending" if open_supplier_signals else "clear",
                "next_step": "Close open supplier signals before next procurement and production sync",
            },
            {
                "item": "ÄTA customer confirmation",
                "owner": "Project Manager / Customer",
                "status": "draft",
                "next_step": "Confirm pricing and move draft change order to approved",
            },
            {
                "item": "Production document revisions",
                "owner": "Document controller equivalent",
                "status": "active",
                "next_step": "Keep revisions synced with planning and site reporting",
            },
        ]
        readiness = [
            {
                "stream": "Document release",
                "status": f"{approved_docs} godkända / {reviewed_docs} granskade / {shared_docs} delade",
                "signal": "Drawings, models and workdocs are synced against execution readiness",
                "next_step": "Move reviewed packages through production release before site handoff",
            },
            {
                "stream": "Production controls",
                "status": f"{active_checklists} aktiva checklistor",
                "signal": "Site controls are feeding quality and reporting",
                "next_step": "Close planned controls and roll open items into quality follow-up",
            },
            {
                "stream": "Resource readiness",
                "status": f"{open_resource_requests} oppna requests",
                "signal": "Resource requests connect staffing, machines and materials to execution planning",
                "next_step": "Close pending mobilization requests before next production window",
            },
            {
                "stream": "Contract governance",
                "status": f"{open_contract_decisions} open decisions",
                "signal": "Contract decisions track governance commitments tied to delivery and approvals",
                "next_step": "Resolve pending contract decisions before next governance forum",
            },
            {
                "stream": "Corporate alignment",
                "status": f"{open_corporate_signals} open signals",
                "signal": "Corporate signals track portfolio and region-level alignment commitments",
                "next_step": "Resolve open corporate signals before next portfolio checkpoint",
            },
            {
                "stream": "WBS execution",
                "status": f"{open_wbs_entries} open entries",
                "signal": "WBS entries track planning-to-execution breakdown follow-up",
                "next_step": "Close open WBS entries and align them with lookahead and reporting",
            },
            {
                "stream": "Lifecycle readiness",
                "status": f"{open_lifecycle_events} open lifecycle signals",
                "signal": "Lifecycle signals track stage readiness and governance timing",
                "next_step": "Close open lifecycle signals and align them with next delivery checkpoint",
            },
            {
                "stream": "Command alignment",
                "status": f"{open_command_signals} open command signals",
                "signal": "Command signals track ownership, status and operational alignment across project domains",
                "next_step": "Resolve open command signals and confirm ownership before next steering pulse",
            },
            {
                "stream": "Command ownership",
                "status": f"{open_command_overrides} open ownership overrides",
                "signal": "Command overrides track explicit owner/status decisions per domain",
                "next_step": "Resolve open ownership overrides and sync domain accountability",
            },
            {
                "stream": "Lifecycle stage status",
                "status": f"{open_lifecycle_stage_overrides} open stage overrides",
                "signal": "Lifecycle stage overrides track explicit status decisions per stage",
                "next_step": "Resolve open stage overrides and align lifecycle gate readiness",
            },
            {
                "stream": "Reporting governance",
                "status": f"{open_reporting_signals} open reporting signals",
                "signal": "Reporting signals track manual command-center updates and escalation needs",
                "next_step": "Close open reporting signals or route them to owning slice before next command review",
            },
            {
                "stream": "Planning alignment",
                "status": f"{open_schedule_signals} open schedule signals",
                "signal": "Schedule signals track planning risks and lookahead alignment from the schedule slice",
                "next_step": "Resolve open planning signals and lock dates/owners before next production window",
            },
            {
                "stream": "Supplier / UE alignment",
                "status": f"{open_supplier_signals} open supplier signals",
                "signal": "Supplier signals track subcontractor and supplier coordination needs in procurement",
                "next_step": "Resolve open supplier signals and sync UE/supplier actions with procurement and production",
            },
            {
                "stream": "Risk pressure",
                "status": f"{open_risks} öppna risker",
                "signal": "Risk register is linked to procurement, quality and delivery planning",
                "next_step": "Escalate high risks in weekly command review and update mitigations",
            },
            {
                "stream": "Field handoff",
                "status": f"{len(mobile_handoff)} steg i mobilkedjan" if mobile_handoff else "Watching",
                "signal": "Mobile companion can hand off work order and time signals into the web product story",
                "next_step": "Use field handoff as bridge between mobile execution and project reporting",
            },
        ]

        recent_activity = [dict(row) for row in self._DEMO_PROJECT_RECENT_ACTIVITY] if str(project.get("project") or "").startswith("DEMO -") else []
        for row in risk_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Risk",
                    "title": row["title"],
                    "impact": "Feeds project risk follow-up and reporting",
                },
            )
        for row in document_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Documents",
                    "title": row["title"],
                    "impact": "Feeds document control and execution readiness",
                },
            )
        if mobile_handoff:
            recent_activity.insert(
                0,
                {
                    "when": "2026-03-23",
                    "stream": "Mobile companion",
                    "title": "Work order -> time -> web handoff synced",
                    "impact": "Feeds reporting, production and analytics from the field layer",
                },
            )
        for row in change_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Change",
                    "title": row["title"],
                    "impact": "Feeds procurement, economy and customer change dialogue",
                },
            )
        for row in checklist_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Production",
                    "title": row["checklist"],
                    "impact": "Feeds execution control and production readiness",
                },
            )
        for row in quality_observation_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Quality",
                    "title": row["title"],
                    "impact": "Feeds quality follow-up and project reporting",
                },
            )
        for row in resource_request_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Resources",
                    "title": row["title"],
                    "impact": "Feeds resource mobilization and readiness follow-up",
                },
            )
        for row in contract_decision_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Contract",
                    "title": row["title"],
                    "impact": "Feeds governance and contract decision follow-up",
                },
            )
        for row in corporate_signal_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Corporate",
                    "title": row["title"],
                    "impact": "Feeds portfolio and corporate alignment follow-up",
                },
            )
        for row in wbs_entry_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "WBS",
                    "title": row["activity"],
                    "impact": "Feeds planning breakdown and execution readiness follow-up",
                },
            )
        for row in lifecycle_event_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Lifecycle",
                    "title": row["stage"],
                    "impact": "Feeds lifecycle governance and stage readiness follow-up",
                },
            )
        for row in command_signal_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Command",
                    "title": row["title"],
                    "impact": "Feeds command structure ownership and operational alignment follow-up",
                },
            )
        for row in command_override_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Command ownership",
                    "title": f"{row['domain']}: {row['owner'] or '-'}",
                    "impact": "Feeds explicit ownership/status overrides per command domain",
                },
            )
        for row in lifecycle_stage_override_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": "Lifecycle stage",
                    "title": f"{row['stage']}: {row['status'] or '-'}",
                    "impact": "Feeds lifecycle stage status overrides and gate readiness follow-up",
                },
            )
        for row in reporting_signal_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": row["stream"] or "Reporting signal",
                    "title": row["title"],
                    "impact": row["impact"] or "Feeds reporting governance and command-center follow-up",
                },
            )
        for row in schedule_signal_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row["created_at"] or "-")[:10],
                    "stream": row["area"] or "Planning",
                    "title": row["title"],
                    "impact": row["next_step"] or "Feeds schedule alignment and lookahead follow-up",
                },
            )
        for row in supplier_signal_rows[:2]:
            recent_activity.insert(
                0,
                {
                    "when": (row.get("created_at") or "-")[:10],
                    "stream": row.get("signal_type") or "Supplier alignment",
                    "title": row.get("supplier") or "-",
                    "impact": row.get("impact") or "Feeds supplier and subcontractor alignment follow-up",
                },
            )

        history = [
            {"period": "Tender", "signal": "Budget and cost estimate prepared", "source": "Finance"},
            {"period": "Project start", "signal": "Command structure and contract linked", "source": "Governance"},
            {"period": "Execution", "signal": "Time, deviations, documents and procurement flowing back", "source": "Operations"},
        ]

        return {
            "project": project,
            "kpis": kpis,
            "pending_approvals": pending_approvals,
            "readiness": readiness,
            "mobile_handoff": mobile_handoff,
            "reporting_signals": reporting_signal_rows,
            "recent_activity": recent_activity,
            "history": history,
        }

    def get_project_quality_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        self._ensure_project_production_checklist_table()
        self._ensure_project_quality_observation_table()
        self._ensure_project_supplier_signal_table()
        issues = self.db.execute(
            """
            SELECT i.*, u.username AS owner_name
              FROM issues i
              LEFT JOIN user u ON u.user_id = i.issue_owner
             WHERE i.project_id=?
             ORDER BY date(i.issue_date) DESC, i.issue_id DESC
            """,
            (pid,),
        ).fetchall()
        deviations = self.db.execute(
            """
            SELECT d.*, u.username AS creator_name
              FROM project_deviation d
              LEFT JOIN user u ON u.user_id = d.created_by
             WHERE d.project_id=?
             ORDER BY date(d.created_at) DESC, d.deviation_id DESC
            """,
            (pid,),
        ).fetchall()
        diary_entries = self.projects.get_diary_entries(pid)

        safety_notes: list[dict[str, Any]] = []
        for entry in diary_entries:
            note = str(entry.get("safety_notes") or "").strip()
            blockers = str(entry.get("blockers") or "").strip()
            if not note and not blockers:
                continue
            safety_notes.append(
                {
                    "entry_date": entry.get("entry_date") or entry.get("created_at") or "-",
                    "title": entry.get("title") or "Dagboksnotering",
                    "safety_notes": note or "-",
                    "blockers": blockers or "-",
                }
            )

        production_checklists = [
            dict(row)
            for row in self.db.execute(
                """
                SELECT area, checklist, status, owner, next_step
                  FROM project_production_checklist
                 WHERE project_id=?
                 ORDER BY checklist_id DESC
                """,
                (pid,),
            ).fetchall()
        ]
        quality_observations = [
            dict(row)
            for row in self.db.execute(
                """
                SELECT area, title, severity, status, note, owner, linked_flow, created_at
                  FROM project_quality_observation
                 WHERE project_id=?
                 ORDER BY observation_id DESC
                """,
                (pid,),
            ).fetchall()
        ]
        supplier_signals = self._load_project_supplier_signals(pid)

        summary = {
            "issues": len(issues),
            "deviations": len(deviations),
            "safety_notes": len(safety_notes),
            "production_checklists": len(production_checklists),
            "quality_observations": len(quality_observations),
            "supplier_signals": len(supplier_signals),
            "open_supplier_signals": sum(
                1
                for row in supplier_signals
                if str((row.get("status") or "")).lower() in {"open", "pending", "planned", "active", "watching", "in progress"}
            ),
            "open_items": sum(
                1
                for raw_row in list(issues) + list(deviations) + list(quality_observations)
                for row in [dict(raw_row)]
                if str((row.get("issue_status") or row.get("status") or "")).lower()
                not in {"closed", "resolved", "done"}
            ),
        }

        return {
            "project": project,
            "issues": issues,
            "deviations": deviations,
            "safety_notes": safety_notes,
            "production_checklists": production_checklists,
            "quality_observations": quality_observations,
            "supplier_signals": supplier_signals,
=======
>>>>>>> Stashed changes
            "summary": summary,
        }

    def get_project_time_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        deviations = self.db.execute(
            """
            SELECT deviation_id, title
              FROM project_deviation
             WHERE project_id=?
             ORDER BY date(created_at) DESC, deviation_id DESC
            """,
            (pid,),
        ).fetchall()
<<<<<<< Updated upstream
        time_entries = self.projects.get_time_entries(pid)
        mobile_handoff = self._build_mobile_companion_handoff()
        summary = {
            "rows": len(time_entries),
            "hours": round(sum(float(row.get("hours") or 0) for row in time_entries), 2),
            "mobile_steps": len(mobile_handoff),
        }

        return {
            "project": project,
            "time_entries": time_entries,
            "users": self.projects.get_users(),
            "tasks": self.projects.get_tasks(pid),
            "deviations": deviations,
            "mobile_handoff": mobile_handoff,
            "summary": summary,
=======

        return {
            "project": project,
            "time_entries": self.projects.get_time_entries(pid),
            "users": self.projects.get_users(),
            "tasks": self.projects.get_tasks(pid),
            "deviations": deviations,
>>>>>>> Stashed changes
        }

    def get_project_budget_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        budget = None
        items: list[Any] = []
        summary = {"total": 0, "count": 0}
        categories = BudgetCategoryDAO(self.db).all()
        budget_id = (project.get("raw") or {}).get("budget_id")
        total_budget_amount = 0

        if budget_id:
            try:
                total_budget_amount = BudgetDAO(self.db).get(budget_id)["total_amount"] or 0
            except Exception:
                total_budget_amount = 0

        mapped_total_perc = sum(self._BUDGET_PERCENT_BLUEPRINT.get(c["name"], 0) for c in categories)
        other_cats = [c for c in categories if c["name"] not in self._BUDGET_PERCENT_BLUEPRINT]
        remaining_amount = max(0.0, total_budget_amount * (1 - mapped_total_perc / 100.0)) if total_budget_amount else 0
        other_share = (remaining_amount / len(other_cats)) if other_cats else 0

        if budget_id:
            budget = BudgetDAO(self.db).get(budget_id)
            items = self.db.execute(
                """
                SELECT bi.*, bc.name AS category_name
                FROM budget_item bi
                LEFT JOIN budget_category bc ON bc.category_id = bi.budget_category_id
                WHERE bi.budget_id=?
                """,
                (budget_id,),
            ).fetchall()
            total = sum((itm["line_total"] or 0) for itm in items)
            summary = {"total": total, "count": len(items)}

            try:
                contract_total = (
                    self.db.execute(
                        """
                        SELECT SUM(bi.line_total) AS total
                        FROM budget_item bi
                        JOIN budget_category bc ON bc.category_id = bi.budget_category_id
                        WHERE bi.budget_id=? AND COALESCE(bc.is_contract, 0)=1
                        """,
                        (budget_id,),
                    ).fetchone()[0]
                    or 0
                )
                self.db.execute("UPDATE budget SET fixed_costs=? WHERE budget_id=?", (contract_total, budget_id))
                self.db.commit()
            except Exception:
                pass

        items_by_cat: dict[Any, Any] = {}
        budget_totals_by_cat: dict[Any, Any] = {}
        for itm in items:
            cid = itm["budget_category_id"]
            if cid is not None and cid not in items_by_cat:
                items_by_cat[cid] = itm
            if cid is not None:
                budget_totals_by_cat[cid] = itm["line_total"] or 0

        for category in categories:
            cid = category["category_id"]
            if cid not in budget_totals_by_cat:
                pct = self._BUDGET_PERCENT_BLUEPRINT.get(category["name"])
                if pct:
                    budget_totals_by_cat[cid] = total_budget_amount * (pct / 100.0)
                else:
                    budget_totals_by_cat[cid] = other_share

        return {
            "project": project,
            "budget": budget,
            "items": items,
            "summary": summary,
            "categories": categories,
            "items_by_cat": items_by_cat,
            "budget_totals_by_cat": budget_totals_by_cat,
        }

    def get_project_cost_estimate_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        categories = BudgetCategoryDAO(self.db).all()
        cost_categories = self.db.execute(
            "SELECT * FROM cost_category ORDER BY name"
        ).fetchall()
        cost_cats_by_budget: dict[str, list[Any]] = {}
        for cc in cost_categories:
            key = cc["budget_category_key"] or ""
            cost_cats_by_budget.setdefault(key, []).append(cc)

        cost_estimate = None
        items: list[Any] = []
        summary = {"total": 0, "count": 0}
        budget_totals_by_cat: dict[Any, Any] = {}

        budget_id = (project.get("raw") or {}).get("budget_id")
        if budget_id:
            rows = self.db.execute(
                "SELECT budget_category_id, SUM(line_total) AS total FROM budget_item WHERE budget_id=? GROUP BY budget_category_id",
                (budget_id,),
            ).fetchall()
            for row in rows:
                budget_totals_by_cat[row["budget_category_id"]] = row["total"] or 0

        budget_total_sum = sum(budget_totals_by_cat.values()) if budget_totals_by_cat else 0
        default_allocs: dict[Any, Any] = {}
        visible_cost_cat_ids: list[Any] = []
        for category in categories:
            cat_total = budget_totals_by_cat.get(category["category_id"], 0)
            if cat_total and cat_total > 0:
                for cc in cost_cats_by_budget.get(category["name"], []):
                    visible_cost_cat_ids.append(cc["category_id"])
        if visible_cost_cat_ids and budget_total_sum:
            share = budget_total_sum / len(visible_cost_cat_ids)
            for cid in visible_cost_cat_ids:
                default_allocs[cid] = share

        ce_id = (project.get("raw") or {}).get("cost_estimate_id")
        if ce_id:
            cost_estimate = CostEstimateDAO(self.db).get(ce_id)
            items = self.db.execute(
                """
                SELECT cei.*, bc.name AS category_name, cc.name AS cost_category_name,
                       a.name AS account_name
                FROM cost_estimate_item cei
                LEFT JOIN budget_category bc ON CAST(cei.item_category AS INTEGER)=bc.category_id
                LEFT JOIN cost_category cc ON CAST(cei.item_category AS INTEGER)=cc.category_id
                LEFT JOIN account a ON a.account_number = cei.account_number
                WHERE cei.cost_estimate_id=?
                """,
                (ce_id,),
            ).fetchall()
            total = 0
            for itm in items:
                qty = itm["quantity"] or 0
                cost = itm["unit_cost"] or 0
                total += itm["line_total"] or qty * cost
            summary = {"total": total, "count": len(items)}

        items_by_costcat: dict[str, list[Any]] = {}
        for itm in items:
            cid = str(itm["item_category"] or "").strip()
            items_by_costcat.setdefault(cid, []).append(itm)

        accounts = AccountsStore(self.db).list_accounts(active_only=True)

        return {
            "project": project,
            "cost_estimate": cost_estimate,
            "categories": categories,
            "cost_cats_by_budget": cost_cats_by_budget,
            "items_by_costcat": items_by_costcat,
            "summary": summary,
            "budget_totals_by_cat": budget_totals_by_cat,
            "budget_total_sum": budget_total_sum,
            "default_allocs": default_allocs,
            "accounts": accounts,
        }

    def get_project_diary_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        return {
            "project": project,
            "diary_entries": self.projects.get_diary_entries(pid),
        }

    def get_project_issues(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        issues = self.db.execute(
            """
            SELECT i.*, u.username AS owner_name
              FROM issues i
              LEFT JOIN user u ON u.user_id = i.issue_owner
             WHERE i.project_id=?
             ORDER BY date(i.issue_date) DESC, i.issue_id DESC
            """,
            (pid,),
        ).fetchall()
        return {"project": project, "issues": issues}

    def get_project_issues_payload(self, pid: int) -> list[dict[str, Any]] | None:
        bundle = self.get_project_issues(pid)
        if not bundle:
            return None
        return [dict(r) for r in bundle["issues"]]

    def get_project_deviations(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        deviations = self.db.execute(
            """
            SELECT d.*, u.username AS creator_name
              FROM project_deviation d
              LEFT JOIN user u ON u.user_id = d.created_by
             WHERE d.project_id=?
             ORDER BY date(d.created_at) DESC, d.deviation_id DESC
            """,
            (pid,),
        ).fetchall()
        return {"project": project, "deviations": deviations}

    def get_project_deviations_payload(self, pid: int) -> list[dict[str, Any]] | None:
        bundle = self.get_project_deviations(pid)
        if not bundle:
            return None
        return [dict(r) for r in bundle["deviations"]]

    def get_deviation_detail_bundle(self, pid: int, deviation_id: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        deviation = self.db.execute(
            """
            SELECT d.*, u.username AS creator_name
              FROM project_deviation d
              LEFT JOIN user u ON u.user_id = d.created_by
             WHERE d.deviation_id=? AND d.project_id=?
            """,
            (deviation_id, pid),
        ).fetchone()
        if not deviation:
            return {"project": project, "deviation": None}

        notes = self.db.execute(
            """
            SELECT n.*, u.username AS creator_name
              FROM project_deviation_note n
              LEFT JOIN user u ON u.user_id = n.created_by
             WHERE n.deviation_id=?
             ORDER BY date(n.created_at) DESC, n.note_id DESC
            """,
            (deviation_id,),
        ).fetchall()

        time_entries = self.db.execute(
            """
            SELECT te.*, u.username AS user_name, gt.name AS task_name
              FROM time_entry te
              LEFT JOIN user u ON u.user_id = te.user_id
              LEFT JOIN gantt_task gt ON gt.task_id = te.task_id
             WHERE te.deviation_id=? AND te.project_id=?
             ORDER BY date(te.entry_date) DESC, te.time_entry_id DESC
            """,
            (deviation_id, pid),
        ).fetchall()

        return {
            "project": project,
            "deviation": deviation,
            "notes": notes,
            "time_entries": time_entries,
        }
