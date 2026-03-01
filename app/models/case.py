from dataclasses import dataclass


@dataclass
class HrCase:
    case_id: int | None
    employee_id: int | None
    title: str
    status: str
    priority: str
    assigned_to: int | None
    description: str | None
