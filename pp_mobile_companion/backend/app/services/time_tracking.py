from app.integrations.main_app.contracts import (
    build_mobile_time_entry_contract,
    serialize_mobile_time_entry_contract,
)
from app.integrations.main_app.mock_gateway import create_mobile_time_entry_for_user


def create_time_entry(user_id: int, payload: dict, *, external_user_id: str | None = None):
    entry = create_mobile_time_entry_for_user(
        external_user_id=external_user_id or str(user_id),
        payload=payload,
    )
    return serialize_mobile_time_entry_contract(
        build_mobile_time_entry_contract(entry, source="main_app_mock_gateway")
    )
