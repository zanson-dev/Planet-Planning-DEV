from __future__ import annotations

from typing import Any, Callable

from dao.clientlist_dao import ClientListDAO
from dao.companies_dao import CompaniesDAO


class CrmMutationService:
    def __init__(
        self,
        db: Any,
        *,
        client_dao_factory: Callable[[], ClientListDAO],
        company_dao_factory: Callable[[], CompaniesDAO],
    ) -> None:
        self.db = db
        self.client_dao_factory = client_dao_factory
        self.company_dao_factory = company_dao_factory

    def _parse_company_id(self, value: Any) -> tuple[int | None, str | None]:
        raw = (value or "").strip() if isinstance(value, str) else value
        if raw in ("", None):
            return None, None
        try:
            return int(raw), None
        except Exception:
            return None, "Företag måste vara ett nummer"

    def _parse_area_id(self, value: Any) -> tuple[int | None, str | None]:
        raw = (value or "").strip() if isinstance(value, str) else value
        if raw in ("", None):
            return None, None
        try:
            return int(raw), None
        except Exception:
            return None, "Område måste vara ett nummer"

    def create_client_from_form(self, form: Any) -> dict[str, Any]:
        fullname = (form.get("fullname") or "").strip()
        email_address = (form.get("email_address") or "").strip()
        if not fullname:
            return {"status": "error", "message": "Namn krävs"}
        if not email_address:
            return {"status": "error", "message": "E-post krävs"}

        company_id, company_error = self._parse_company_id(form.get("company_id"))
        if company_error:
            return {"status": "error", "message": company_error}

        new_id = self.client_dao_factory().create(
            fullname=fullname,
            email_address=email_address,
            address=((form.get("address") or "").strip() or None),
            company_id=company_id,
            phone_number=((form.get("phone_number") or "").strip() or None),
            status=((form.get("status") or "").strip() or None),
            client_type=((form.get("client_type") or "").strip() or None),
            company_name=None,
            company_status=None,
            area_id=None,
            contact_name=((form.get("contact_name") or "").strip() or None),
            contact_email=((form.get("contact_email") or "").strip() or None),
            contact_phone=((form.get("contact_phone") or "").strip() or None),
            notes=((form.get("notes") or "").strip() or None),
            create_date=None,
        )
        return {"status": "success", "client_id": new_id}

    def update_client_from_form(self, client_id: int, form: Any) -> dict[str, Any]:
        existing = self.client_dao_factory().get(client_id)
        if not existing:
            return {"status": "error", "message": "Kund hittades inte"}

        fullname = (form.get("fullname") or "").strip()
        email_address = (form.get("email_address") or "").strip()
        if not fullname:
            return {"status": "error", "message": "Namn krävs"}
        if not email_address:
            return {"status": "error", "message": "E-post krävs"}

        company_id, company_error = self._parse_company_id(form.get("company_id"))
        if company_error:
            return {"status": "error", "message": company_error}

        self.client_dao_factory().update(
            client_id=client_id,
            fullname=fullname,
            email_address=email_address,
            address=((form.get("address") or "").strip() or None),
            company_id=company_id,
            phone_number=((form.get("phone_number") or "").strip() or None),
            status=((form.get("status") or "").strip() or None),
            client_type=((form.get("client_type") or "").strip() or None),
            company_name=None,
            company_status=None,
            area_id=None,
            contact_name=((form.get("contact_name") or "").strip() or None),
            contact_email=((form.get("contact_email") or "").strip() or None),
            contact_phone=((form.get("contact_phone") or "").strip() or None),
            notes=((form.get("notes") or "").strip() or None),
        )
        return {"status": "success", "client_id": client_id}

    def delete_client(self, client_id: int) -> dict[str, Any]:
        existing = self.client_dao_factory().get(client_id)
        if not existing:
            return {"status": "error", "message": "Kund hittades inte"}
        self.client_dao_factory().delete(client_id)
        return {"status": "success", "client_id": client_id}

    def inline_update_client(self, client_id: int, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        row = self.client_dao_factory().get(client_id)
        if not row:
            return {"status": "error", "message": "Kund hittades inte"}, 404

        data = payload or {}
        field = (data.get("field") or "").strip()
        allowed = {
            "fullname",
            "email_address",
            "phone_number",
            "address",
            "status",
            "client_type",
            "company_id",
            "contact_name",
            "contact_email",
            "contact_phone",
            "notes",
        }
        if field not in allowed:
            return {"status": "error", "message": "Ogiltigt fält"}, 400

        value = data.get("value")
        if isinstance(value, str):
            value = value.strip()
        if value in ("", None):
            value = None

        if field == "fullname" and not value:
            return {"status": "error", "message": "Namn krävs"}, 400
        if field == "email_address" and not value:
            return {"status": "error", "message": "E-post krävs"}, 400
        if field == "company_id":
            if value is None:
                parsed = None
            else:
                try:
                    parsed = int(value)
                except Exception:
                    return {"status": "error", "message": "Värdet måste vara ett nummer"}, 400
            value = parsed
        if field == "status" and value not in (None, "active", "inactive"):
            return {"status": "error", "message": "Ogiltig status"}, 400

        current = dict(row)
        current[field] = value
        try:
            self.client_dao_factory().update(
                client_id=client_id,
                fullname=(current.get("fullname") or "").strip(),
                email_address=(current.get("email_address") or "").strip(),
                address=current.get("address"),
                company_id=current.get("company_id"),
                phone_number=current.get("phone_number"),
                status=current.get("status"),
                client_type=current.get("client_type"),
                company_name=current.get("company_name"),
                company_status=None,
                area_id=None,
                contact_name=current.get("contact_name"),
                contact_email=current.get("contact_email"),
                contact_phone=current.get("contact_phone"),
                notes=current.get("notes"),
            )
        except Exception:
            return {"status": "error", "message": "Kunde inte spara"}, 500

        if field == "company_id":
            if value is not None:
                comp = self.company_dao_factory().get(value)
                display = (dict(comp).get("company_name") if comp else "-") or "-"
            else:
                display = "-"
        else:
            display = value if value not in (None, "") else "-"
        return {"status": "success", "field": field, "value": value, "display": display}, 200

    def create_client_from_json(self, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        data = payload or {}
        fullname = (data.get("fullname") or "").strip()
        email_address = (data.get("email_address") or "").strip()
        if not fullname:
            return {"error": "fullname is required"}, 400
        if not email_address:
            return {"error": "email_address is required"}, 400

        company_raw = data.get("company_id")
        company_id = None
        if company_raw not in ("", None):
            try:
                company_id = int(company_raw)
            except Exception:
                return {"error": "company_id must be an integer"}, 400

        new_id = self.client_dao_factory().create(
            fullname=fullname,
            email_address=email_address,
            address=(data.get("address") or None),
            company_id=company_id,
            phone_number=(data.get("phone_number") or None),
            status=(data.get("status") or None),
            client_type=(data.get("client_type") or None),
            company_name=(data.get("company_name") or None),
            company_status=None,
            area_id=None,
            contact_name=(data.get("contact_name") or None),
            contact_email=(data.get("contact_email") or None),
            contact_phone=(data.get("contact_phone") or None),
            notes=(data.get("notes") or None),
            create_date=(data.get("create_date") or None),
        )
        created = self.client_dao_factory().get(new_id)
        return dict(created), 201

    def create_company_from_form(self, form: Any) -> dict[str, Any]:
        company_name = (form.get("company_name") or "").strip()
        if not company_name:
            return {"status": "error", "message": "Företagsnamn krävs"}
        area_id, area_error = self._parse_area_id(form.get("area_id"))
        if area_error:
            return {"status": "error", "message": area_error}
        try:
            new_id = self.company_dao_factory().create(
                company_name=company_name,
                org_number=((form.get("org_number") or "").strip() or None),
                email_address=((form.get("email_address") or "").strip() or None),
                phone_number=((form.get("phone_number") or "").strip() or None),
                address=((form.get("address") or "").strip() or None),
                area_id=area_id,
                status=((form.get("status") or "").strip() or "active"),
                notes=((form.get("notes") or "").strip() or None),
            )
        except Exception:
            return {"status": "error", "message": "Kunde inte skapa företag"}
        return {"status": "success", "company_id": new_id}

    def update_company_from_form(self, company_id: int, form: Any) -> dict[str, Any]:
        existing = self.company_dao_factory().get(company_id)
        if not existing:
            return {"status": "error", "message": "Företag hittades inte"}
        company_name = (form.get("company_name") or "").strip()
        if not company_name:
            return {"status": "error", "message": "Företagsnamn krävs"}
        area_id, area_error = self._parse_area_id(form.get("area_id"))
        if area_error:
            return {"status": "error", "message": area_error}
        try:
            self.company_dao_factory().update(
                company_id=company_id,
                company_name=company_name,
                org_number=((form.get("org_number") or "").strip() or None),
                email_address=((form.get("email_address") or "").strip() or None),
                phone_number=((form.get("phone_number") or "").strip() or None),
                address=((form.get("address") or "").strip() or None),
                area_id=area_id,
                status=((form.get("status") or "").strip() or "active"),
                notes=((form.get("notes") or "").strip() or None),
            )
        except Exception:
            return {"status": "error", "message": "Kunde inte uppdatera företag"}
        return {"status": "success", "company_id": company_id}

    def delete_company(self, company_id: int) -> dict[str, Any]:
        existing = self.company_dao_factory().get(company_id)
        if not existing:
            return {"status": "error", "message": "Företag hittades inte"}
        in_use = self.db.execute(
            "SELECT COUNT(*) AS n FROM clientlist WHERE company_id=?",
            (company_id,),
        ).fetchone()
        if int((in_use["n"] if in_use else 0) or 0) > 0:
            return {"status": "error", "message": "Företaget används av kunder och kan inte tas bort"}
        self.company_dao_factory().delete(company_id)
        return {"status": "success", "company_id": company_id}

    def inline_update_company(self, company_id: int, payload: dict[str, Any] | None) -> tuple[dict[str, Any], int]:
        row = self.company_dao_factory().get(company_id)
        if not row:
            return {"status": "error", "message": "Företag hittades inte"}, 404

        data = payload or {}
        field = (data.get("field") or "").strip()
        allowed = {
            "company_name",
            "org_number",
            "email_address",
            "phone_number",
            "address",
            "area_id",
            "status",
            "notes",
        }
        if field not in allowed:
            return {"status": "error", "message": "Ogiltigt fält"}, 400

        value = data.get("value")
        if isinstance(value, str):
            value = value.strip()
        if value in ("", None):
            value = None

        if field == "company_name" and not value:
            return {"status": "error", "message": "Företagsnamn krävs"}, 400
        if field == "status" and value not in (None, "active", "inactive"):
            return {"status": "error", "message": "Ogiltig status"}, 400
        if field == "area_id" and value is not None:
            try:
                value = int(value)
            except Exception:
                return {"status": "error", "message": "Område måste vara ett nummer"}, 400

        current = dict(row)
        current[field] = value
        try:
            self.company_dao_factory().update(
                company_id=company_id,
                company_name=(current.get("company_name") or "").strip(),
                org_number=current.get("org_number"),
                email_address=current.get("email_address"),
                phone_number=current.get("phone_number"),
                address=current.get("address"),
                area_id=current.get("area_id"),
                status=current.get("status"),
                notes=current.get("notes"),
            )
        except Exception:
            return {"status": "error", "message": "Kunde inte spara"}, 500

        if field == "area_id":
            if value is None:
                display = "-"
            else:
                area = self.db.execute("SELECT area_name FROM area WHERE area_id=?", (value,)).fetchone()
                display = (dict(area).get("area_name") if area else "-") or "-"
        else:
            display = value if value not in (None, "") else "-"
        return {"status": "success", "field": field, "value": value, "display": display}, 200
