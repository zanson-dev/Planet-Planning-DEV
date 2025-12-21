-- Client registry independent of app users.
-- Stores customer + contact-person info in one table.

CREATE TABLE IF NOT EXISTS clientlist (
    client_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT NOT NULL,
    email_address TEXT NOT NULL,
    phone_number TEXT,
    status TEXT,
    client_type TEXT,
    company_name TEXT,
    company_status TEXT,
    area_id INTEGER,
    contact_name TEXT,
    contact_email TEXT,
    contact_phone TEXT,
    notes TEXT,
    create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(area_id) REFERENCES area(area_id)
);

ALTER TABLE project
  ADD COLUMN client_id INTEGER REFERENCES clientlist(client_id);

CREATE INDEX IF NOT EXISTS idx_project_client_id
  ON project(client_id);

