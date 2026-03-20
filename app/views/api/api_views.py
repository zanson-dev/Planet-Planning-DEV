from flask import Blueprint, request, jsonify, g, abort
from scaffold.permissions import user_roles
from services.task_api_mutation_service import TaskApiMutationService
from services.task_api_query_service import TaskApiQueryService
from services.task_service import Task_Service
from utils.auth import login_required
from utils.csrf import validate_csrf

task_bp = Blueprint("task", __name__, url_prefix="/task")

def svc():
    return Task_Service(g.db)


def _query_service():
    return TaskApiQueryService(g.db)


def _mutation_service():
    return TaskApiMutationService(g.db, task_service_cls=Task_Service)


def _ensure_admin_or_manager():
    roles = user_roles()
    if "ADMIN" not in roles and "MANAGER" not in roles:
        abort(403)


def _csrf_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


@task_bp.route("/", methods=["GET", "POST"])
@login_required
def gantt_task():
    if request.method == "GET":
        return jsonify(_query_service().list_projects())

    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_error()
    data = request.get_json() or {}
    result = _mutation_service().create_project(data)
    if result["status"] != "success":
        return jsonify({"error": result["message"]}), result["status_code"]
    return jsonify(result["project"]), result["status_code"]


@task_bp.route("/gantt_task/<int:pid>", methods=["GET", "PUT", "DELETE"])
@login_required
def project_detail(pid):
    row = g.db.execute("SELECT * FROM gantt_task WHERE task_id=?", (pid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404

    if request.method == "GET":
        return jsonify(_query_service().get_project(pid))

    if request.method == "DELETE":
        _ensure_admin_or_manager()
        if not validate_csrf():
            return _csrf_error()
        return jsonify(_mutation_service().archive_project(pid))

    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_error()
    data = request.get_json() or {}
    result = _mutation_service().update_project(pid, row, data)
    if result["status"] != "success":
        return jsonify({"error": result["message"]}), result["status_code"]
    return jsonify(result["project"])


@task_bp.route("/gantt_task/<int:pid>/tasks", methods=["GET", "POST"])
@login_required
def project_tasks(pid):
    project = g.db.execute("SELECT * FROM gantt_task WHERE task_id=?", (pid,)).fetchone()
    if not project:
        return jsonify({"error": "project not found"}), 404

    if request.method == "GET":
        return jsonify(_query_service().list_project_tasks(pid))

    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_error()
    data = request.get_json() or {}
    result = _mutation_service().create_project_task(pid, data)
    if result["status"] != "success":
        return jsonify({"error": result["message"]}), result["status_code"]
    return jsonify(result["task"]), result["status_code"]


@task_bp.route("/gantt_tasks/<int:tid>", methods=["GET", "PUT", "DELETE"])
@login_required
def task_detail(tid):
    row = g.db.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404

    if request.method == "GET":
        return jsonify(_query_service().get_task(tid))

    if request.method == "DELETE":
        _ensure_admin_or_manager()
        if not validate_csrf():
            return _csrf_error()
        return jsonify(_mutation_service().delete_task(tid))

    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_error()
    data = request.get_json() or {}
    result = _mutation_service().update_task(tid, row, data)
    if result["status"] != "success":
        return jsonify({"error": result["message"]}), result["status_code"]
    return jsonify(result["task"])


@task_bp.route("/reorder/<int:taskId>", methods=["PUT"])
@login_required
def sortTaskList():
    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_error()
    result = _mutation_service().sort_task_list(request.get_json())
    if result["status"] != "success":
        return jsonify({"status": "error", "message": result["message"]}), result.get("status_code", 400)
    return jsonify(result)
