from __future__ import annotations

import sqlite3


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS outgoing_invoice (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES project(project_id),
    status TEXT NOT NULL CHECK(status IN ('draft','sent','paid','cancelled')) DEFAULT 'draft',
    invoice_number TEXT,
    customer_name TEXT NOT NULL,
    customer_email TEXT,
    customer_address TEXT,
    currency TEXT NOT NULL DEFAULT 'SEK',
    vat_rate REAL NOT NULL DEFAULT 0,
    discount_rate REAL NOT NULL DEFAULT 0,
    notes TEXT,
    issue_date TEXT,
    due_date TEXT,
    locked_at TEXT,
    created_by INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    current_version INTEGER NOT NULL DEFAULT 0,
    total_net REAL NOT NULL DEFAULT 0,
    total_vat REAL NOT NULL DEFAULT 0,
    total_gross REAL NOT NULL DEFAULT 0,
    pdf_relpath TEXT,
    sent_at TEXT,
    paid_at TEXT,
    cancelled_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_outgoing_invoice_number ON outgoing_invoice(invoice_number);
CREATE INDEX IF NOT EXISTS idx_outgoing_invoice_project ON outgoing_invoice(project_id);
CREATE INDEX IF NOT EXISTS idx_outgoing_invoice_status ON outgoing_invoice(status);

CREATE TABLE IF NOT EXISTS outgoing_invoice_line (
    line_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL REFERENCES outgoing_invoice(invoice_id) ON DELETE CASCADE,
    line_type TEXT NOT NULL DEFAULT 'manual',
    source_id INTEGER,
    description TEXT NOT NULL,
    quantity REAL NOT NULL DEFAULT 0,
    unit TEXT,
    unit_price REAL NOT NULL DEFAULT 0,
    vat_rate REAL NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_outgoing_invoice_line_invoice ON outgoing_invoice_line(invoice_id);

CREATE TABLE IF NOT EXISTS outgoing_invoice_version (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL REFERENCES outgoing_invoice(invoice_id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    snapshot_json TEXT NOT NULL,
    pdf_relpath TEXT NOT NULL,
    pdf_sha256 TEXT NOT NULL,
    created_by INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_outgoing_invoice_version_unique ON outgoing_invoice_version(invoice_id, version);
CREATE INDEX IF NOT EXISTS idx_outgoing_invoice_version_invoice ON outgoing_invoice_version(invoice_id);

CREATE TABLE IF NOT EXISTS incoming_invoice (
    incoming_id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT NOT NULL CHECK(status IN ('received','approved','rejected','archived')) DEFAULT 'received',
    supplier_name TEXT,
    supplier_email TEXT,
    amount REAL,
    currency TEXT NOT NULL DEFAULT 'SEK',
    due_date TEXT,
    received_at TEXT,
    created_by INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    current_version INTEGER NOT NULL DEFAULT 0,
    pdf_relpath TEXT
);
CREATE INDEX IF NOT EXISTS idx_incoming_invoice_status ON incoming_invoice(status);

CREATE TABLE IF NOT EXISTS incoming_invoice_version (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incoming_id INTEGER NOT NULL REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    snapshot_json TEXT NOT NULL,
    pdf_relpath TEXT NOT NULL,
    pdf_sha256 TEXT NOT NULL,
    created_by INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_incoming_invoice_version_unique ON incoming_invoice_version(incoming_id, version);
CREATE INDEX IF NOT EXISTS idx_incoming_invoice_version_invoice ON incoming_invoice_version(incoming_id);
"""


def ensure_invoice_schema(db: sqlite3.Connection):
    db.executescript(_SCHEMA_SQL)
    db.commit()

