from __future__ import annotations

from typing import Any, Callable


class TeamQueryService:
    def __init__(self, *, dao_factory: Callable[[], Any]) -> None:
        self.dao_factory = dao_factory

    def get_team_index_bundle(self) -> dict[str, Any]:
        teams = [dict(r) for r in self.dao_factory().all()]
        return {"teams": teams}
