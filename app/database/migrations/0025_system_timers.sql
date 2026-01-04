CREATE TABLE IF NOT EXISTS system_timer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_key TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    is_enabled INTEGER DEFAULT 1,
    window_start TEXT,
    window_end TEXT,
    days TEXT,
    created_at TEXT,
    updated_at TEXT
);

INSERT OR IGNORE INTO system_timer
    (job_key, name, description, is_enabled, window_start, window_end, days, created_at, updated_at)
VALUES
    ('cleanup_cache', 'Cache cleanup', 'Removes expired cache entries from the database.', 1, NULL, NULL, NULL, datetime('now'), datetime('now')),
    ('auto_progress_update', 'Auto progress update', 'Background progress estimation for schedules.', 1, NULL, NULL, NULL, datetime('now'), datetime('now')),
    ('send_task_reminders', 'Task reminders', 'Sends reminders for tasks that are due soon.', 1, NULL, NULL, NULL, datetime('now'), datetime('now')),
    ('watch_repo_changes', 'Repo workflow', 'Triggers the repo workflow after descriptive commits.', 1, NULL, NULL, NULL, datetime('now'), datetime('now')),
    ('watch_repo_working_tree', 'Repo working tree watcher', 'Triggers repo workflow on filesystem changes.', 1, NULL, NULL, NULL, datetime('now'), datetime('now'));
