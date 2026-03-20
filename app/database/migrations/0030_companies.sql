CREATE TABLE IF NOT EXISTS companies (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL UNIQUE,
    org_number TEXT,
    email_address TEXT,
    phone_number TEXT,
    address TEXT,
    status TEXT DEFAULT 'active',
    notes TEXT,
    create_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE clientlist
  ADD COLUMN company_id INTEGER REFERENCES companies(company_id);

CREATE INDEX IF NOT EXISTS idx_clientlist_company_id
  ON clientlist(company_id);

