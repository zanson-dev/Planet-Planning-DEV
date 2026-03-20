from __future__ import annotations

import json
import os
import queue
import sqlite3
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from flask import g

from ..models.audit_log import AuditLogStore
from ..models.event_log import EventLogStore
from .sanitizer import sanitize, stable_hash


Level = Literal["debug", "info", "warning", "error"]


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _cutoff_iso(*, retention_days: int) -> str:
    dt = datetime.now(timezone.utc) - timedelta(days=max(1, int(retention_days or 180)))
    return dt.replace(microsecond=0).isoformat()


@dataclass(frozen=True)
class _EventItem:
    kind: Literal["event", "audit", "retention"]
    payload: dict[str, Any]


class AppLogger:
    """
    Non-blocking logger that can persist logs to DB and/or file.
    """

    def __init__(
        self,
        *,
        mode: str,
        enabled: bool,
        db_enabled: bool,
        file_enabled: bool,
        file_dir: str,
        async_enabled: bool,
        queue_maxsize: int,
        retention_days: int,
        hash_ip: bool,
        hash_ua: bool,
        hash_salt: str,
        db_path: str | None = None,
    ):
        self.mode = (mode or "dev").strip().lower()
        self.enabled = bool(enabled)
        self.db_enabled = bool(db_enabled)
        self.file_enabled = bool(file_enabled)
        self.file_dir = file_dir
        self.async_enabled = bool(async_enabled)
        self.retention_days = int(retention_days or 180)
        self.hash_ip = bool(hash_ip)
        self.hash_ua = bool(hash_ua)
        self.hash_salt = hash_salt or "dev"
        self.db_path = db_path

        self._q: queue.Queue[_EventItem] = queue.Queue(maxsize=max(100, int(queue_maxsize or 2000)))
        self._dropped = 0
        self._worker: threading.Thread | None = None
        self._stop = threading.Event()
        self._worker_db: sqlite3.Connection | None = None

        if self.enabled and self.async_enabled:
            self._start_worker()

    @classmethod
    def from_flask_app(cls, app) -> "AppLogger":
        return cls(
            mode=app.config.get("LOGGING_MODE", "dev"),
            enabled=app.config.get("LOGGING_ENABLED", True),
            db_enabled=app.config.get("LOG_DB_ENABLED", True),
            file_enabled=app.config.get("LOG_FILE_ENABLED", False),
            file_dir=app.config.get("LOG_FILE_DIR"),
            async_enabled=app.config.get("LOG_ASYNC", True),
            queue_maxsize=app.config.get("LOG_QUEUE_MAXSIZE", 2000),
            retention_days=app.config.get("LOG_RETENTION_DAYS", 180),
            hash_ip=app.config.get("LOG_HASH_IP", False),
            hash_ua=app.config.get("LOG_HASH_UA", False),
            hash_salt=app.config.get("LOG_HASH_SALT", "dev"),
            db_path=app.config.get("LOG_DB_FILE") or app.config.get("DB_FILE"),
        )

    def _start_worker(self):
        if self._worker and self._worker.is_alive():
            return
        self._worker = threading.Thread(target=self._run, name="AppLoggerWorker", daemon=True)
        self._worker.start()

    def _enqueue(self, item: _EventItem):
        if not self.enabled:
            return
        try:
            if self.async_enabled:
                self._q.put_nowait(item)
            else:
                self._process_item(item)
        except queue.Full:
            self._dropped += 1
        except Exception:
            return

    def dropped_count(self) -> int:
        return int(self._dropped)

    def _run(self):
        last_retention = 0.0
        while not self._stop.is_set():
            try:
                item = self._q.get(timeout=0.5)
            except queue.Empty:
                item = None
            if item is not None:
                try:
                    self._process_item(item)
                except Exception:
                    pass
            now = time.time()
            if (now - last_retention) > 6 * 3600:
                last_retention = now
                try:
                    self._process_item(_EventItem(kind="retention", payload={}))
                except Exception:
                    pass

    def _hash(self, value: str | None) -> str | None:
        if not value:
            return None
        return stable_hash(value, salt=self.hash_salt)

    def _maybe_hash_ip(self, ip: str | None) -> str | None:
        if not ip:
            return None
        return self._hash(ip) if self.hash_ip else ip

    def _maybe_hash_ua(self, ua: str | None) -> str | None:
        if not ua:
            return None
        return self._hash(ua) if self.hash_ua else ua

    def _write_file(self, *, filename: str, record: dict[str, Any]):
        if not self.file_enabled:
            return
        try:
            os.makedirs(self.file_dir, exist_ok=True)
            p = os.path.join(self.file_dir, filename)
            with open(p, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception:
            return

    def _get_db(self) -> sqlite3.Connection | None:
        try:
            db = getattr(g, "db", None)
        except Exception:
            db = None
        if db is not None:
            return db
        if not self.db_path:
            return None
        if self._worker_db is None:
            try:
                self._worker_db = sqlite3.connect(self.db_path, check_same_thread=False, timeout=1.0)
                self._worker_db.row_factory = sqlite3.Row
                try:
                    self._worker_db.execute("PRAGMA busy_timeout = 1000")
                except Exception:
                    pass
            except Exception:
                self._worker_db = None
        return self._worker_db

    def _process_item(self, item: _EventItem):
        db = self._get_db()

        if item.kind == "retention":
            if db is None or not self.db_enabled:
                return
            cutoff = _cutoff_iso(retention_days=self.retention_days)
            try:
                EventLogStore(db).delete_older_than(cutoff)
                AuditLogStore(db).delete_older_than(cutoff)
            except Exception:
                return
            return

        payload = item.payload
        if item.kind == "event":
            if db is not None and self.db_enabled:
                EventLogStore(db).insert(**payload)
            self._write_file(filename="event_log.jsonl", record={"kind": "event", **payload})
            return
        if item.kind == "audit":
            if db is not None and self.db_enabled:
                AuditLogStore(db).insert(**payload)
            self._write_file(filename="audit_log.jsonl", record={"kind": "audit", **payload})
            return

    def log_event(
        self,
        *,
        event_type: str,
        level: Level = "info",
        actor_user_id: int | None,
        request_id: str | None,
        route: str | None,
        method: str | None,
        status_code: int | None,
        duration_ms: int | None,
        ip: str | None,
        user_agent: str | None,
        message: str | None,
        payload: dict[str, Any] | None = None,
        allow_pii: bool = False,
    ):
        safe_payload = sanitize(payload or {}, allow_pii=allow_pii)
        safe_message = sanitize(message, allow_pii=allow_pii) if message else None
        self._enqueue(
            _EventItem(
                kind="event",
                payload={
                    "created_at": _utcnow_iso(),
                    "request_id": request_id,
                    "event_type": event_type,
                    "level": level,
                    "actor_user_id": actor_user_id,
                    "route": route,
                    "method": method,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                    "ip_hash": self._maybe_hash_ip(ip),
                    "user_agent_hash": self._maybe_hash_ua(user_agent),
                    "message": safe_message,
                    "payload": safe_payload,
                },
            )
        )

    def log_audit(
        self,
        *,
        action: str,
        actor_user_id: int | None,
        actor_role: str | None,
        request_id: str | None,
        entity_type: str | None,
        entity_id: str | None,
        route: str | None,
        method: str | None,
        ip: str | None,
        user_agent: str | None,
        before: dict[str, Any] | None = None,
        after: dict[str, Any] | None = None,
        diff: dict[str, Any] | None = None,
        meta: dict[str, Any] | None = None,
        allow_pii: bool = False,
    ):
        self._enqueue(
            _EventItem(
                kind="audit",
                payload={
                    "created_at": _utcnow_iso(),
                    "request_id": request_id,
                    "actor_user_id": actor_user_id,
                    "actor_role": actor_role,
                    "action": action,
                    "entity_type": entity_type,
                    "entity_id": entity_id,
                    "route": route,
                    "method": method,
                    "ip_hash": self._maybe_hash_ip(ip),
                    "user_agent_hash": self._maybe_hash_ua(user_agent),
                    "before": sanitize(before or {}, allow_pii=allow_pii) if before is not None else None,
                    "after": sanitize(after or {}, allow_pii=allow_pii) if after is not None else None,
                    "diff": sanitize(diff or {}, allow_pii=allow_pii) if diff is not None else None,
                    "meta": sanitize(meta or {}, allow_pii=allow_pii) if meta is not None else None,
                },
            )
        )
