CREATE TABLE IF NOT EXISTS project_approver_map (
    project_id INTEGER PRIMARY KEY REFERENCES project(project_id) ON DELETE CASCADE,
    team_leader_user_id INTEGER REFERENCES user(user_id),
    project_manager_user_id INTEGER REFERENCES user(user_id),
    updated_by INTEGER REFERENCES user(user_id),
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS incoming_invoice_workflow (
    incoming_id INTEGER PRIMARY KEY REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
    project_id INTEGER REFERENCES project(project_id),
    detected_project_id INTEGER,
    team_leader_user_id INTEGER REFERENCES user(user_id),
    project_manager_user_id INTEGER REFERENCES user(user_id),
    ceo_user_id INTEGER REFERENCES user(user_id),
    current_step INTEGER NOT NULL DEFAULT 1,
    state TEXT NOT NULL DEFAULT 'pending',
    assigned_to_user_id INTEGER REFERENCES user(user_id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_incoming_workflow_state ON incoming_invoice_workflow(state, current_step);
CREATE INDEX IF NOT EXISTS idx_incoming_workflow_assignee ON incoming_invoice_workflow(assigned_to_user_id, state);

CREATE TABLE IF NOT EXISTS incoming_invoice_review_event (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incoming_id INTEGER NOT NULL REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
    step INTEGER,
    action TEXT NOT NULL,
    actor_user_id INTEGER REFERENCES user(user_id),
    note TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_incoming_review_event_invoice ON incoming_invoice_review_event(incoming_id, event_id);

