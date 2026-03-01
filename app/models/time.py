from dataclasses import dataclass


@dataclass
class TimeEntry:
    time_id: int | None
    employee_id: int
    entry_date: str
    hours: float
    description: str | None
    status: str
