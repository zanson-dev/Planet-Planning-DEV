-- Connect a customer to a project (one customer per project).
-- Adds nullable customer_id with FK to customers(customer_id).

ALTER TABLE project
  ADD COLUMN customer_id INTEGER REFERENCES customers(customer_id);

CREATE INDEX IF NOT EXISTS idx_project_customer_id
  ON project(customer_id);

