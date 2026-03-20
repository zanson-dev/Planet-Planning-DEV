from __future__ import annotations

from typing import Any

from services.settings_service import SettingsService


class UserSettingsMutationService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self.settings = SettingsService(db)

    def update_settings(self, user_id: int, patch: dict[str, Any]) -> dict[str, Any]:
        return {"status": "success", "settings": self.settings.update(user_id, patch)}
