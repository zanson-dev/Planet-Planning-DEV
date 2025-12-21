"""
Application-wide logging & audit subsystem.

Safe by default:
- Never blocks user actions if logging fails.
- Sanitizes payloads to avoid logging secrets/PII.
"""

from __future__ import annotations

from .config.logging_config import apply_logging_config
from .services.logger import AppLogger
from .middleware.request_logger import init_request_logger
from .middleware.response_logger import init_response_logger
from .views.logs_view import get_blueprint as _get_logs_blueprint


def init_app(app) -> AppLogger | None:
    """
    Initializes the logging system and returns the AppLogger instance.

    This must be safe to call in DEV and PROD; any init error should not break the app.
    """
    try:
        apply_logging_config(app)
        if not app.config.get("LOGGING_ENABLED", True):
            return None

        logger = AppLogger.from_flask_app(app)
        app.extensions["app_logger"] = logger

        init_request_logger(app, logger)
        init_response_logger(app, logger)
        return logger
    except Exception:
        return None


def get_blueprints():
    return [_get_logs_blueprint()]

