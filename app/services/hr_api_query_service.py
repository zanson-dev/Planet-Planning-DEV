from __future__ import annotations

from typing import Any


class HrApiQueryService:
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
        audit_service_cls: type,
    ) -> None:
        self.db = db
        self.employee_service_cls = employee_service_cls
        self.leave_service_cls = leave_service_cls
        self.time_service_cls = time_service_cls
        self.document_service_cls = document_service_cls
        self.case_service_cls = case_service_cls
        self.onboarding_service_cls = onboarding_service_cls
        self.audit_service_cls = audit_service_cls

    def list_employees(self) -> dict[str, Any]:
        return {"employees": self.employee_service_cls(self.db).list()}

    def list_leave(self) -> dict[str, Any]:
        return {"leave_requests": self.leave_service_cls(self.db).list()}

    def list_time(self) -> dict[str, Any]:
        return {"time_entries": self.time_service_cls(self.db).list()}

    def list_documents(self) -> dict[str, Any]:
        return {"documents": self.document_service_cls(self.db).list()}

    def list_cases(self) -> dict[str, Any]:
        return {"cases": self.case_service_cls(self.db).list()}

    def list_onboarding_templates(self) -> dict[str, Any]:
        return {"templates": self.onboarding_service_cls(self.db).list_templates()}

    def list_audit(self) -> dict[str, Any]:
        return {"entries": self.audit_service_cls(self.db).list()}
