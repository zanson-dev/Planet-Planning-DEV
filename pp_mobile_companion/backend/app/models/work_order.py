from app import db
from .base import TimestampMixin


class WorkOrder(db.Model, TimestampMixin):
    __tablename__ = 'work_orders'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    project_name = db.Column(db.String(255), nullable=False)
    customer_name = db.Column(db.String(255), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(50), nullable=False, default='not_started', index=True)
    priority = db.Column(db.String(50), nullable=False, default='normal')
    description = db.Column(db.Text, nullable=True)


class WorkOrderAssignment(db.Model, TimestampMixin):
    __tablename__ = 'work_order_assignments'

    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
