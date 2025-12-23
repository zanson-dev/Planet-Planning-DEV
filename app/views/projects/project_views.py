from flask import Blueprint, render_template, request, redirect, g, url_for, jsonify, session, current_app
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import uuid
from io import BytesIO
from flask import send_file
from datetime import datetime, timedelta
from utils.auth import login_required
from services.project_service import ProjectService
from database.lifecycle import open_db
from dao.generated_daos import BudgetDAO, BudgetItemDAO, CostEstimateDAO, CostEstimateItemDAO
from dao.budget_category_dao import BudgetCategoryDAO
from dao.generated_daos import IssuesDAO
from invoices.models.accounting import AccountsStore
from invoices.models.workflow import IncomingWorkflowStore
from scaffold.permissions import user_roles

try:
    from logging_system.services.audit_service import safe_log_mutation
except Exception:  # pragma: no cover
    safe_log_mutation = None  # type: ignore[assignment]


project_bp = Blueprint("project", __name__, url_prefix="/projects/active")
time_bp = Blueprint("time", __name__, url_prefix="")


def svc():
    db = getattr(g, "db", None) or open_db()
    return ProjectService(db)


def _ensure_admin_or_manager():
    roles = user_roles()
    if not ({"ADMIN", "MANAGER"} & roles):
        from flask import abort

        abort(403)


def _ensure_economy_viewer():
    _ensure_admin_or_manager()


def _user_id() -> int | None:
    uid = None
    try:
        user = session.get("user") or {}
        uid = user.get("user_id") or user.get("id")
    except Exception:
        uid = None
    try:
        return int(uid) if uid is not None else None
    except Exception:
        return None


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


# GET list HTML
@project_bp.route("")
@project_bp.route("/")
@login_required
def list_projects():
    project = svc().get_all_projects()
    return render_template("views/project_list.html", project=project)


# ---------------------------------------------
# VIEW: PROJECT GANTT / SCHEDULE
# ---------------------------------------------
@project_bp.route("/<int:pid>/schedule")
@login_required
def view_project_schedule(pid):
    svc().sync_budget_tasks(pid)
    project, tasks = svc().get_project_with_tasks(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    summary = svc().get_project_summary(pid)
    return render_template(
        "views/project_gantt.html",
        project=project,
        tasks=tasks,
        summary=summary,
    )


@project_bp.route("/<int:pid>/details")
@login_required
def view_project_details(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    issues = g.db.execute(
        """
        SELECT i.*, u.username AS owner_name
          FROM issues i
          LEFT JOIN user u ON u.user_id = i.issue_owner
         WHERE i.project_id=?
         ORDER BY date(i.issue_date) DESC, i.issue_id DESC
        """,
        (pid,),
    ).fetchall()

    diary_entries = svc().get_diary_entries(pid)
    deviations = g.db.execute(
        """
        SELECT d.*, u.username AS creator_name
          FROM project_deviation d
          LEFT JOIN user u ON u.user_id = d.created_by
         WHERE d.project_id=?
         ORDER BY date(d.created_at) DESC, d.deviation_id DESC
        """,
        (pid,),
    ).fetchall()

    roles = user_roles()
    is_admin = "ADMIN" in roles
    is_manager = "MANAGER" in roles

    invoice_approvers = None
    users = []
    if is_admin or is_manager:
        wf_store = IncomingWorkflowStore(g.db)
        invoice_approvers = wf_store.get_project_approvers(pid) or {}
        users = g.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()
        users = [dict(r) for r in users]

    return render_template(
        "views/project_details.html",
        project=project,
        issues=issues,
        diary_entries=diary_entries,
        deviations=deviations,
        invoice_approvers=invoice_approvers,
        users=users,
        can_edit_invoice_approvers=(is_admin or is_manager),
    )


@project_bp.route("/economy")
@login_required
def project_economy_overview():
    _ensure_economy_viewer()

    # Ensure invoicing tables exist even if the user hasn't visited invoicing pages yet.
    from invoices.models.accounting import ensure_accounting_schema
    from invoices.models.schema import ensure_invoice_schema
    from invoices.models.workflow import ensure_workflow_schema

    ensure_invoice_schema(g.db)
    ensure_accounting_schema(g.db)
    ensure_workflow_schema(g.db)

    rows = g.db.execute(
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

    return render_template("views/project_economy_overview.html", projects=projects, summary=summary)


@project_bp.route("/<int:pid>/invoice-approvers", methods=["POST"])
@login_required
def set_invoice_approvers(pid: int):
    _ensure_admin_or_manager()

    def _int_or_none(key: str) -> int | None:
        raw = (request.form.get(key) or "").strip()
        if not raw:
            return None
        try:
            return int(raw)
        except Exception:
            return None

    team_leader_user_id = _int_or_none("team_leader_user_id")
    project_manager_user_id = _int_or_none("project_manager_user_id")

    wf_store = IncomingWorkflowStore(g.db)
    wf_store.set_project_approvers(
        pid,
        team_leader_user_id=team_leader_user_id,
        project_manager_user_id=project_manager_user_id,
        updated_by=_user_id(),
    )
    wf_store.apply_project_mapping_to_pending_workflows(pid, actor_user_id=_user_id())

    return redirect(url_for("project.view_project_details", pid=pid))

# ---------------------------------------------
# AJAX: GANTT TASKS (LIST/CREATE)
# ---------------------------------------------
@project_bp.route("/<int:pid>/schedule/tasks", methods=["GET", "POST"])
@login_required
def project_schedule_tasks(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        tasks = svc().get_tasks(pid)
        summary = svc().get_project_summary(pid)
        return jsonify({"tasks": tasks, "summary": summary})

    data = request.get_json() or {}
    try:
        task = svc().create_task(pid, data)
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400

    summary = svc().get_project_summary(pid)
    return jsonify({"status": "success", "task": task, "summary": summary}), 201


# ---------------------------------------------
# AJAX: UPDATE / DELETE SINGLE GANTT TASK
# ---------------------------------------------
@project_bp.route("/schedule/tasks/<int:task_id>", methods=["PUT", "DELETE"])
@login_required
def project_schedule_task_detail(task_id):
    if request.method == "DELETE":
        task = svc().get_task(task_id)
        if not task:
            return jsonify({"status": "error", "message": "Task not found"}), 404
        try:
            svc().delete_task(task_id)
            summary = svc().get_project_summary(task["project_id"])
            return jsonify({"status": "success", "deleted_id": task_id, "summary": summary})
        except LookupError:
            return jsonify({"status": "error", "message": "Task not found"}), 404

    data = request.get_json() or {}
    try:
        task = svc().update_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400

    summary = svc().get_project_summary(task["project_id"])
    return jsonify({"status": "success", "task": task, "summary": summary})


@project_bp.route("/schedule/tasks/<int:task_id>/dates", methods=["POST"])
@login_required
def project_schedule_task_dates(task_id):
    data = request.get_json() or {}
    try:
        task = svc().update_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "task": task})


# ---------------------------------------------
# AJAX: REORDER TASKS
# ---------------------------------------------
@project_bp.route("/<int:pid>/schedule/reorder", methods=["POST"])
@login_required
def project_schedule_reorder(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    data = request.get_json() or {}
    order = data.get("order") or []
    try:
        svc().reorder_tasks(pid, order)
        tasks = svc().get_tasks(pid)
        summary = svc().get_project_summary(pid)
        return jsonify({"status": "success", "tasks": tasks, "summary": summary})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


# ---------------------------------------------
# VIEW: PROJECT LOGBOOK (SEPARATE SCREENS)
# ---------------------------------------------
@project_bp.route("/<int:pid>/logbook")
@login_required
def view_project_logbook(pid):
    # Backward compatibility: redirect combined logbook to time entry page
    return redirect(url_for("project.view_project_time", pid=pid))


@project_bp.route("/<int:pid>/time")
@time_bp.route("/time", methods=["GET"])
@login_required
def view_project_time(pid=None):
    if pid is None:
        # Global time page
        projects = svc().get_all_projects()
        time_entries = svc().get_time_entries_all()
        return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)

    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    time_entries = svc().get_time_entries(pid)
    users = svc().get_users()
    tasks = svc().get_tasks(pid)
    deviations = g.db.execute(
        """
        SELECT deviation_id, title
          FROM project_deviation
         WHERE project_id=?
         ORDER BY date(created_at) DESC, deviation_id DESC
        """,
        (pid,),
    ).fetchall()

    return render_template(
        "views/project_time.html",
        project=project,
        time_entries=time_entries,
        users=users,
        tasks=tasks,
        deviations=deviations,
    )


@project_bp.route("/<int:pid>/diary")
@login_required
def view_project_diary(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    diary_entries = svc().get_diary_entries(pid)
    return render_template(
        "views/project_diary.html",
        project=project,
        diary_entries=diary_entries,
    )


# ---------------------------------------------
# AJAX: TIME ENTRIES
# ---------------------------------------------
@project_bp.route("/<int:pid>/time-entries", methods=["GET", "POST"])
@login_required
def project_time_entries(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        entries = svc().get_time_entries(pid)
        return jsonify({"entries": entries})

    data = request.get_json() or {}
    try:
        entry = svc().create_time_entry(pid, data, session.get("user"))
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "entry": entry}), 201


@project_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@time_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@login_required
def time_entry_detail(entry_id):
    if request.method == "DELETE":
        try:
            svc().delete_time_entry(entry_id)
            return jsonify({"status": "success", "deleted_id": entry_id})
        except LookupError:
            return jsonify({"status": "error", "message": "Time entry not found"}), 404

    data = request.get_json() or {}
    try:
        entry = svc().update_time_entry(entry_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Time entry not found"}), 404
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "entry": entry})


# ---------------------------------------------
# AJAX: PROJECT DIARY
# ---------------------------------------------
@project_bp.route("/<int:pid>/diary", methods=["GET", "POST"])
@login_required
def project_diary(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        entries = svc().get_diary_entries(pid)
        return jsonify({"entries": entries})

    data = request.get_json() or {}
    try:
        entry = svc().create_diary_entry(pid, data, session.get("user"))
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "entry": entry}), 201


@project_bp.route("/diary/<int:diary_id>", methods=["PUT", "DELETE"])
@login_required
def diary_entry_detail(diary_id):
    if request.method == "DELETE":
        try:
            svc().delete_diary_entry(diary_id)
            return jsonify({"status": "success", "deleted_id": diary_id})
        except LookupError:
            return jsonify({"status": "error", "message": "Diary entry not found"}), 404

    data = request.get_json() or {}
    try:
        entry = svc().update_diary_entry(diary_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Diary entry not found"}), 404
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "entry": entry})


@project_bp.route("/diary/<int:diary_id>/images", methods=["POST"])
@login_required
def diary_entry_images(diary_id):
    entry = svc().get_diary_entry(diary_id)
    if not entry:
        return jsonify({"status": "error", "message": "Diary entry not found"}), 404

    files = request.files.getlist("images")
    if not files:
        return jsonify({"status": "error", "message": "No files provided"}), 400

    svc().add_diary_images(diary_id, files)
    updated = svc().get_diary_entry(diary_id)
    return jsonify({"status": "success", "entry": updated})


@project_bp.route("/diary/image/<int:image_id>", methods=["GET"])
@login_required
def diary_image_stream(image_id):
    row = svc().project_diary_image_dao.get(image_id)
    if not row:
        return jsonify({"status": "error", "message": "Image not found"}), 404
    data = row["image_data"]
    if data is None:
        return jsonify({"status": "error", "message": "No image data"}), 404
    ct = row["content_type"] or "image/jpeg"
    return send_file(BytesIO(data), mimetype=ct)


@project_bp.route("/diary/image/<int:image_id>", methods=["DELETE"])
@login_required
def diary_image_delete(image_id):
    try:
        svc().delete_diary_image(image_id)
    except LookupError:
        return jsonify({"status": "error", "message": "Image not found"}), 404
    return jsonify({"status": "success", "deleted_id": image_id})


# ---------------------------------------------
# GLOBAL TIME ENTRIES (NOT TIED TO ONE PROJECT)
# ---------------------------------------------
@project_bp.route("/time", methods=["GET"])
@login_required
def view_time_entries():
    projects = svc().get_all_projects()
    time_entries = svc().get_time_entries_all()
    return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)


@project_bp.route("/time-entries", methods=["GET", "POST"])
@time_bp.route("/time-entries", methods=["GET", "POST"])
@login_required
def time_entries_global():
    if request.method == "GET":
        project_id = request.args.get("project_id")
        if project_id:
            try:
                pid = int(project_id)
            except (TypeError, ValueError):
                return jsonify({"status": "error", "message": "Invalid project id"}), 400
            entries = svc().get_time_entries(pid)
        else:
            entries = svc().get_time_entries_all()
        return jsonify({"entries": entries})

    data = request.get_json() or {}
    try:
        pid = int(data.get("project_id"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Project is required"}), 400
    try:
        entry = svc().create_time_entry(pid, data, session.get("user"))
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    return jsonify({"status": "success", "entry": entry}), 201


@time_bp.route("/time/overview", methods=["GET"])
@login_required
def time_overview():
    time_entries = svc().get_time_entries_all()
    return render_template("views/time_overview.html", time_entries=time_entries)


# ---------------------------------------------
# ISSUES (GLOBAL)
# ---------------------------------------------
@project_bp.route("/<int:pid>/issues", methods=["GET"])
@login_required
def view_project_issues(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))
    issues = g.db.execute(
        """
        SELECT i.*, u.username AS owner_name
          FROM issues i
          LEFT JOIN user u ON u.user_id = i.issue_owner
         WHERE i.project_id=?
         ORDER BY date(i.issue_date) DESC, i.issue_id DESC
        """,
        (pid,),
    ).fetchall()
    return render_template("views/project_issues.html", project=project, issues=issues)


@project_bp.route("/<int:pid>/issues/data", methods=["GET", "POST"])
@login_required
def project_issues_data(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        issues = g.db.execute(
            """
            SELECT i.*, u.username AS owner_name
              FROM issues i
              LEFT JOIN user u ON u.user_id = i.issue_owner
             WHERE i.project_id=?
             ORDER BY date(i.issue_date) DESC, i.issue_id DESC
            """,
            (pid,),
        ).fetchall()
        return jsonify({"issues": [dict(r) for r in issues]})

    data = request.get_json() or {}
    title = (data.get("issue_title") or data.get("title") or "").strip()
    desc = (data.get("issue_description") or data.get("description") or "").strip()
    date = data.get("issue_date") or datetime.utcnow().date().isoformat()
    owner = session.get("user", {}).get("user_id")
    if not title:
        return jsonify({"status": "error", "message": "Titel kravs"}), 400
    g.db.execute(
        """
        INSERT INTO issues (issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar, project_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, desc, date, owner, data.get("issue_status"), data.get("issue_calendar"), pid),
    )
    g.db.commit()
    return jsonify({"status": "success"})


@project_bp.route("/<int:pid>/issues/<int:issue_id>", methods=["DELETE"])
@login_required
def delete_issue(pid, issue_id):
    row = g.db.execute("SELECT issue_id FROM issues WHERE issue_id=? AND project_id=?", (issue_id, pid)).fetchone()
    if not row:
        return jsonify({"status": "error", "message": "Issue not found"}), 404
    g.db.execute("DELETE FROM issues WHERE issue_id=?", (issue_id,))
    g.db.commit()
    return jsonify({"status": "success", "deleted_id": issue_id})


# ---------------------------------------------
# DEVIATIONS (AVVIKELSER) PER PROJECT
# ---------------------------------------------
@project_bp.route("/<int:pid>/deviation/toggle", methods=["POST"])
@login_required
def toggle_deviation(pid):
    row = g.db.execute("SELECT project_id, diviation_exist FROM project WHERE project_id=?", (pid,)).fetchone()
    if not row:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    current = row["diviation_exist"] or 0
    new_val = 0 if current else 1
    g.db.execute("UPDATE project SET diviation_exist=? WHERE project_id=?", (new_val, pid))
    g.db.commit()
    return jsonify({"status": "success", "project_id": pid, "diviation_exist": new_val})


@project_bp.route("/<int:pid>/deviations", methods=["GET"])
@login_required
def view_project_deviations(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))
    deviations = g.db.execute(
        """
        SELECT d.*, u.username AS creator_name
          FROM project_deviation d
          LEFT JOIN user u ON u.user_id = d.created_by
         WHERE d.project_id=?
         ORDER BY date(d.created_at) DESC, d.deviation_id DESC
        """,
        (pid,),
    ).fetchall()
    return render_template("views/project_deviations.html", project=project, deviations=deviations)


@project_bp.route("/<int:pid>/deviations/data", methods=["GET", "POST"])
@login_required
def project_deviations_data(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        deviations = g.db.execute(
            """
            SELECT d.*, u.username AS creator_name
              FROM project_deviation d
              LEFT JOIN user u ON u.user_id = d.created_by
             WHERE d.project_id=?
             ORDER BY date(d.created_at) DESC, d.deviation_id DESC
            """,
            (pid,),
        ).fetchall()
        return jsonify({"deviations": [dict(r) for r in deviations]})

    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    desc = (data.get("description") or "").strip()
    impact = (data.get("impact") or "").strip()
    creator = session.get("user", {}).get("user_id")
    if not title:
        return jsonify({"status": "error", "message": "Titel kravs"}), 400
    g.db.execute(
        """
        INSERT INTO project_deviation (project_id, title, description, impact, created_by)
        VALUES (?, ?, ?, ?, ?)
        """,
        (pid, title, desc, impact, creator),
    )
    g.db.commit()
    return jsonify({"status": "success"})


@project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["DELETE"])
@login_required
def delete_deviation(pid, deviation_id):
    row = g.db.execute(
        "SELECT deviation_id FROM project_deviation WHERE deviation_id=? AND project_id=?",
        (deviation_id, pid),
    ).fetchone()
    if not row:
        return jsonify({"status": "error", "message": "Deviation not found"}), 404
    g.db.execute("DELETE FROM project_deviation WHERE deviation_id=?", (deviation_id,))
    g.db.commit()
    return jsonify({"status": "success", "deleted_id": deviation_id})


@project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["GET"])
@login_required
def view_deviation_detail(pid, deviation_id):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    deviation = g.db.execute(
        """
        SELECT d.*, u.username AS creator_name
          FROM project_deviation d
          LEFT JOIN user u ON u.user_id = d.created_by
         WHERE d.deviation_id=? AND d.project_id=?
        """,
        (deviation_id, pid),
    ).fetchone()
    if not deviation:
        return redirect(url_for("project.view_project_deviations", pid=pid))

    notes = g.db.execute(
        """
        SELECT n.*, u.username AS creator_name
          FROM project_deviation_note n
          LEFT JOIN user u ON u.user_id = n.created_by
         WHERE n.deviation_id=?
         ORDER BY date(n.created_at) DESC, n.note_id DESC
        """,
        (deviation_id,),
    ).fetchall()

    time_entries = g.db.execute(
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

    return render_template(
        "views/project_deviation_detail.html",
        project=project,
        deviation=deviation,
        notes=notes,
        time_entries=time_entries,
    )


@project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes", methods=["POST"])
@login_required
def create_deviation_note(pid, deviation_id):
    dev = g.db.execute(
        "SELECT deviation_id FROM project_deviation WHERE deviation_id=? AND project_id=?",
        (deviation_id, pid),
    ).fetchone()
    if not dev:
        return jsonify({"status": "error", "message": "Deviation not found"}), 404

    data = request.get_json() or {}
    note_text = (data.get("note") or "").strip()
    if not note_text:
        return jsonify({"status": "error", "message": "Anteckning kravs"}), 400
    creator = session.get("user", {}).get("user_id")
    cur = g.db.execute(
        """
        INSERT INTO project_deviation_note (deviation_id, note, created_by)
        VALUES (?, ?, ?)
        """,
        (deviation_id, note_text, creator),
    )
    g.db.commit()
    note_id = cur.lastrowid
    note_row = g.db.execute(
        """
        SELECT n.*, u.username AS creator_name
          FROM project_deviation_note n
          LEFT JOIN user u ON u.user_id = n.created_by
         WHERE n.note_id=?
        """,
        (note_id,),
    ).fetchone()
    return jsonify({"status": "success", "note": dict(note_row) if note_row else {"note_id": note_id, "note": note_text}}), 201


@project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes/<int:note_id>", methods=["DELETE"])
@login_required
def delete_deviation_note(pid, deviation_id, note_id):
    row = g.db.execute(
        "SELECT note_id FROM project_deviation_note WHERE note_id=? AND deviation_id=?",
        (note_id, deviation_id),
    ).fetchone()
    if not row:
        return jsonify({"status": "error", "message": "Note not found"}), 404
    g.db.execute("DELETE FROM project_deviation_note WHERE note_id=?", (note_id,))
    g.db.commit()
    return jsonify({"status": "success", "deleted_id": note_id})


# ---------------------------------------------
# AJAX: CREATE NEW PROJECT
# ---------------------------------------------
@project_bp.route("/create", methods=["POST"])
@login_required
def create_project_ajax():
    data = request.get_json()

    pid = svc().create_project(data)
    project = svc().get_project(pid)

    project_account = None
    warning = None
    if current_app.config.get("PROJECT_ACCOUNT_AUTO_CREATE", True):
        try:
            start_at = int(current_app.config.get("PROJECT_ACCOUNT_START_AT") or 5000)
        except Exception:
            start_at = 5000

        try:
            store = AccountsStore(g.db)
            project_account = store.ensure_project_account(
                pid,
                project_name=(project or {}).get("project") or (project or {}).get("name"),
                updated_by=_user_id(),
                start_at=start_at,
            )
            if project is not None and project_account and project_account.get("account_number"):
                project["project_account_number"] = project_account.get("account_number")
        except Exception:
            # Project creation must not fail just because accounting mapping failed.
            warning = "Project created, but project account allocation failed. You can set it manually under Settings → Economy."

    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="project",
                entity_id=str(pid),
                action="project.created",
                actor_user_id=_user_id(),
                before=None,
                after={"project_id": pid},
                meta={"changed_fields": list((data or {}).keys())},
            )

    return jsonify({
        "status": "success",
        "message": "Projekt skapat",
        "project": project,
        "project_account": project_account,
        "warning": warning,
    })


# ---------------------------------------------
# AJAX: EDIT PROJECT
# ---------------------------------------------
@project_bp.route("/<int:pid>/update", methods=["POST"])
@login_required
def update_project_ajax(pid):
    data = request.get_json()

    updated = svc().update_project(pid, data)

    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="project",
                entity_id=str(pid),
                action="project.updated",
                actor_user_id=_user_id(),
                before=None,
                after={"project_id": pid},
                meta={"changed_fields": list((data or {}).keys())},
            )

    return jsonify({
        "status": "success",
        "message": "Projekt uppdaterat",
        "project": updated
    })


# ---------------------------------------------
# AJAX: DELETE PROJECT
# ---------------------------------------------
@project_bp.route("/<int:pid>/delete", methods=["POST"])
@login_required
def delete_project(pid):
    svc().delete_project(pid)
    if safe_log_mutation:
        lg = _app_logger()
        if lg:
            safe_log_mutation(
                logger=lg,
                entity_type="project",
                entity_id=str(pid),
                action="project.deleted",
                actor_user_id=_user_id(),
                before=None,
                after=None,
                meta=None,
            )
    return jsonify({"status": "success", "deleted_id": pid})


# ---------------------------------------------
# VIEW: PROJECT BUDGET
# ---------------------------------------------
@project_bp.route("/<int:pid>/budget")
@login_required
def view_project_budget(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    budget = None
    items = []
    summary = {"total": 0, "count": 0}
    categories = BudgetCategoryDAO(g.db).all()
    budget_id = (project.get("raw") or {}).get("budget_id")
    total_budget_amount = 0
    if (project.get("raw") or {}).get("budget_id") and (project.get("raw") or {}).get("budget_id") is not None:
        # read total amount from budget table if available
        try:
            total_budget_amount = BudgetDAO(g.db).get(budget_id)["total_amount"] or 0
        except Exception:
            total_budget_amount = 0

    # Typical percentage blueprint per budget category (sums to ~100%)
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
    remaining_amount = max(0.0, total_budget_amount * (1 - mapped_total_perc / 100.0)) if total_budget_amount else 0
    other_share = (remaining_amount / len(other_cats)) if other_cats else 0
    if budget_id:
        budget = BudgetDAO(g.db).get(budget_id)
        items = g.db.execute(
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

        # Contract categories -> update budget.fixed_costs with their total
        try:
            contract_total = (
                g.db.execute(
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
            g.db.execute("UPDATE budget SET fixed_costs=? WHERE budget_id=?", (contract_total, budget_id))
            g.db.commit()
        except Exception:
            pass

    items_by_cat = {}
    budget_totals_by_cat = {}
    for itm in items:
        cid = itm["budget_category_id"]
        if cid is not None and cid not in items_by_cat:
            items_by_cat[cid] = itm
        if cid is not None:
            budget_totals_by_cat[cid] = (itm["line_total"] or 0)
    # If no line_total recorded for a category, assign default share based on perc_map / fallback
    for c in categories:
        if c["category_id"] not in budget_totals_by_cat:
            pct = perc_map.get(c["name"])
            if pct:
                budget_totals_by_cat[c["category_id"]] = total_budget_amount * (pct / 100.0)
            else:
                budget_totals_by_cat[c["category_id"]] = other_share

    return render_template(
        "views/project_budget.html",
        project=project,
        budget=budget,
        items=items,
        summary=summary,
        categories=categories,
        items_by_cat=items_by_cat,
        budget_totals_by_cat=budget_totals_by_cat,
    )


@project_bp.route("/<int:pid>/budget/create", methods=["POST"])
@login_required
def create_project_budget(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    data = request.form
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
        return render_template(
            "views/project_budget.html",
            project=project,
            budget=None,
            error="Totalbelopp krävs",
            categories=BudgetCategoryDAO(g.db).all(),
            items=[],
            summary={"total": 0, "count": 0},
            items_by_cat={},
        )

    dao = BudgetDAO(g.db)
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
        g.db.execute("UPDATE project SET budget_id=? WHERE project_id=?", (budget_id, pid))
        g.db.commit()
    except Exception:
        pass

    # seed one empty budget_item per category for inline editing
    categories = BudgetCategoryDAO(g.db).all()
    item_dao = BudgetItemDAO(g.db)
    for cat in categories:
        item_dao.create(
            budget_id,
            (cat["name"] if "name" in cat.keys() else ""),
            0,
            0,
            cat["category_id"],
        )

    try:
        svc().sync_budget_tasks(pid)
    except Exception:
        pass

    return redirect(url_for("project.view_project_budget", pid=pid))


@project_bp.route("/<int:pid>/budget/item", methods=["POST"])
@login_required
def add_budget_item(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    budget_id = (project.get("raw") or {}).get("budget_id")
    if not budget_id:
        return redirect(url_for("project.view_project_budget", pid=pid))

    data = request.form
    categories = BudgetCategoryDAO(g.db).all()
    item_dao = BudgetItemDAO(g.db)

    for cat in categories:
        cid = cat["category_id"]
        unit_cost = data.get(f"unit_cost_{cid}")
        unit_cost_val = 0
        if unit_cost not in (None, ""):
            try:
                unit_cost_val = float(unit_cost)
            except ValueError:
                pass
        line_total = unit_cost_val  # allocated value mirrors unit_cost now

        existing = g.db.execute(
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
        svc().sync_budget_tasks(pid)
    except Exception:
        pass

    return redirect(url_for("project.view_project_budget", pid=pid))


@project_bp.route("/<int:pid>/budget/cleanup", methods=["POST"])
@login_required
def cleanup_budget_items(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    budget_id = (project.get("raw") or {}).get("budget_id")
    if not budget_id:
        return jsonify({"status": "error", "message": "No budget"}), 400
    g.db.execute("DELETE FROM budget_item WHERE budget_id=? AND COALESCE(line_total,0)=0", (budget_id,))
    g.db.commit()
    try:
        svc().sync_budget_tasks(pid)
    except Exception:
        pass
    return jsonify({"status": "success"})


@project_bp.route("/<int:pid>/budget/restore", methods=["POST"])
@login_required
def restore_budget_defaults(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    budget_id = (project.get("raw") or {}).get("budget_id")
    if not budget_id:
        return jsonify({"status": "error", "message": "No budget"}), 400

    categories = BudgetCategoryDAO(g.db).all()
    total_amount = 0
    try:
        total_amount = BudgetDAO(g.db).get(budget_id)["total_amount"] or 0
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

    item_dao = BudgetItemDAO(g.db)
    for c in categories:
        existing = g.db.execute(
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
        svc().sync_budget_tasks(pid)
    except Exception:
        pass
    return jsonify({"status": "success"})


# ---------------------------------------------
# VIEW: PROJECT COST ESTIMATE
# ---------------------------------------------
@project_bp.route("/<int:pid>/cost-estimate")
@login_required
def view_project_cost_estimate(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    categories = BudgetCategoryDAO(g.db).all()
    cost_categories = g.db.execute(
        "SELECT * FROM cost_category ORDER BY name"
    ).fetchall()
    cost_cats_by_budget = {}
    for cc in cost_categories:
        key = cc["budget_category_key"] or ""
        cost_cats_by_budget.setdefault(key, []).append(cc)
    cost_estimate = None
    items = []
    summary = {"total": 0, "count": 0}
    budget_totals_by_cat = {}
    budget_id = (project.get("raw") or {}).get("budget_id")
    if budget_id:
        rows = g.db.execute(
            "SELECT budget_category_id, SUM(line_total) AS total FROM budget_item WHERE budget_id=? GROUP BY budget_category_id",
            (budget_id,),
        ).fetchall()
        for r in rows:
            budget_totals_by_cat[r["budget_category_id"]] = r["total"] or 0
    budget_total_sum = sum(budget_totals_by_cat.values()) if budget_totals_by_cat else 0
    # Default blueprint allocation: even split of total budget across visible cost categories (per budget category with budget>0)
    default_allocs = {}
    visible_cost_cat_ids = []
    for cat in categories:
        cat_total = budget_totals_by_cat.get(cat["category_id"], 0)
        if cat_total and cat_total > 0:
            for cc in cost_cats_by_budget.get(cat["name"], []):
                visible_cost_cat_ids.append(cc["category_id"])
    if visible_cost_cat_ids and budget_total_sum:
        share = budget_total_sum / len(visible_cost_cat_ids)
        for cid in visible_cost_cat_ids:
            default_allocs[cid] = share

    ce_id = (project.get("raw") or {}).get("cost_estimate_id")
    if ce_id:
        cost_estimate = CostEstimateDAO(g.db).get(ce_id)
        items = g.db.execute(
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
            line = itm["line_total"] or qty * cost
            total += line
        summary = {"total": total, "count": len(items)}

    items_by_costcat = {}
    for itm in items:
        cid = str(itm["item_category"] or "").strip()
        items_by_costcat.setdefault(cid, []).append(itm)

    accounts_store = AccountsStore(g.db)
    accounts = accounts_store.list_accounts(active_only=True)

    return render_template(
        "views/project_cost_estimate.html",
        project=project,
        cost_estimate=cost_estimate,
        categories=categories,
        cost_cats_by_budget=cost_cats_by_budget,
        items_by_costcat=items_by_costcat,
        summary=summary,
        budget_totals_by_cat=budget_totals_by_cat,
        budget_total_sum=budget_total_sum,
        default_allocs=default_allocs,
        accounts=accounts,
    )


@project_bp.route("/<int:pid>/cost-estimate/create", methods=["POST"])
@login_required
def create_project_cost_estimate(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    data = request.form
    total_amount = data.get("total_amount")
    currency = data.get("currency", "SEK")
    notes = data.get("notes")

    # If a budget exists, mirror its total amount as the cost estimate total.
    budget_id = (project.get("raw") or {}).get("budget_id")
    if budget_id:
        budget = BudgetDAO(g.db).get(budget_id)
        if budget is not None:
            try:
                budget_total = budget["total_amount"]
            except Exception:
                budget_total = None
            if budget_total is not None:
                total_amount = budget_total

    if total_amount in (None, ""):
        return redirect(url_for("project.view_project_cost_estimate", pid=pid))

    dao = CostEstimateDAO(g.db)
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
        g.db.execute("UPDATE project SET cost_estimate_id=? WHERE project_id=?", (ce_id, pid))
        g.db.commit()
    except Exception:
        pass

    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@project_bp.route("/<int:pid>/cost-estimate/item", methods=["POST"])
@login_required
def add_cost_estimate_item(pid):
    project = svc().get_project(pid)
    if not project:
        return redirect(url_for("project.list_projects"))

    ce_id = (project.get("raw") or {}).get("cost_estimate_id")
    if not ce_id:
        return redirect(url_for("project.view_project_cost_estimate", pid=pid))

    data = request.form
    categories = BudgetCategoryDAO(g.db).all()
    cost_categories = g.db.execute(
        "SELECT * FROM cost_category ORDER BY name"
    ).fetchall()
    item_dao = CostEstimateItemDAO(g.db)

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

        existing = g.db.execute(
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

    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@project_bp.route("/<int:pid>/cost-estimate/item/add", methods=["POST"])
@login_required
def add_cost_estimate_item_single(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    ce_id = (project.get("raw") or {}).get("cost_estimate_id")
    if not ce_id:
        return jsonify({"status": "error", "message": "Cost estimate missing"}), 400

    data = request.get_json() or {}
    try:
        cid = int(data.get("category_id"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Invalid category"}), 400

    name = (data.get("item_name") or "").strip()
    desc = data.get("item_description") or ""
    unit = data.get("unit") or ""
    quantity = data.get("quantity")
    unit_cost = data.get("unit_cost")
    account_number = (data.get("account_number") or "").strip() or None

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

    CostEstimateItemDAO(g.db).create(
        ce_id,
        name or "Ny post",
        desc,
        str(cid),
        unit,
        qty_val,
        cost_val,
        line_total,
    )

    # Account for new items (explicit -> project mapping -> misc -> main)
    try:
        accounts_store = AccountsStore(g.db)
        defaults = accounts_store.get_settings()
        default_acct = account_number or (
            accounts_store.get_project_account(pid)
            or defaults.get("default_misc_account")
            or defaults.get("default_main_account")
        )
        if default_acct:
            row = g.db.execute(
                "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? ORDER BY cost_estimate_item_id DESC LIMIT 1",
                (ce_id,),
            ).fetchone()
            if row:
                g.db.execute(
                    "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
                    (default_acct, row["cost_estimate_item_id"]),
                )
                g.db.commit()
    except Exception:
        pass

    return jsonify({"status": "success"})

@project_bp.route("/cost-estimate/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_cost_estimate_item(item_id):
    ce_item_dao = CostEstimateItemDAO(g.db)
    item = ce_item_dao.get(item_id)
    if not item:
        return jsonify({"status": "error", "message": "Item not found"}), 404

    ce_item_dao.delete(item_id)
    return jsonify({"status": "success", "deleted_id": item_id})


@project_bp.route("/cost-estimate/item/<int:item_id>/account", methods=["POST"])
@login_required
def update_cost_estimate_item_account(item_id: int):
    ce_item_dao = CostEstimateItemDAO(g.db)
    item = ce_item_dao.get(item_id)
    if not item:
        return jsonify({"status": "error", "message": "Item not found"}), 404

    account_number = (request.form.get("account_number") or "").strip() or None
    if account_number:
        row = g.db.execute(
            "SELECT account_number FROM account WHERE account_number=? AND is_active=1",
            (account_number,),
        ).fetchone()
        if not row:
            return jsonify({"status": "error", "message": "Account not found or inactive"}), 400

    g.db.execute(
        "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
        (account_number, item_id),
    )
    g.db.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"status": "success", "item_id": item_id, "account_number": account_number})

    # redirect back to the project cost estimate page
    pid_row = g.db.execute(
        "SELECT project_id FROM project WHERE cost_estimate_id=?",
        (item["cost_estimate_id"],),
    ).fetchone()
    pid = pid_row["project_id"] if pid_row else None
    if not pid:
        return redirect(url_for("project.list_projects"))
    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@project_bp.route("/<int:pid>/cost-estimate/cleanup", methods=["POST"])
@login_required
def cleanup_cost_estimate(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    ce_id = (project.get("raw") or {}).get("cost_estimate_id")
    if not ce_id:
        return jsonify({"status": "error", "message": "No cost estimate"}), 400
    g.db.execute("DELETE FROM cost_estimate_item WHERE cost_estimate_id=? AND COALESCE(line_total,0)=0", (ce_id,))
    g.db.commit()
    return jsonify({"status": "success"})


@project_bp.route("/<int:pid>/cost-estimate/restore", methods=["POST"])
@login_required
def restore_cost_defaults(pid):
    project = svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    ce_id = (project.get("raw") or {}).get("cost_estimate_id")
    if not ce_id:
        return jsonify({"status": "error", "message": "No cost estimate"}), 400

    categories = BudgetCategoryDAO(g.db).all()
    cost_categories = g.db.execute("SELECT * FROM cost_category").fetchall()
    # simple blueprint: one empty row per cost category linked to any budget category that has budget>0
    budget_totals_by_cat = {}
    budget_id = (project.get("raw") or {}).get("budget_id")
    if budget_id:
        rows = g.db.execute(
            "SELECT budget_category_id, SUM(line_total) AS total FROM budget_item WHERE budget_id=? GROUP BY budget_category_id",
            (budget_id,),
        ).fetchall()
        for r in rows:
            budget_totals_by_cat[r["budget_category_id"]] = r["total"] or 0

    ce_item_dao = CostEstimateItemDAO(g.db)
    default_acct = None
    try:
        accounts_store = AccountsStore(g.db)
        defaults = accounts_store.get_settings()
        default_acct = (
            accounts_store.get_project_account(pid)
            or defaults.get("default_misc_account")
            or defaults.get("default_main_account")
        )
    except Exception:
        default_acct = None
    for cc in cost_categories:
        # find matching budget category by name key
        bcat = next((c for c in categories if c["name"] == cc["budget_category_key"]), None)
        if bcat and budget_totals_by_cat.get(bcat["category_id"], 0) > 0:
            existing = g.db.execute(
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
                    row = g.db.execute(
                        "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id=? AND item_category=? ORDER BY cost_estimate_item_id DESC LIMIT 1",
                        (ce_id, str(cc["category_id"])),
                    ).fetchone()
                    if row:
                        g.db.execute(
                            "UPDATE cost_estimate_item SET account_number=? WHERE cost_estimate_item_id=?",
                            (default_acct, row["cost_estimate_item_id"]),
                        )
                        g.db.commit()
                except Exception:
                    pass

    return jsonify({"status": "success"})
