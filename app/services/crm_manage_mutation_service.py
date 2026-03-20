from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

from dao.client_management_dao import ClientManagementDAO


class CrmManageMutationService:
    def __init__(self, *, dao_factory: Callable[[], ClientManagementDAO]) -> None:
        self.dao_factory = dao_factory

    def _to_int(self, value: Any) -> int | None:
        raw = (value or "").strip() if isinstance(value, str) else value
        if raw in (None, ""):
            return None
        try:
            return int(raw)
        except Exception:
            return None

    def _to_float(self, value: Any) -> float | None:
        raw = (value or "").strip() if isinstance(value, str) else value
        if raw in (None, ""):
            return None
        try:
            return float(raw)
        except Exception:
            return None

    def _to_date(self, value: Any) -> str | None:
        raw = (value or "").strip()
        if not raw:
            return None
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat()
        except Exception:
            return None

    def create_contract(self, form: Any) -> dict[str, Any]:
        title = (form.get("title") or "").strip()
        if not title:
            return {"status": "error", "message": "Avtalsnamn krävs"}
        self.dao_factory().create_contract(
            title=title,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            contract_type=(form.get("contract_type") or "").strip() or None,
            status=(form.get("status") or "").strip() or None,
            start_date=self._to_date(form.get("start_date")),
            end_date=self._to_date(form.get("end_date")),
            renewal_notice_days=self._to_int(form.get("renewal_notice_days")) or 60,
            contract_value=self._to_float(form.get("contract_value")),
            billing_model=(form.get("billing_model") or "").strip() or None,
            payment_terms=(form.get("payment_terms") or "").strip() or None,
            scope_summary=(form.get("scope_summary") or "").strip() or None,
            risk_notes=(form.get("risk_notes") or "").strip() or None,
        )
        return {"status": "success"}

    def update_contract(self, contract_id: int, form: Any) -> dict[str, Any]:
        title = (form.get("title") or "").strip()
        if not title:
            return {"status": "error", "message": "Avtalsnamn krävs"}
        self.dao_factory().update_contract(
            contract_id=contract_id,
            title=title,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            contract_type=(form.get("contract_type") or "").strip() or None,
            status=(form.get("status") or "").strip() or None,
            start_date=self._to_date(form.get("start_date")),
            end_date=self._to_date(form.get("end_date")),
            renewal_notice_days=self._to_int(form.get("renewal_notice_days")) or 60,
            contract_value=self._to_float(form.get("contract_value")),
            billing_model=(form.get("billing_model") or "").strip() or None,
            payment_terms=(form.get("payment_terms") or "").strip() or None,
            scope_summary=(form.get("scope_summary") or "").strip() or None,
            risk_notes=(form.get("risk_notes") or "").strip() or None,
        )
        return {"status": "success"}

    def delete_contract(self, contract_id: int) -> dict[str, Any]:
        self.dao_factory().delete_contract(contract_id)
        return {"status": "success"}

    def create_contact(self, form: Any) -> dict[str, Any]:
        full_name = (form.get("full_name") or "").strip()
        if not full_name:
            return {"status": "error", "message": "Namn krävs"}
        self.dao_factory().create_contact(
            full_name=full_name,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            role_title=(form.get("role_title") or "").strip() or None,
            email=(form.get("email") or "").strip() or None,
            phone=(form.get("phone") or "").strip() or None,
            is_primary=1 if form.get("is_primary") else 0,
            decision_level=(form.get("decision_level") or "").strip() or None,
            notes=(form.get("notes") or "").strip() or None,
        )
        return {"status": "success"}

    def update_contact(self, contact_id: int, form: Any) -> dict[str, Any]:
        full_name = (form.get("full_name") or "").strip()
        if not full_name:
            return {"status": "error", "message": "Namn krävs"}
        self.dao_factory().update_contact(
            contact_id=contact_id,
            full_name=full_name,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            role_title=(form.get("role_title") or "").strip() or None,
            email=(form.get("email") or "").strip() or None,
            phone=(form.get("phone") or "").strip() or None,
            is_primary=1 if form.get("is_primary") else 0,
            decision_level=(form.get("decision_level") or "").strip() or None,
            notes=(form.get("notes") or "").strip() or None,
        )
        return {"status": "success"}

    def delete_contact(self, contact_id: int) -> dict[str, Any]:
        self.dao_factory().delete_contact(contact_id)
        return {"status": "success"}

    def create_opportunity(self, form: Any) -> dict[str, Any]:
        project_name = (form.get("project_name") or "").strip()
        if not project_name:
            return {"status": "error", "message": "Projektnamn krävs"}
        self.dao_factory().create_opportunity(
            project_name=project_name,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            stage=(form.get("stage") or "").strip() or None,
            probability=self._to_int(form.get("probability")),
            estimated_value=self._to_float(form.get("estimated_value")),
            expected_start_date=self._to_date(form.get("expected_start_date")),
            decision_date=self._to_date(form.get("decision_date")),
            priority=(form.get("priority") or "").strip() or None,
            notes=(form.get("notes") or "").strip() or None,
        )
        return {"status": "success"}

    def update_opportunity(self, opportunity_id: int, form: Any) -> dict[str, Any]:
        project_name = (form.get("project_name") or "").strip()
        if not project_name:
            return {"status": "error", "message": "Projektnamn krävs"}
        self.dao_factory().update_opportunity(
            opportunity_id=opportunity_id,
            project_name=project_name,
            client_id=self._to_int(form.get("client_id")),
            company_id=self._to_int(form.get("company_id")),
            stage=(form.get("stage") or "").strip() or None,
            probability=self._to_int(form.get("probability")),
            estimated_value=self._to_float(form.get("estimated_value")),
            expected_start_date=self._to_date(form.get("expected_start_date")),
            decision_date=self._to_date(form.get("decision_date")),
            priority=(form.get("priority") or "").strip() or None,
            notes=(form.get("notes") or "").strip() or None,
        )
        return {"status": "success"}

    def delete_opportunity(self, opportunity_id: int) -> dict[str, Any]:
        self.dao_factory().delete_opportunity(opportunity_id)
        return {"status": "success"}

    def save_client_settings(self, form: Any) -> dict[str, Any]:
        payload = {
            "default_renewal_notice_days": (form.get("default_renewal_notice_days") or "").strip() or "60",
            "default_quote_valid_days": (form.get("default_quote_valid_days") or "").strip() or "30",
            "high_value_threshold": (form.get("high_value_threshold") or "").strip() or "1000000",
            "pipeline_followup_days": (form.get("pipeline_followup_days") or "").strip() or "14",
            "require_company_on_contract": "1" if form.get("require_company_on_contract") else "0",
            "enable_risk_review": "1" if form.get("enable_risk_review") else "0",
            "default_contract_status": (form.get("default_contract_status") or "").strip() or "draft",
        }
        self.dao_factory().save_settings(payload)
        return {"status": "success"}
