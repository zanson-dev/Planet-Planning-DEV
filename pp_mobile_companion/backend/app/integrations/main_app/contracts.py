from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping


MOBILE_WORK_ORDER_CONTRACT_VERSION = "2026-03-20"
MOBILE_TIME_ENTRY_CONTRACT_VERSION = "2026-03-20"


@dataclass(frozen=True)
class MobileWorkOrderContract:
    id: int
    title: str
    project_name: str
    customer_name: str | None
    address: str | None
    status: str
    priority: str
    description: str | None
    source: str
    external_project_id: str | None = None


@dataclass(frozen=True)
class MobileTimeEntryContract:
    id: int
    user_id: int
    work_order_id: int | None
    entry_type: str
    started_at: str
    ended_at: str | None
    status: str
    comment: str | None
    source: str
    external_project_id: str | None = None
    work_order_title: str | None = None


def build_mobile_work_order_contract(
    payload: Mapping[str, Any], *, source: str
) -> MobileWorkOrderContract:
    return MobileWorkOrderContract(
        id=int(payload["id"]),
        title=str(payload["title"]).strip(),
        project_name=str(payload["project_name"]).strip(),
        customer_name=_optional_str(payload.get("customer_name")),
        address=_optional_str(payload.get("address")),
        status=str(payload.get("status") or "not_started").strip() or "not_started",
        priority=str(payload.get("priority") or "normal").strip() or "normal",
        description=_optional_str(payload.get("description")),
        source=source,
        external_project_id=_optional_str(payload.get("external_project_id")),
    )


def serialize_mobile_work_order_contract(
    contract: MobileWorkOrderContract,
) -> dict[str, Any]:
    payload = asdict(contract)
    payload["contract_version"] = MOBILE_WORK_ORDER_CONTRACT_VERSION
    return payload


def build_mobile_time_entry_contract(
    payload: Mapping[str, Any], *, source: str
) -> MobileTimeEntryContract:
    return MobileTimeEntryContract(
        id=int(payload["id"]),
        user_id=int(payload["user_id"]),
        work_order_id=_optional_int(payload.get("work_order_id")),
        entry_type=str(payload.get("entry_type") or "work").strip() or "work",
        started_at=str(payload["started_at"]).strip(),
        ended_at=_optional_str(payload.get("ended_at")),
        status=str(payload.get("status") or "draft").strip() or "draft",
        comment=_optional_str(payload.get("comment")),
        source=source,
        external_project_id=_optional_str(payload.get("external_project_id")),
        work_order_title=_optional_str(payload.get("work_order_title")),
    )


def serialize_mobile_time_entry_contract(
    contract: MobileTimeEntryContract,
) -> dict[str, Any]:
    payload = asdict(contract)
    payload["contract_version"] = MOBILE_TIME_ENTRY_CONTRACT_VERSION
    return payload


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _optional_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    return int(value)
