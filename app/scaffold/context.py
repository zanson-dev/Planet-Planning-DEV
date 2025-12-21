from datetime import datetime
from flask import current_app, session

def register_context_processors(app):

    @app.context_processor
    def inject_globals():
        try:
            enabled = bool(current_app.config.get("LOGGING_ENABLED", True)) and bool(
                current_app.config.get("UI_EVENT_LOGGING_ENABLED", True)
            )
            if not session.get("user"):
                enabled = False
        except Exception:
            enabled = False
        return {
            "current_year": datetime.now().year,
            "app_logger_ui": {
                "enabled": enabled,
                "endpoint": "/api/log/ui",
                "flushIntervalMs": 5000,
                "maxQueue": 50,
            },
        }
