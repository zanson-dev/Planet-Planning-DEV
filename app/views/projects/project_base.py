from flask import Blueprint, current_app, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import uuid
from datetime import datetime, timedelta

from dao.generated_daos import IssuesDAO
from database.lifecycle import open_db
from invoices.models.accounting import AccountsStore
from scaffold.permissions import user_roles
from services.project_mutation_service import ProjectMutationService
from services.project_query_service import ProjectQueryService
from services.project_service import ProjectService
from utils.auth import login_required
from utils.csrf import validate_csrf
from utils.decorators import log_role_denied, log_scope_denied
from views.projects.project_scope_helpers import (
    _can_access_project,
    _ensure_admin_or_manager,
    _ensure_economy_viewer,
    _ensure_project_scope,
    _project_approver_user_ids,
    _project_id_for_cost_estimate_item,
    _project_id_for_diary_entry,
    _project_id_for_diary_image,
    _project_id_for_outgoing_invoice,
    _project_id_for_task,
    _project_id_for_time_entry,
    _project_owner_user_id,
)
from views.projects.project_service_helpers import (
    _app_logger,
    _csrf_json_error,
    _mutation_service,
    _query_service,
    _user_id,
    svc,
)

try:
    from logging_system.services.audit_service import safe_log_mutation
except Exception:  # pragma: no cover
    safe_log_mutation = None  # type: ignore[assignment]


project_bp = Blueprint("project", __name__, url_prefix="/projects/active")
time_bp = Blueprint("time", __name__, url_prefix="")


__all__ = [
    "AccountsStore",
    "Blueprint",
    "IssuesDAO",
    "Path",
    "ProjectMutationService",
    "ProjectQueryService",
    "ProjectService",
    "_app_logger",
    "_can_access_project",
    "_csrf_json_error",
    "_ensure_admin_or_manager",
    "_ensure_economy_viewer",
    "_ensure_project_scope",
    "_mutation_service",
    "_project_approver_user_ids",
    "_project_id_for_cost_estimate_item",
    "_project_id_for_diary_entry",
    "_project_id_for_diary_image",
    "_project_id_for_outgoing_invoice",
    "_project_id_for_task",
    "_project_id_for_time_entry",
    "_project_owner_user_id",
    "_query_service",
    "_user_id",
    "current_app",
    "datetime",
    "g",
    "jsonify",
    "login_required",
    "log_role_denied",
    "log_scope_denied",
    "open_db",
    "os",
    "project_bp",
    "redirect",
    "render_template",
    "request",
    "safe_log_mutation",
    "secure_filename",
    "session",
    "svc",
    "time_bp",
    "timedelta",
    "url_for",
    "user_roles",
    "uuid",
    "validate_csrf",
]
