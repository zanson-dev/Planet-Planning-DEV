CREATE TABLE IF NOT EXISTS economy_role_pricing (
    role_id INTEGER PRIMARY KEY,
    hourly_rate REAL NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    updated_by INTEGER
);

