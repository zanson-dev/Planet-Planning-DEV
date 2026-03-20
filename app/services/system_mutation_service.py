from __future__ import annotations

from typing import Any

from services.system_timer_service import SystemTimerService


class SystemMutationService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self.timers = SystemTimerService(db)

    def update_timer(self, job_key: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        return self.timers.update_timer(job_key, payload)
