from __future__ import annotations

from typing import Any

from services.system_timer_service import SystemTimerService


DAY_CHOICES = [
    {"value": 0, "label": "Mon"},
    {"value": 1, "label": "Tue"},
    {"value": 2, "label": "Wed"},
    {"value": 3, "label": "Thu"},
    {"value": 4, "label": "Fri"},
    {"value": 5, "label": "Sat"},
    {"value": 6, "label": "Sun"},
]


class SystemQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self.timers = SystemTimerService(db)

    def get_timers_bundle(self) -> dict[str, Any]:
        return {
            "timers": self.timers.list_timers(),
            "day_choices": DAY_CHOICES,
        }

    def list_timers_api(self) -> dict[str, Any]:
        return {"timers": self.timers.list_timers()}
