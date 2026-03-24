from __future__ import annotations

from flask import jsonify, redirect, render_template, request, url_for

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/issues", methods=["GET"])
@base.login_required
def view_project_issues(pid):
    base._ensure_project_scope(pid, gate="projects.issues.view")
    bundle = base._query_service().get_project_issues(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template("views/project_issues.html", project=bundle["project"], issues=bundle["issues"])


@base.project_bp.route("/<int:pid>/issues/data", methods=["GET"])
@base.login_required
def project_issues_data(pid):
    base._ensure_project_scope(
        pid,
        gate="projects.issues.view_data",
    )
    issues_payload = base._query_service().get_project_issues_payload(pid)
    if issues_payload is None:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    return jsonify({"issues": issues_payload})


@base.project_bp.route("/<int:pid>/deviations", methods=["GET"])
@base.login_required
def view_project_deviations(pid):
    base._ensure_project_scope(pid, gate="projects.deviations.view")
    bundle = base._query_service().get_project_deviations(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template("views/project_deviations.html", project=bundle["project"], deviations=bundle["deviations"])


@base.project_bp.route("/<int:pid>/deviations/data", methods=["GET"])
@base.login_required
def project_deviations_data(pid):
    base._ensure_project_scope(
        pid,
        gate="projects.deviations.view_data",
    )
    deviations_payload = base._query_service().get_project_deviations_payload(pid)
    if deviations_payload is None:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    return jsonify({"deviations": deviations_payload})


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["GET"])
@base.login_required
def view_deviation_detail(pid, deviation_id):
    base._ensure_project_scope(pid, gate="projects.deviation.view")
    bundle = base._query_service().get_deviation_detail_bundle(pid, deviation_id)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    if not bundle["deviation"]:
        return redirect(url_for("project.view_project_deviations", pid=pid))

    return render_template(
        "views/project_deviation_detail.html",
        project=bundle["project"],
        deviation=bundle["deviation"],
        notes=bundle["notes"],
        time_entries=bundle["time_entries"],
    )
