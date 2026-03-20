from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Callable


class TeamMutationService:
    def __init__(self, *, dao_factory: Callable[[], Any]) -> None:
        self.dao_factory = dao_factory

    def add_team(self, *, team_name: str, description: str | None, area_id: str | None) -> dict[str, Any]:
        if not team_name:
            return {"status": "validation_error"}

        try:
            area_id_int = int(area_id) if area_id not in (None, "") else None
        except (TypeError, ValueError):
            area_id_int = None

        created_date = datetime.now(UTC).isoformat(sep=" ", timespec="seconds")
        team_id = self.dao_factory().create(team_name, created_date, description or None, area_id_int)
        return {"status": "success", "team_id": team_id}
