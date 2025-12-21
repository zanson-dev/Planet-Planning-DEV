-- Incoming invoice split allocations by cost_category

CREATE TABLE IF NOT EXISTS cost_category_account_map (
    cost_category_id INTEGER PRIMARY KEY REFERENCES cost_category(category_id) ON DELETE CASCADE,
    account_number TEXT REFERENCES account(account_number),
    updated_by INTEGER REFERENCES user(user_id),
    updated_at TEXT
);

-- Add cost_category_id column if missing (SQLite doesn't support IF NOT EXISTS for columns)
-- Migration runner will execute this only once; if the column already exists, it may fail,
-- which is why the app also has an in-code schema guard.
ALTER TABLE incoming_invoice_allocation ADD COLUMN cost_category_id INTEGER;

CREATE INDEX IF NOT EXISTS idx_incoming_alloc_cost_category ON incoming_invoice_allocation(cost_category_id);

