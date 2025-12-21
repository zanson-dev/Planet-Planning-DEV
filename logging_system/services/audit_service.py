from __future__ import annotations

from typing import Any

from flask import request


def _get_request_id() -> str | None:
    return getattr(request, "request_id", None) or request.headers.get("X-Request-Id")


def _ip() -> str | None:
    try:
        return request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr
    except Exception:
        return None


def _ua() -> str | None:
    try:
        return request.headers.get("User-Agent")
    except Exception:
        return None


def safe_log_invoice_event(
    *,
    logger,
    invoice_kind: str,
    invoice_id: int,
    action: str,
    actor_user_id: int | None,
    actor_role: str | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    meta: dict[str, Any] | None = None,
):
    try:
        logger.log_audit(
            action=action,
            actor_user_id=actor_user_id,
            actor_role=actor_role,
            request_id=_get_request_id(),
            entity_type=f"invoice:{invoice_kind}",
            entity_id=str(invoice_id),
            route=request.path,
            method=request.method,
            ip=_ip(),
            user_agent=_ua(),
            before=before,
            after=after,
            meta=meta,
        )
    except Exception:
        return


def safe_log_mutation(
    *,
    logger,
    entity_type: str,
    entity_id: str | int | None,
    action: str,
    actor_user_id: int | None,
    actor_role: str | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    diff: dict[str, Any] | None = None,
    meta: dict[str, Any] | None = None,
):
    try:
        logger.log_audit(
            action=action,
            actor_user_id=actor_user_id,
            actor_role=actor_role,
            request_id=_get_request_id(),
            entity_type=str(entity_type),
            entity_id=str(entity_id) if entity_id is not None else None,
            route=request.path,
            method=request.method,
            ip=_ip(),
            user_agent=_ua(),
            before=before,
            after=after,
            diff=diff,
            meta=meta,
        )
    except Exception:
        return

