from __future__ import annotations

from io import BytesIO

from flask import Response, current_app, jsonify, request, send_file, session

from utils.csrf import validate_csrf
from utils.request_throttle import consume_request_throttle
from views.projects import project_views as base


def _check_project_request_throttle(bucket: str) -> Response | None:
    user = session.get("user") or {}
    actor = str((user or {}).get("username") or base._user_id() or "anonymous")
    outcome = consume_request_throttle(
        current_app,
        bucket=bucket,
        actor=actor,
        remote_addr=request.remote_addr,
        max_attempts=int(current_app.config.get("REQUEST_THROTTLE_MAX_ATTEMPTS") or 10),
        window_seconds=int(current_app.config.get("REQUEST_THROTTLE_WINDOW_SECONDS") or 60),
        lockout_seconds=int(current_app.config.get("REQUEST_THROTTLE_LOCKOUT_SECONDS") or 120),
    )
    if outcome["allowed"]:
        return None
    logger = base._app_logger()
    if logger:
        logger.log_event(
            event_type="security.request_throttled",
            level="warning",
            actor_user_id=base._user_id(),
            request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            route=request.path,
            method=request.method,
            status_code=429,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message="rate_limit_exceeded",
            payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
        )
    return Response("rate limit exceeded", status=429, headers={"Retry-After": str(outcome["retry_after"])})


def _ensure_scope_for_diary_entry(diary_id: int, *, gate: str) -> None:
    pid = base._project_id_for_diary_entry(diary_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate=gate)


def _ensure_scope_for_diary_image(image_id: int, *, gate: str) -> None:
    pid = base._project_id_for_diary_image(image_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate=gate)


@base.project_bp.route("/diary/<int:diary_id>/images", methods=["POST"])
@base.login_required
def diary_entry_images(diary_id):
    _ensure_scope_for_diary_entry(diary_id, gate="projects.diary.images.create")
    if not validate_csrf():
        return base._csrf_json_error()
    throttled = _check_project_request_throttle("projects.diary.image_upload")
    if throttled is not None:
        return throttled
    entry = base.svc().get_diary_entry(diary_id)
    if not entry:
        return jsonify({"status": "error", "message": "Diary entry not found"}), 404

    files = request.files.getlist("images")
    try:
        base.svc().add_diary_images(
            diary_id,
            files,
            max_files=int(current_app.config.get("PROJECT_DIARY_IMAGE_MAX_FILES") or 5),
            max_bytes=int(current_app.config.get("PROJECT_DIARY_IMAGE_MAX_BYTES") or (5 * 1024 * 1024)),
            allowed_content_types=current_app.config.get("PROJECT_DIARY_IMAGE_ALLOWED_TYPES"),
        )
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    updated = base.svc().get_diary_entry(diary_id)
    return jsonify({"status": "success", "entry": updated})


@base.project_bp.route("/diary/image/<int:image_id>", methods=["GET"])
@base.login_required
def diary_image_stream(image_id):
    _ensure_scope_for_diary_image(image_id, gate="projects.diary.image.view")
    throttled = _check_project_request_throttle("projects.diary.image")
    if throttled is not None:
        return throttled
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
    _ensure_scope_for_diary_image(image_id, gate="projects.diary.image.delete")
    if not validate_csrf():
        return base._csrf_json_error()
    try:
        base.svc().delete_diary_image(image_id)
    except LookupError:
        return jsonify({"status": "error", "message": "Image not found"}), 404
    return jsonify({"status": "success", "deleted_id": image_id})
