-- Link issues to projects
ALTER TABLE issues
    ADD COLUMN project_id INTEGER REFERENCES project(project_id);

CREATE INDEX IF NOT EXISTS idx_issues_project ON issues(project_id);
