from dataclasses import dataclass


@dataclass
class Employee:
    employee_id: int | None
    user_id: int | None
    first_name: str
    last_name: str
    email: str | None
    phone: str | None
    department: str | None
    title: str | None
    status: str | None
    hire_date: str | None
    manager_id: int | None
