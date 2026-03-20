from flask import Blueprint
from app.schemas.common import WorkOrderSchema
from app.services.work_orders import list_assigned_work_orders

work_orders_bp = Blueprint('mobile_work_orders', __name__, url_prefix='/api/mobile/work-orders')


@work_orders_bp.get('')
def list_work_orders():
    items = list_assigned_work_orders(user_id=1)
    return {
        'data': WorkOrderSchema(many=True).dump(items),
        'meta': {
            'source': 'main_app_mock_gateway',
            'shared_contract': 'mobile_work_order',
        },
    }
