from __future__ import annotations

from io import BytesIO

from flask import jsonify, redirect, render_template, request, send_file, session, url_for

from utils.csrf import validate_csrf
from views.projects import project_views as base


def _csrf_json_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


@base.project_bp.route("/<int:pid>/schedule/tasks", methods=["GET", "POST"])
@base.login_required
def project_schedule_tasks(pid):
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        tasks = base.svc().get_tasks(pid)
        summary = base.svc().get_project_summary(pid)
        return jsonify({"tasks": tasks, "summary": summary})

    base._ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    data = request.get_json() or {}
    try:
        payload, status_code = base._mutation_service().create_schedule_task(pid, data)
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify(payload), status_code


@base.project_bp.route("/schedule/tasks/<int:task_id>", methods=["PUT", "DELETE"])
@base.login_required
def project_schedule_task_detail(task_id):
    base._ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    if request.method == "DELETE":
        try:
            return jsonify(base._mutation_service().delete_schedule_task(task_id))
        except LookupError:
            return jsonify({"status": "error", "message": "Task not found"}), 404

    data = request.get_json() or {}
    try:
        payload = base._mutation_service().update_schedule_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify(payload)


@base.project_bp.route("/schedule/tasks/<int:task_id>/dates", methods=["POST"])
@base.login_required
def project_schedule_task_dates(task_id):
    base._ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    data = request.get_json() or {}
    try:
        task = base.svc().update_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify({"status": "success", "task": task})


@base.project_bp.route("/<int:pid>/schedule/reorder", methods=["POST"])
@base.login_required
def project_schedule_reorder(pid):
    base._ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    data = request.get_json() or {}
    order = data.get("order") or []
    try:
        return jsonify(base._mutation_service().reorder_schedule_tasks(pid, order))
    except Exception as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


@base.project_bp.route("/<int:pid>/logbook")
@base.login_required
def view_project_logbook(pid):
    return redirect(url_for("project.view_project_time", pid=pid))


@base.project_bp.route("/<int:pid>/time")
@base.time_bp.route("/time", methods=["GET"])
@base.login_required
def view_project_time(pid=None):
    if pid is None:
        projects = base.svc().get_all_projects()
        time_entries = base.svc().get_time_entries_all()
        return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)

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
    )


@base.project_bp.route("/<int:pid>/diary")
@base.login_required
def view_project_diary(pid):
    bundle = base._query_service().get_project_diary_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_diary.html",
        project=bundle["project"],
        diary_entries=bundle["diary_entries"],
    )


@base.project_bp.route("/<int:pid>/time-entries", methods=["GET", "POST"])
@base.login_required
def project_time_entries(pid):
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        entries = base.svc().get_time_entries(pid)
        return jsonify({"entries": entries})

    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().create_project_time_entry(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@base.time_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@base.login_required
def time_entry_detail(entry_id):
    if not validate_csrf():
        return _csrf_json_error()
    if request.method == "DELETE":
        payload, status_code = base._mutation_service().delete_time_entry(entry_id)
        return jsonify(payload), status_code

    payload, status_code = base._mutation_service().update_time_entry(entry_id, request.get_json() or {})
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/diary", methods=["GET", "POST"])
@base.login_required
def project_diary(pid):
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        entries = base.svc().get_diary_entries(pid)
        return jsonify({"entries": entries})

    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().create_project_diary_entry(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/diary/<int:diary_id>", methods=["PUT", "DELETE"])
@base.login_required
def diary_entry_detail(diary_id):
    if not validate_csrf():
        return _csrf_json_error()
    if request.method == "DELETE":
        payload, status_code = base._mutation_service().delete_diary_entry(diary_id)
        return jsonify(payload), status_code

    payload, status_code = base._mutation_service().update_diary_entry(diary_id, request.get_json() or {})
    return jsonify(payload), status_code


@base.project_bp.route("/diary/<int:diary_id>/images", methods=["POST"])
@base.login_required
def diary_entry_images(diary_id):
    if not validate_csrf():
        return _csrf_json_error()
    entry = base.svc().get_diary_entry(diary_id)
    if not entry:
        return jsonify({"status": "error", "message": "Diary entry not found"}), 404

    files = request.files.getlist("images")
    if not files:
        return jsonify({"status": "error", "message": "No files provided"}), 400

    base.svc().add_diary_images(diary_id, files)
    updated = base.svc().get_diary_entry(diary_id)
    return jsonify({"status": "success", "entry": updated})


@base.project_bp.route("/diary/image/<int:image_id>", methods=["GET"])
@base.login_required
def diary_image_stream(image_id):
    row = base.svc().project_diary_image_dao.get(image_id)
    if not row:
        return jsonify({"status": "error", "message": "Image not found"}), 404
    data = row["image_data"]
    if data is None:
        return jsonify({"status": "error", "message": "No image data"}), 404
    content_type = row["content_type"] or "image/jpeg"
    return send_file(BytesIO(data), mimetype=content_type)


@base.project_bp.route("/diary/image/<int:image_id>", methods=["DELETE"])
@base.login_required
def diary_image_delete(image_id):
    if not validate_csrf():
        return _csrf_json_error()
    try:
        base.svc().delete_diary_image(image_id)
    except LookupError:
        return jsonify({"status": "error", "message": "Image not found"}), 404
    return jsonify({"status": "success", "deleted_id": image_id})


@base.project_bp.route("/time", methods=["GET"])
@base.login_required
def view_time_entries():
    projects = base.svc().get_all_projects()
    time_entries = base.svc().get_time_entries_all()
    return render_template("views/time_entries.html", projects=projects, time_entries=time_entries)


@base.project_bp.route("/time-entries", methods=["GET", "POST"])
@base.time_bp.route("/time-entries", methods=["GET", "POST"])
@base.login_required
def time_entries_global():
    if request.method == "GET":
        project_id = request.args.get("project_id")
        if project_id:
            try:
                pid = int(project_id)
            except (TypeError, ValueError):
                return jsonify({"status": "error", "message": "Invalid project id"}), 400
            entries = base.svc().get_time_entries(pid)
        else:
            entries = base.svc().get_time_entries_all()
        return jsonify({"entries": entries})

    data = request.get_json() or {}
    if not validate_csrf():
        return _csrf_json_error()
    try:
        pid = int(data.get("project_id"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Project is required"}), 400
    try:
        entry = base.svc().create_time_entry(pid, data, session.get("user"))
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify({"status": "success", "entry": entry}), 201


@base.time_bp.route("/time/overview", methods=["GET"])
@base.login_required
def time_overview():
    time_entries = base.svc().get_time_entries_all()
    return render_template("views/time_overview.html", time_entries=time_entries)


@base.project_bp.route("/<int:pid>/issues", methods=["GET"])
@base.login_required
def view_project_issues(pid):
    bundle = base._query_service().get_project_issues(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template("views/project_issues.html", project=bundle["project"], issues=bundle["issues"])


@base.project_bp.route("/<int:pid>/issues/data", methods=["GET", "POST"])
@base.login_required
def project_issues_data(pid):
    issues_payload = base._query_service().get_project_issues_payload(pid)
    if issues_payload is None:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        return jsonify({"issues": issues_payload})

    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().create_issue(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/issues/<int:issue_id>", methods=["DELETE"])
@base.login_required
def delete_issue(pid, issue_id):
    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().delete_issue(pid, issue_id)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviation/toggle", methods=["POST"])
@base.login_required
def toggle_deviation(pid):
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
    payload, status_code = base._mutation_service().toggle_deviation(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations", methods=["GET"])
@base.login_required
def view_project_deviations(pid):
    bundle = base._query_service().get_project_deviations(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template("views/project_deviations.html", project=bundle["project"], deviations=bundle["deviations"])


@base.project_bp.route("/<int:pid>/deviations/data", methods=["GET", "POST"])
@base.login_required
def project_deviations_data(pid):
    deviations_payload = base._query_service().get_project_deviations_payload(pid)
    if deviations_payload is None:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    if request.method == "GET":
        return jsonify({"deviations": deviations_payload})

    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().create_deviation(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["DELETE"])
@base.login_required
def delete_deviation(pid, deviation_id):
    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().delete_deviation(pid, deviation_id)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["GET"])
@base.login_required
def view_deviation_detail(pid, deviation_id):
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


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes", methods=["POST"])
@base.login_required
def create_deviation_note(pid, deviation_id):
    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().create_deviation_note(
        pid,
        deviation_id,
        request.get_json() or {},
        session.get("user"),
    )
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes/<int:note_id>", methods=["DELETE"])
@base.login_required
def delete_deviation_note(pid, deviation_id, note_id):
    if not validate_csrf():
        return _csrf_json_error()
    payload, status_code = base._mutation_service().delete_deviation_note(deviation_id, note_id)
    return jsonify(payload), status_code
