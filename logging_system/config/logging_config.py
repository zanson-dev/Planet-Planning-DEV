from __future__ import annotations

import os


def _truthy(value: str | None, *, default: bool) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() not in {"0", "false", "no", "off", ""}


def apply_logging_config(app):
    """
    Loads logging configuration into app.config.
    """
    app.config.setdefault("LOGGING_ENABLED", _truthy(os.getenv("LOGGING_ENABLED"), default=True))
    app.config.setdefault("LOGGING_MODE", (os.getenv("LOGGING_MODE") or "dev").strip().lower())
    try:
        app.config.setdefault("LOG_RETENTION_DAYS", int(os.getenv("LOG_RETENTION_DAYS") or "180"))
    except Exception:
        app.config.setdefault("LOG_RETENTION_DAYS", 180)
    app.config.setdefault("LOG_ASYNC", _truthy(os.getenv("LOG_ASYNC"), default=True))
    app.config.setdefault("UI_EVENT_LOGGING_ENABLED", _truthy(os.getenv("UI_EVENT_LOGGING_ENABLED"), default=True))

    mode = (app.config.get("LOGGING_MODE") or "dev").strip().lower()
    app.config.setdefault("LOG_HASH_IP", _truthy(os.getenv("LOG_HASH_IP"), default=(mode == "prod")))
    app.config.setdefault("LOG_HASH_UA", _truthy(os.getenv("LOG_HASH_UA"), default=(mode == "prod")))
    app.config.setdefault("LOG_HASH_SALT", os.getenv("LOG_HASH_SALT") or "dev")

    app.config.setdefault(
        "LOG_FILE_DIR",
        os.getenv("LOG_FILE_DIR") or os.path.join(os.getcwd(), "logging_system", "storage", "file"),
    )
    app.config.setdefault("LOG_FILE_ENABLED", _truthy(os.getenv("LOG_FILE_ENABLED"), default=(mode == "dev")))
    app.config.setdefault("LOG_DB_ENABLED", _truthy(os.getenv("LOG_DB_ENABLED"), default=True))

    try:
        app.config.setdefault("LOG_QUEUE_MAXSIZE", int(os.getenv("LOG_QUEUE_MAXSIZE") or "2000"))
    except Exception:
        app.config.setdefault("LOG_QUEUE_MAXSIZE", 2000)

