from dataclasses import dataclass


@dataclass
class LeaveRequest:
    leave_id: int | None
    employee_id: int
    start_date: str
    end_date: str
    leave_type: str
    status: str
    reason: str | None
