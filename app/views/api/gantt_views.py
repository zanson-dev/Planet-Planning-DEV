"""Gantt API endpoints for the new Microsoft-style Gantt interface."""

from flask import Blueprint, jsonify, request, g
from utils.auth import login_required
from utils.csrf import validate_csrf
from services.gantt_service import GanttService
from views.projects import project_views as project_base


gantt_api_bp = Blueprint("gantt_api", __name__, url_prefix="/api/gantt")


def svc() -> GanttService:
    return GanttService(g.db)


def _success(data=None, status=200):
    return jsonify({"success": True, "data": data}), status


def _error(message, status=400):
    return jsonify({"success": False, "errors": [message]}), status


@gantt_api_bp.get("/project/<int:project_id>/tasks")
@login_required
def get_project_tasks(project_id: int):
    project_base._ensure_project_scope(project_id, gate="projects.gantt.tasks.view")
    service = svc()
    if not service.project_exists(project_id):
        return _error("Projektet hittades inte", 404)
    tasks = service.get_gantt_tasks(project_id)
    summary = service.get_summary(project_id)
    return _success({"project_id": project_id, "tasks": tasks, "summary": summary})


@gantt_api_bp.post("/project/<int:project_id>/tasks")
@login_required
def create_project_task(project_id: int):
    project_base._ensure_project_scope(project_id, gate="projects.gantt.tasks.create")
    if not validate_csrf():
        return _error("invalid csrf token", 400)
    service = svc()
    if not service.project_exists(project_id):
        return _error("Projektet hittades inte", 404)
    payload = request.get_json(silent=True) or {}
    try:
        task = service.create_gantt_task(project_id, payload)
    except ValueError as exc:
        return _error(str(exc), 400)
    summary = service.get_summary(project_id)
    return _success({"task": task, "summary": summary}, 201)


@gantt_api_bp.put("/task/<int:task_id>")
@login_required
def update_task(task_id: int):
    if not validate_csrf():
        return _error("invalid csrf token", 400)
    service = svc()
    existing = service.get_task(task_id)
    if not existing:
        return _error("Aktivitet hittades inte", 404)
    project_base._ensure_project_scope(existing["project_id"], gate="projects.gantt.task.update")

    payload = request.get_json(silent=True) or {}
    try:
        task = service.update_gantt_task(task_id, payload)
    except ValueError as exc:
        return _error(str(exc), 400)
    except RuntimeError as exc:
        return _error(str(exc), 409)
    summary = service.get_summary(task["project_id"])
    return _success({"task": task, "summary": summary})


@gantt_api_bp.delete("/task/<int:task_id>")
@login_required
def delete_task(task_id: int):
    if not validate_csrf():
        return _error("invalid csrf token", 400)
    service = svc()
    existing = service.get_task(task_id)
    if not existing:
        return _error("Aktivitet hittades inte", 404)
    project_base._ensure_project_scope(existing["project_id"], gate="projects.gantt.task.delete")
    service.delete_gantt_task(task_id)
    summary = service.get_summary(existing["project_id"])
    return _success({"deleted_id": task_id, "summary": summary})


@gantt_api_bp.post("/project/<int:project_id>/reorder")
@login_required
def reorder_tasks(project_id: int):
    project_base._ensure_project_scope(project_id, gate="projects.gantt.tasks.reorder")
    if not validate_csrf():
        return _error("invalid csrf token", 400)
    service = svc()
    if not service.project_exists(project_id):
        return _error("Projektet hittades inte", 404)
    payload = request.get_json(silent=True) or {}
    order = payload.get("order") or []
    try:
        final_order = service.reorder_gantt_tasks(project_id, order)
    except ValueError as exc:
        return _error(str(exc), 400)
    tasks = service.get_gantt_tasks(project_id)
    summary = service.get_summary(project_id)
    return _success({"order": final_order, "tasks": tasks, "summary": summary})


@gantt_api_bp.put("/task/<int:task_id>/predecessors")
@login_required
def update_predecessors(task_id: int):
    if not validate_csrf():
        return _error("invalid csrf token", 400)
    service = svc()
    existing = service.get_task(task_id)
    if not existing:
        return _error("Aktivitet hittades inte", 404)
    project_base._ensure_project_scope(existing["project_id"], gate="projects.gantt.task.predecessors")

    payload = request.get_json(silent=True) or {}
    predecessors = payload.get("predecessors") or []
    try:
        task = service.update_predecessors(task_id, service.parse_predecessors(predecessors))
    except Exception:
        return _error("Kunde inte uppdatera beroenden", 400)
    summary = service.get_summary(task["project_id"])
    return _success({"task": task, "summary": summary})
