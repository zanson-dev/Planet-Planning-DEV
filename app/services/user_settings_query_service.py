from __future__ import annotations

from typing import Any

from services.settings_service import SettingsService


class UserSettingsQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self.settings = SettingsService(db)

    def get_settings(self, user_id: int) -> dict[str, Any]:
        return {"status": "success", "settings": self.settings.get(user_id)}
