from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class MobileUserIdentity:
    email: str
    full_name: str
    role: str
    source: str
    external_user_id: str | None = None


def resolve_mobile_identity(
    payload: Mapping[str, Any], *, auth_mode: str = "demo"
) -> MobileUserIdentity:
    email = str(payload.get("email") or "demo@example.com").strip() or "demo@example.com"

    if auth_mode == "main_app_adapter":
        return MobileUserIdentity(
            email=email,
            full_name=str(payload.get("full_name") or "Planet Planner User").strip()
            or "Planet Planner User",
            role=str(payload.get("role") or "arbetsledare").strip() or "arbetsledare",
            source="main_app_adapter",
            external_user_id=str(payload.get("external_user_id") or "").strip() or None,
        )

    return MobileUserIdentity(
        email=email,
        full_name=str(payload.get("full_name") or "Demo User").strip() or "Demo User",
        role=str(payload.get("role") or "arbetsledare").strip() or "arbetsledare",
        source="demo",
    )


def build_mobile_auth_contract(
    identity: MobileUserIdentity,
    *,
    access_token: str,
    auth_mode: str,
) -> dict[str, Any]:
    return {
        "access_token": access_token,
        "auth_mode": auth_mode,
        "auth_source": identity.source,
        "user": asdict(identity),
    }
