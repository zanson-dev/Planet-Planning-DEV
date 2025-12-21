CREATE TABLE IF NOT EXISTS role_permissions (
    permission_id INTEGER PRIMARY KEY AUTOINCREMENT,
    permission_name TEXT NOT NULL UNIQUE,
    permission_level INTEGER NOT NULL DEFAULT 0,
    permission_description TEXT NOT NULL UNIQUE
);
