from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from flask import current_app, has_request_context, request

from invoices.services.storage import relpath_for, storage_root


_FALSE_VALUES = {"0", "false", "off", "no"}


class UploadScanBlocked(RuntimeError):
    """Raised when a file is detected as infected."""


class UploadScanFailed(RuntimeError):
    """Raised when scanning could not complete safely."""


@dataclass(frozen=True)
class ScanDecision:
    status: Literal["clean", "infected", "scan_failed"]
    reason: str | None = None
    scanner: str | None = None


def _config_value(name: str, default: Any) -> Any:
    try:
        if name in current_app.config:
            return current_app.config.get(name)
    except Exception:
        pass
    return os.getenv(name, default)


def _config_flag(name: str, default: bool) -> bool:
    raw = _config_value(name, "1" if default else "0")
    if isinstance(raw, bool):
        return raw
    return str(raw or "").strip().lower() not in _FALSE_VALUES


def _config_text(name: str, default: str = "") -> str:
    raw = _config_value(name, default)
    if raw is None:
        return default
    return str(raw)


def _route_context() -> tuple[str | None, str | None, str | None, str | None]:
    if not has_request_context():
        return None, None, None, None
    try:
        return (
            request.path,
            request.method,
            request.remote_addr,
            request.headers.get("User-Agent"),
        )
    except Exception:
        return None, None, None, None


def _log_security_event(
    *,
    logger: Any | None,
    event_type: str,
    level: str,
    actor_user_id: int | None,
    status_code: int,
    message: str,
    payload: dict[str, Any],
) -> None:
    if not logger:
        return
    route, method, ip, user_agent = _route_context()
    try:
        logger.log_event(
            event_type=event_type,
            level=level,
            actor_user_id=actor_user_id,
            request_id=None,
            route=route,
            method=method,
            status_code=status_code,
            duration_ms=None,
            ip=ip,
            user_agent=user_agent,
            message=message,
            payload=payload,
        )
    except Exception:
        return


def _quarantine_path(*, source: str) -> Path:
    root = storage_root().resolve()
    safe_source = "".join(ch if ch.isalnum() else "_" for ch in str(source or "unknown").lower()).strip("_")
    if not safe_source:
        safe_source = "unknown"
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    token = secrets.token_hex(8)
    candidate = (root / "quarantine" / "incoming" / safe_source / f"{timestamp}-{token}.pdf").resolve()
    candidate.relative_to(root)
    candidate.parent.mkdir(parents=True, exist_ok=True)
    return candidate


def _signature_scan(pdf_bytes: bytes) -> ScanDecision:
    signatures_raw = _config_text(
        "INVOICE_UPLOAD_SCAN_BLOCK_PATTERNS",
        "EICAR-STANDARD-ANTIVIRUS-TEST-FILE",
    )
    signatures = [part.strip().lower() for part in signatures_raw.split(",") if part.strip()]
    if not signatures:
        return ScanDecision(status="clean", scanner="signature")

    lowered = (pdf_bytes or b"").lower()
    for signature in signatures:
        marker = signature.encode("utf-8")
        if marker and marker in lowered:
            return ScanDecision(status="infected", reason=f"signature:{signature}", scanner="signature")
    return ScanDecision(status="clean", scanner="signature")


def _normalize_adapter_status(raw_status: str) -> str:
    status = (raw_status or "").strip().lower()
    aliases = {
        "ok": "clean",
        "pass": "clean",
        "blocked": "infected",
        "error": "scan_failed",
        "failed": "scan_failed",
    }
    return aliases.get(status, status)


def _normalize_adapter_result(result: Any) -> ScanDecision:
    if isinstance(result, bool):
        return ScanDecision(status="clean" if result else "infected", reason=None, scanner="adapter")

    if isinstance(result, str):
        status = _normalize_adapter_status(result)
        if status in {"clean", "infected", "scan_failed"}:
            return ScanDecision(status=status, scanner="adapter")
        raise ValueError("Invalid scanner adapter status")

    if isinstance(result, dict):
        status = _normalize_adapter_status(str(result.get("status") or ""))
        if status not in {"clean", "infected", "scan_failed"}:
            raise ValueError("Invalid scanner adapter status")
        reason = str(result.get("reason") or result.get("message") or "") or None
        scanner = str(result.get("scanner") or result.get("engine") or "adapter")
        return ScanDecision(status=status, reason=reason, scanner=scanner)

    raise ValueError("Invalid scanner adapter response")


def _run_scan_adapter(
    *,
    pdf_bytes: bytes,
    source: str,
    original_filename: str | None,
    quarantine_path: Path,
) -> ScanDecision:
    adapter = _config_value("INVOICE_UPLOAD_SCAN_ADAPTER", None)
    if not callable(adapter):
        return _signature_scan(pdf_bytes)

    try:
        result = adapter(
            pdf_bytes=pdf_bytes,
            source=source,
            original_filename=original_filename,
            quarantine_path=str(quarantine_path),
        )
    except Exception as exc:
        reason = str(exc).strip() or exc.__class__.__name__
        return ScanDecision(status="scan_failed", reason=reason, scanner="adapter")

    try:
        return _normalize_adapter_result(result)
    except Exception as exc:
        reason = str(exc).strip() or "adapter_response_invalid"
        return ScanDecision(status="scan_failed", reason=reason, scanner="adapter")


def quarantine_and_scan_incoming_pdf(
    pdf_bytes: bytes,
    *,
    source: str,
    original_filename: str | None,
    actor_user_id: int | None,
    logger: Any | None = None,
) -> Path | None:
    """
    Scan incoming PDF payloads using a quarantine-first flow.

    Returns quarantine path for clean files, None if scanning is disabled.
    Raises UploadScanBlocked / UploadScanFailed for non-clean outcomes.
    """

    if not _config_flag("INVOICE_UPLOAD_SCAN_ENABLED", True):
        return None

    quarantine_path = _quarantine_path(source=source)
    quarantine_path.write_bytes(pdf_bytes)
    decision = _run_scan_adapter(
        pdf_bytes=pdf_bytes,
        source=source,
        original_filename=original_filename,
        quarantine_path=quarantine_path,
    )

    quarantine_relpath = relpath_for(quarantine_path)
    payload = {
        "source": source,
        "filename": original_filename,
        "scanner": decision.scanner,
        "reason": decision.reason,
        "quarantine_relpath": quarantine_relpath,
    }

    if decision.status == "clean":
        return quarantine_path
    if decision.status == "infected":
        _log_security_event(
            logger=logger,
            event_type="security.upload_blocked",
            level="warning",
            actor_user_id=actor_user_id,
            status_code=400,
            message="incoming_upload_blocked_by_scanner",
            payload=payload,
        )
        raise UploadScanBlocked("Upload blocked by malware scanner")

    _log_security_event(
        logger=logger,
        event_type="security.upload_scan_failed",
        level="error",
        actor_user_id=actor_user_id,
        status_code=503,
        message="incoming_upload_scan_failed",
        payload=payload,
    )
    raise UploadScanFailed("Upload scan failed")


def discard_quarantine_file(path: Path | None) -> None:
    if path is None:
        return
    try:
        quarantine_root = (storage_root().resolve() / "quarantine").resolve()
        resolved = path.resolve()
        resolved.relative_to(quarantine_root)
    except Exception:
        return

    try:
        if resolved.exists():
            resolved.unlink()
    except Exception:
        return
