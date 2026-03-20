class ClientManagementDAO:
    def __init__(self, db):
        self.db = db

    def list_clients(self):
        return self.db.execute(
            """
            SELECT cl.client_id, cl.fullname, cl.email_address, cl.phone_number, cl.company_id,
                   COALESCE(co.company_name, cl.company_name) AS company_name
              FROM clientlist cl
              LEFT JOIN companies co ON co.company_id = cl.company_id
             ORDER BY cl.fullname COLLATE NOCASE
            """
        ).fetchall()

    def list_companies(self):
        return self.db.execute(
            "SELECT company_id, company_name FROM companies ORDER BY company_name COLLATE NOCASE"
        ).fetchall()

    def list_contacts(self):
        return self.db.execute(
            """
            SELECT ct.*, cl.fullname AS client_name,
                   COALESCE(co.company_name, cl.company_name) AS company_name
              FROM client_contacts ct
              LEFT JOIN clientlist cl ON cl.client_id = ct.client_id
              LEFT JOIN companies co ON co.company_id = ct.company_id
             ORDER BY ct.is_primary DESC, ct.full_name COLLATE NOCASE
            """
        ).fetchall()

    def create_contact(
        self,
        full_name,
        client_id=None,
        company_id=None,
        role_title=None,
        email=None,
        phone=None,
        is_primary=0,
        decision_level=None,
        notes=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO client_contacts (
                client_id, company_id, full_name, role_title, email, phone,
                is_primary, decision_level, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client_id,
                company_id,
                full_name,
                role_title,
                email,
                phone,
                int(1 if is_primary else 0),
                decision_level,
                notes,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_contact(
        self,
        contact_id,
        full_name,
        client_id=None,
        company_id=None,
        role_title=None,
        email=None,
        phone=None,
        is_primary=0,
        decision_level=None,
        notes=None,
    ):
        self.db.execute(
            """
            UPDATE client_contacts
               SET client_id=?, company_id=?, full_name=?, role_title=?, email=?, phone=?,
                   is_primary=?, decision_level=?, notes=?
             WHERE contact_id=?
            """,
            (
                client_id,
                company_id,
                full_name,
                role_title,
                email,
                phone,
                int(1 if is_primary else 0),
                decision_level,
                notes,
                contact_id,
            ),
        )
        self.db.commit()

    def delete_contact(self, contact_id):
        self.db.execute("DELETE FROM client_contacts WHERE contact_id=?", (contact_id,))
        self.db.commit()

    def list_contracts(self):
        return self.db.execute(
            """
            SELECT c.*, cl.fullname AS client_name,
                   COALESCE(co.company_name, cl.company_name) AS company_name
              FROM client_contracts c
              LEFT JOIN clientlist cl ON cl.client_id = c.client_id
              LEFT JOIN companies co ON co.company_id = c.company_id
             ORDER BY COALESCE(c.end_date, '9999-12-31') ASC, c.title COLLATE NOCASE
            """
        ).fetchall()

    def create_contract(
        self,
        title,
        client_id=None,
        company_id=None,
        contract_type=None,
        status=None,
        start_date=None,
        end_date=None,
        renewal_notice_days=None,
        contract_value=None,
        billing_model=None,
        payment_terms=None,
        scope_summary=None,
        risk_notes=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO client_contracts (
                client_id, company_id, title, contract_type, status,
                start_date, end_date, renewal_notice_days, contract_value,
                billing_model, payment_terms, scope_summary, risk_notes
            )
            VALUES (?, ?, ?, ?, COALESCE(?, 'draft'), ?, ?, COALESCE(?, 60), ?, ?, ?, ?, ?)
            """,
            (
                client_id,
                company_id,
                title,
                contract_type,
                status,
                start_date,
                end_date,
                renewal_notice_days,
                contract_value,
                billing_model,
                payment_terms,
                scope_summary,
                risk_notes,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_contract(
        self,
        contract_id,
        title,
        client_id=None,
        company_id=None,
        contract_type=None,
        status=None,
        start_date=None,
        end_date=None,
        renewal_notice_days=None,
        contract_value=None,
        billing_model=None,
        payment_terms=None,
        scope_summary=None,
        risk_notes=None,
    ):
        self.db.execute(
            """
            UPDATE client_contracts
               SET client_id=?, company_id=?, title=?, contract_type=?, status=?,
                   start_date=?, end_date=?, renewal_notice_days=?, contract_value=?,
                   billing_model=?, payment_terms=?, scope_summary=?, risk_notes=?
             WHERE contract_id=?
            """,
            (
                client_id,
                company_id,
                title,
                contract_type,
                status,
                start_date,
                end_date,
                renewal_notice_days,
                contract_value,
                billing_model,
                payment_terms,
                scope_summary,
                risk_notes,
                contract_id,
            ),
        )
        self.db.commit()

    def delete_contract(self, contract_id):
        self.db.execute("DELETE FROM client_contracts WHERE contract_id=?", (contract_id,))
        self.db.commit()

    def list_opportunities(self, client_id=None, stage=None):
        where = []
        params = []
        if client_id:
            where.append("o.client_id=?")
            params.append(client_id)
        if stage:
            where.append("o.stage=?")
            params.append(stage)
        sql_where = f"WHERE {' AND '.join(where)}" if where else ""
        return self.db.execute(
            f"""
            SELECT o.*, cl.fullname AS client_name,
                   COALESCE(co.company_name, cl.company_name) AS company_name
              FROM client_opportunities o
              LEFT JOIN clientlist cl ON cl.client_id = o.client_id
              LEFT JOIN companies co ON co.company_id = o.company_id
              {sql_where}
             ORDER BY COALESCE(o.decision_date, '9999-12-31') ASC,
                      COALESCE(o.expected_start_date, '9999-12-31') ASC,
                      o.project_name COLLATE NOCASE
            """,
            tuple(params),
        ).fetchall()

    def create_opportunity(
        self,
        project_name,
        client_id=None,
        company_id=None,
        stage=None,
        probability=None,
        estimated_value=None,
        expected_start_date=None,
        decision_date=None,
        priority=None,
        notes=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO client_opportunities (
                client_id, company_id, project_name, stage, probability,
                estimated_value, expected_start_date, decision_date, priority, notes
            )
            VALUES (?, ?, ?, COALESCE(?, 'lead'), COALESCE(?, 10), ?, ?, ?, COALESCE(?, 'medium'), ?)
            """,
            (
                client_id,
                company_id,
                project_name,
                stage,
                probability,
                estimated_value,
                expected_start_date,
                decision_date,
                priority,
                notes,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update_opportunity(
        self,
        opportunity_id,
        project_name,
        client_id=None,
        company_id=None,
        stage=None,
        probability=None,
        estimated_value=None,
        expected_start_date=None,
        decision_date=None,
        priority=None,
        notes=None,
    ):
        self.db.execute(
            """
            UPDATE client_opportunities
               SET client_id=?, company_id=?, project_name=?, stage=?, probability=?,
                   estimated_value=?, expected_start_date=?, decision_date=?, priority=?, notes=?
             WHERE opportunity_id=?
            """,
            (
                client_id,
                company_id,
                project_name,
                stage,
                probability,
                estimated_value,
                expected_start_date,
                decision_date,
                priority,
                notes,
                opportunity_id,
            ),
        )
        self.db.commit()

    def delete_opportunity(self, opportunity_id):
        self.db.execute("DELETE FROM client_opportunities WHERE opportunity_id=?", (opportunity_id,))
        self.db.commit()

    def get_settings(self):
        rows = self.db.execute(
            "SELECT setting_key, setting_value FROM client_module_settings"
        ).fetchall()
        return {r["setting_key"]: r["setting_value"] for r in rows}

    def upsert_setting(self, key, value):
        self.db.execute(
            """
            INSERT INTO client_module_settings (setting_key, setting_value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(setting_key)
            DO UPDATE SET setting_value=excluded.setting_value, updated_at=CURRENT_TIMESTAMP
            """,
            (key, value),
        )

    def save_settings(self, items):
        for key, value in items.items():
            self.upsert_setting(key, value)
        self.db.commit()
