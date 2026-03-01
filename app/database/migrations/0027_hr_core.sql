CREATE TABLE IF NOT EXISTS hr_employee (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    department TEXT,
    title TEXT,
    status TEXT DEFAULT 'active',
    hire_date TEXT,
    manager_id INTEGER,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_leave_request (
    leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    leave_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    reason TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_time_entry (
    time_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    entry_date TEXT NOT NULL,
    hours REAL NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_document (
    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    file_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    category TEXT,
    visibility TEXT,
    uploaded_by INTEGER,
    uploaded_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_case (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    priority TEXT NOT NULL DEFAULT 'medium',
    assigned_to INTEGER,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_onboarding_template (
    template_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_onboarding_item (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    due_days INTEGER,
    status TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hr_audit_log (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_user_id INTEGER,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    action TEXT NOT NULL,
    payload_json TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_hr_employee_name ON hr_employee(last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_hr_leave_employee ON hr_leave_request(employee_id);
CREATE INDEX IF NOT EXISTS idx_hr_time_employee ON hr_time_entry(employee_id);
CREATE INDEX IF NOT EXISTS idx_hr_doc_employee ON hr_document(employee_id);
CREATE INDEX IF NOT EXISTS idx_hr_case_employee ON hr_case(employee_id);
CREATE INDEX IF NOT EXISTS idx_hr_onboarding_item_template ON hr_onboarding_item(template_id);
CREATE INDEX IF NOT EXISTS idx_hr_audit_created_at ON hr_audit_log(created_at);
