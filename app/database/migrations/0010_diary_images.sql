-- Store images attached to diary entries
CREATE TABLE IF NOT EXISTS project_diary_image (
    image_id INTEGER PRIMARY KEY AUTOINCREMENT,
    diary_id INTEGER NOT NULL REFERENCES project_diary(diary_id) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_project_diary_image_diary ON project_diary_image(diary_id);
