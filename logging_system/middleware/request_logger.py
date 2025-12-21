from __future__ import annotations

import time
import uuid

from flask import request


def init_request_logger(app, logger):
    @app.before_request
    def _log_request_start():
        if not logger or not getattr(logger, "enabled", False):
            return
        if request.path.startswith("/static/"):
            return
        request._start_time = time.perf_counter()  # type: ignore[attr-defined]
        request.request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())  # type: ignore[attr-defined]

