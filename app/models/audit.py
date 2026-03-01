from dataclasses import dataclass


@dataclass
class AuditEntry:
    audit_id: int | None
    actor_user_id: int | None
    entity_type: str
    entity_id: int | None
    action: str
    payload_json: str | None
    created_at: str
