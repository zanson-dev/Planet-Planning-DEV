from __future__ import annotations

from typing import Any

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

    def _build_project_documents(self, project: dict[str, Any] | None) -> list[dict[str, Any]]:
        if not project:
            return []
        project_name = str(project.get("project") or project.get("name") or "").strip()
        if not project_name.startswith("DEMO -"):
            return []
        documents: list[dict[str, Any]] = []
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
                "domain": "Documents & Drawings",
                "owner": "Document controller equivalent",
                "status": "Active",
                "destination": f"/project/{project['id']}/documents",
            },
            {
                "domain": "Quality & Safety",
                "owner": "Issues / Deviations / Diary",
                "status": "Active",
                "destination": f"/project/{project['id']}/deviations",
            },
            {
                "domain": "Resources",
                "owner": "Staffing / Machines / Materials",
                "status": "Active",
                "destination": f"/project/{project['id']}/resources",
            },
            {
                "domain": "Reporting",
                "owner": "Dashboard and economy follow-up",
                "status": "Active",
                "destination": "/dashboards",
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

    def get_project_schedule_bundle(self, pid: int) -> dict[str, Any] | None:
        self.projects.sync_budget_tasks(pid)
        project, tasks = self.projects.get_project_with_tasks(pid)
        if not project:
            return None
        summary = self.projects.get_project_summary(pid)
        return {
            "project": project,
            "tasks": tasks,
            "summary": summary,
        }

    def get_project_economy_overview_bundle(self) -> dict[str, Any]:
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
                   COALESCE(ip.incoming_pending_total, 0) AS incoming_pending_total
              FROM p
              LEFT JOIN bsum ON bsum.budget_id = p.budget_id
              LEFT JOIN csum ON csum.cost_estimate_id = p.cost_estimate_id
              LEFT JOIN o ON o.project_id = p.project_id
              LEFT JOIN ia ON ia.project_id = p.project_id
              LEFT JOIN ip ON ip.project_id = p.project_id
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
        summary = {
            "documents": len(documents),
            "drawings": sum(1 for doc in documents if doc.get("kind") == "Ritning"),
            "models": sum(1 for doc in documents if doc.get("kind") == "Modell"),
            "approved": sum(1 for doc in documents if "Godk" in str(doc.get("status") or "")),
        }
        return {
            "project": project,
            "documents": documents,
            "summary": summary,
            "revision_log": list(self._DEMO_PROJECT_DOCUMENT_REVISION_LOG) if documents else [],
            "linked_flows": list(self._DEMO_PROJECT_DOCUMENT_LINKS) if documents else [],
        }

    def get_project_structure_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
        return {
            "project": project,
            "corporate_context": self._build_project_corporate_context(project),
            "command_structure": self._build_project_command_structure(project),
            "lifecycle": list(self._DEMO_PROJECT_LIFECYCLE),
            "wbs_preview": self._build_project_wbs_preview(project),
            "contracts": self._get_related_project_contracts(project),
        }

    def get_project_contract_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None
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

        contract_summary = {
            "contracts": len(contracts),
            "active": sum(1 for row in contracts if str(row.get("status") or "") in {"active", "signed"}),
            "value": round(sum(float(row.get("contract_value") or 0) for row in contracts), 2),
        }

        return {
            "project": project,
            "corporate_context": corporate_context,
            "contracts": contracts,
            "governance": governance,
            "contract_summary": contract_summary,
        }

    def get_project_procurement_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        procurement_items: list[dict[str, Any]] = []
        if str(project.get("project") or "").startswith("DEMO -"):
            procurement_items = [dict(row) for row in self._DEMO_PROJECT_PROCUREMENT]

        summary = {
            "items": len(procurement_items),
            "pending": sum(1 for row in procurement_items if row.get("status") == "pending"),
            "active": sum(1 for row in procurement_items if row.get("status") in {"active", "approved"}),
            "value": round(sum(float(row.get("value") or 0) for row in procurement_items), 2),
        }

        return {
            "project": project,
            "procurement_items": procurement_items,
            "summary": summary,
        }

    def get_project_resources_bundle(self, pid: int) -> dict[str, Any] | None:
        project = self.projects.get_project(pid)
        if not project:
            return None

        resource_data = {"staffing": [], "machines": [], "materials": []}
        if str(project.get("project") or "").startswith("DEMO -"):
            resource_data = {
                "staffing": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["staffing"]],
                "machines": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["machines"]],
                "materials": [dict(row) for row in self._DEMO_PROJECT_RESOURCES["materials"]],
            }

        time_entries = self.projects.get_time_entries(pid)
        summary = {
            "staffing": len(resource_data["staffing"]),
            "machines": len(resource_data["machines"]),
            "materials": len(resource_data["materials"]),
            "hours_logged": round(sum(float(entry.get("hours") or 0) for entry in time_entries), 2),
        }

        return {
            "project": project,
            "staffing": resource_data["staffing"],
            "machines": resource_data["machines"],
            "materials": resource_data["materials"],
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

        return {
            "project": project,
            "time_entries": self.projects.get_time_entries(pid),
            "users": self.projects.get_users(),
            "tasks": self.projects.get_tasks(pid),
            "deviations": deviations,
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
