from marshmallow import Schema, fields


class WorkOrderSchema(Schema):
    id = fields.Int()
    title = fields.Str()
    project_name = fields.Str()
    customer_name = fields.Str(allow_none=True)
    address = fields.Str(allow_none=True)
    status = fields.Str()
    priority = fields.Str()
    description = fields.Str(allow_none=True)
    source = fields.Str()
    external_project_id = fields.Str(allow_none=True)
    contract_version = fields.Str()


class TimeEntrySchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    work_order_id = fields.Int(allow_none=True)
    entry_type = fields.Str()
    started_at = fields.DateTime()
    ended_at = fields.DateTime(allow_none=True)
    status = fields.Str()
    comment = fields.Str(allow_none=True)
    source = fields.Str()
    external_project_id = fields.Str(allow_none=True)
    work_order_title = fields.Str(allow_none=True)
    contract_version = fields.Str()


class DiaryEntrySchema(Schema):
    id = fields.Int()
    title = fields.Str()
    body = fields.Str()
    category = fields.Str()
    work_order_id = fields.Int(allow_none=True)
    gps_lat = fields.Float(allow_none=True)
    gps_lng = fields.Float(allow_none=True)


class TripSchema(Schema):
    id = fields.Int()
    vehicle_id = fields.Int()
    user_id = fields.Int(allow_none=True)
    started_at = fields.DateTime()
    ended_at = fields.DateTime(allow_none=True)
    start_address = fields.Str(allow_none=True)
    end_address = fields.Str(allow_none=True)
    distance_km = fields.Float()
    status = fields.Str()
    purpose = fields.Str(allow_none=True)
