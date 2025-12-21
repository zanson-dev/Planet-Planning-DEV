-- Track deviations (work not according to original contract)
CREATE TABLE IF NOT EXISTS project_deviation (
    deviation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES project(project_id),
    title TEXT NOT NULL,
    description TEXT,
    impact TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER REFERENCES user(user_id)
);

CREATE INDEX IF NOT EXISTS idx_project_deviation_project ON project_deviation(project_id);
