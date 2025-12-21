-- Optional notes/details per deviation
CREATE TABLE IF NOT EXISTS project_deviation_note (
    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
    deviation_id INTEGER NOT NULL REFERENCES project_deviation(deviation_id) ON DELETE CASCADE,
    note TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER REFERENCES user(user_id)
);

CREATE INDEX IF NOT EXISTS idx_project_deviation_note_dev ON project_deviation_note(deviation_id);
