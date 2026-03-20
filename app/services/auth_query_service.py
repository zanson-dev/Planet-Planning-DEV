from __future__ import annotations

from typing import Any


class AuthQueryService:
    def __init__(self, db: Any | None = None) -> None:
        self.db = db

    def get_login_bundle(self, *, error: str | None = None) -> dict[str, Any]:
        bundle: dict[str, Any] = {}
        if error:
            bundle["error"] = error
        return bundle

    def get_register_bundle(self, *, error: str | None = None) -> dict[str, Any]:
        bundle: dict[str, Any] = {}
        if error:
            bundle["error"] = error
        return bundle
