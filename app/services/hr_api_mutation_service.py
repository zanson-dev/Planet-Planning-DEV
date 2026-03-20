from __future__ import annotations

from typing import Any


class HrApiMutationService:
    def __init__(
        self,
        db: Any,
        *,
        employee_service_cls: type,
        leave_service_cls: type,
        time_service_cls: type,
        document_service_cls: type,
        case_service_cls: type,
        onboarding_service_cls: type,
    ) -> None:
        self.db = db
        self.employee_service_cls = employee_service_cls
        self.leave_service_cls = leave_service_cls
        self.time_service_cls = time_service_cls
        self.document_service_cls = document_service_cls
        self.case_service_cls = case_service_cls
        self.onboarding_service_cls = onboarding_service_cls

    def create_employee(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"employee": self.employee_service_cls(self.db).create(payload)}

    def update_employee(self, employee_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return {"employee": self.employee_service_cls(self.db).update(employee_id, payload)}

    def delete_employee(self, employee_id: int) -> dict[str, Any]:
        self.employee_service_cls(self.db).delete(employee_id)
        return {"deleted_id": employee_id}

    def create_leave(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"leave": self.leave_service_cls(self.db).create(payload)}

    def update_leave(self, leave_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return {"leave": self.leave_service_cls(self.db).update(leave_id, payload)}

    def delete_leave(self, leave_id: int) -> dict[str, Any]:
        self.leave_service_cls(self.db).delete(leave_id)
        return {"deleted_id": leave_id}

    def create_time(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"time_entry": self.time_service_cls(self.db).create(payload)}

    def update_time(self, time_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return {"time_entry": self.time_service_cls(self.db).update(time_id, payload)}

    def delete_time(self, time_id: int) -> dict[str, Any]:
        self.time_service_cls(self.db).delete(time_id)
        return {"deleted_id": time_id}

    def create_document(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"document": self.document_service_cls(self.db).create(payload)}

    def update_document(self, document_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return {"document": self.document_service_cls(self.db).update(document_id, payload)}

    def delete_document(self, document_id: int) -> dict[str, Any]:
        self.document_service_cls(self.db).delete(document_id)
        return {"deleted_id": document_id}

    def create_case(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"case": self.case_service_cls(self.db).create(payload)}

    def update_case(self, case_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return {"case": self.case_service_cls(self.db).update(case_id, payload)}

    def delete_case(self, case_id: int) -> dict[str, Any]:
        self.case_service_cls(self.db).delete(case_id)
        return {"deleted_id": case_id}

    def create_onboarding_template(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"template": self.onboarding_service_cls(self.db).create_template(payload)}
