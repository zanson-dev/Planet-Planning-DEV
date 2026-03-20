from app.integrations.main_app.contracts import (
    build_mobile_work_order_contract,
    serialize_mobile_work_order_contract,
)
from app.integrations.main_app.mock_gateway import list_mobile_work_orders_for_user


def list_assigned_work_orders(user_id: int, *, external_user_id: str | None = None):
    items = list_mobile_work_orders_for_user(external_user_id=external_user_id or str(user_id))
    return [
        serialize_mobile_work_order_contract(
            build_mobile_work_order_contract(item, source="main_app_mock_gateway")
        )
        for item in items
    ]
