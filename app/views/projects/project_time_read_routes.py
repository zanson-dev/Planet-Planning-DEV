from __future__ import annotations

from flask import jsonify, redirect, render_template, request, url_for

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/logbook")
@base.login_required
def view_project_logbook(pid):
    base._ensure_project_scope(pid, gate="projects.logbook.view")
    return redirect(url_for("project.view_project_time", pid=pid))


@base.project_bp.route("/<int:pid>/time")
@base.time_bp.route("/time", methods=["GET"])
@base.login_required
def view_project_time(pid=None):
    if pid is None:
        projects = base.svc().get_all_projects()
        time_entries = base.svc().get_time_entries_all()
        return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)

    base._ensure_project_scope(pid, gate="projects.time.view")
    bundle = base._query_service().get_project_time_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))

    return render_template(
        "views/project_time.html",
        project=bundle["project"],
        time_entries=bundle["time_entries"],
        users=bundle["users"],
        tasks=bundle["tasks"],
        deviations=bundle["deviations"],
        mobile_handoff=bundle["mobile_handoff"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/time-entries", methods=["GET"])
@base.login_required
def project_time_entries(pid):
    base._ensure_project_scope(pid, gate="projects.time.entries")
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    entries = base.svc().get_time_entries(pid)
    return jsonify({"entries": entries})


@base.project_bp.route("/time", methods=["GET"])
@base.login_required
def view_time_entries():
    projects = base.svc().get_all_projects()
    time_entries = base.svc().get_time_entries_all()
    return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)


@base.project_bp.route("/time-entries", methods=["GET"])
@base.time_bp.route("/time-entries", methods=["GET"])
@base.login_required
def time_entries_global():
    project_id = request.args.get("project_id")
    if project_id:
        try:
            pid = int(project_id)
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "Invalid project id"}), 400
        base._ensure_project_scope(pid, gate="projects.time.entries.global_view")
        entries = base.svc().get_time_entries(pid)
    else:
        entries = base.svc().get_time_entries_all()
    return jsonify({"entries": entries})


@base.time_bp.route("/time/overview", methods=["GET"])
@base.login_required
def time_overview():
    time_entries = base.svc().get_time_entries_all()
    return render_template("views/time_overview.html", time_entries=time_entries)
