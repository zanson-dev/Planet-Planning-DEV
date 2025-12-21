ALTER TABLE cost_estimate_item ADD COLUMN account_number TEXT;
CREATE INDEX IF NOT EXISTS idx_cost_estimate_item_account ON cost_estimate_item(account_number);

