-- Track time registrations per employee/project/date
CREATE TABLE IF NOT EXISTS time_entry (
    time_entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES project(project_id),
    user_id INTEGER NULL REFERENCES user(user_id),
    task_id INTEGER NULL REFERENCES gantt_task(task_id),
    entry_date TEXT NOT NULL,
    hours REAL NOT NULL DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME
);

CREATE INDEX IF NOT EXISTS idx_time_entry_project_date ON time_entry(project_id, entry_date);
CREATE INDEX IF NOT EXISTS idx_time_entry_user ON time_entry(user_id);

-- Daily diary/logbook per project
CREATE TABLE IF NOT EXISTS project_diary (
    diary_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES project(project_id),
    entry_date TEXT NOT NULL,
    headline TEXT,
    progress_notes TEXT,
    safety_notes TEXT,
    blockers TEXT,
    crew_count INTEGER DEFAULT 0,
    created_by INTEGER NULL REFERENCES user(user_id),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_project_diary_project_date ON project_diary(project_id, entry_date);
