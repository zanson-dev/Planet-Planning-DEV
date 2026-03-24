from __future__ import annotations

from flask import jsonify, redirect, render_template, request, session, url_for

from utils.csrf import validate_csrf
from views.projects import project_views as base


def _ensure_scope_for_diary_entry(diary_id: int, *, gate: str) -> None:
    pid = base._project_id_for_diary_entry(diary_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate=gate)


@base.project_bp.route("/<int:pid>/diary")
@base.login_required
def view_project_diary(pid):
    base._ensure_project_scope(pid, gate="projects.diary.view")
    bundle = base._query_service().get_project_diary_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_diary.html",
        project=bundle["project"],
        diary_entries=bundle["diary_entries"],
    )


@base.project_bp.route("/<int:pid>/diary", methods=["GET", "POST"])
@base.login_required
def project_diary(pid):
    base._ensure_project_scope(pid, gate="projects.diary.entries")
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        entries = base.svc().get_diary_entries(pid)
        return jsonify({"entries": entries})

    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().create_project_diary_entry(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/diary/<int:diary_id>", methods=["PUT", "DELETE"])
@base.login_required
def diary_entry_detail(diary_id):
    _ensure_scope_for_diary_entry(
        diary_id,
        gate=("projects.diary.entry.delete" if request.method == "DELETE" else "projects.diary.entry.update"),
    )
    if not validate_csrf():
        return base._csrf_json_error()
    if request.method == "DELETE":
        payload, status_code = base._mutation_service().delete_diary_entry(diary_id)
        return jsonify(payload), status_code

    payload, status_code = base._mutation_service().update_diary_entry(diary_id, request.get_json() or {})
    return jsonify(payload), status_code
