CREATE TABLE IF NOT EXISTS account (
    account_number TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'other',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS invoice_account_settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS project_account_map (
    project_id INTEGER PRIMARY KEY REFERENCES project(project_id) ON DELETE CASCADE,
    account_number TEXT REFERENCES account(account_number),
    updated_by INTEGER REFERENCES user(user_id),
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS incoming_invoice_allocation (
    allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incoming_id INTEGER NOT NULL REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
    project_id INTEGER REFERENCES project(project_id),
    account_number TEXT NOT NULL REFERENCES account(account_number),
    amount REAL,
    currency TEXT,
    note TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_by INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_incoming_alloc_invoice ON incoming_invoice_allocation(incoming_id);
CREATE INDEX IF NOT EXISTS idx_incoming_alloc_active ON incoming_invoice_allocation(incoming_id, is_active);

ALTER TABLE incoming_invoice ADD COLUMN approved_account_number TEXT;
ALTER TABLE incoming_invoice ADD COLUMN approved_project_id INTEGER;
ALTER TABLE incoming_invoice ADD COLUMN approved_at TEXT;
ALTER TABLE incoming_invoice ADD COLUMN approved_by INTEGER;
ALTER TABLE incoming_invoice ADD COLUMN approved_note TEXT;

