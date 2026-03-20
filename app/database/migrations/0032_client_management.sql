CREATE TABLE IF NOT EXISTS client_contacts (
    contact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER REFERENCES clientlist(client_id),
    company_id INTEGER REFERENCES companies(company_id),
    full_name TEXT NOT NULL,
    role_title TEXT,
    email TEXT,
    phone TEXT,
    is_primary INTEGER DEFAULT 0,
    decision_level TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_client_contacts_client_id
    ON client_contacts(client_id);
CREATE INDEX IF NOT EXISTS idx_client_contacts_company_id
    ON client_contacts(company_id);

CREATE TABLE IF NOT EXISTS client_contracts (
    contract_id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER REFERENCES clientlist(client_id),
    company_id INTEGER REFERENCES companies(company_id),
    title TEXT NOT NULL,
    contract_type TEXT,
    status TEXT DEFAULT 'draft',
    start_date TEXT,
    end_date TEXT,
    renewal_notice_days INTEGER DEFAULT 60,
    contract_value REAL,
    billing_model TEXT,
    payment_terms TEXT,
    scope_summary TEXT,
    risk_notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_client_contracts_client_id
    ON client_contracts(client_id);
CREATE INDEX IF NOT EXISTS idx_client_contracts_company_id
    ON client_contracts(company_id);
CREATE INDEX IF NOT EXISTS idx_client_contracts_end_date
    ON client_contracts(end_date);

CREATE TABLE IF NOT EXISTS client_opportunities (
    opportunity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER REFERENCES clientlist(client_id),
    company_id INTEGER REFERENCES companies(company_id),
    project_name TEXT NOT NULL,
    stage TEXT DEFAULT 'lead',
    probability INTEGER DEFAULT 10,
    estimated_value REAL,
    expected_start_date TEXT,
    decision_date TEXT,
    priority TEXT DEFAULT 'medium',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_client_opportunities_client_id
    ON client_opportunities(client_id);
CREATE INDEX IF NOT EXISTS idx_client_opportunities_stage
    ON client_opportunities(stage);

CREATE TABLE IF NOT EXISTS client_module_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
