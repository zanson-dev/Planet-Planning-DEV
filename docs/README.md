# Planet Planning 
_(Craft Your World)_

Planet Planning is a Flask-based workspace app with a scaffolded, multi-panel UI. The main app lives in `app/`, while the invoicing and logging subsystems are packaged at the repo root and wired into the Flask app at startup.

## Repo layout

- `app/`: main Flask application (routes, templates, static assets, scaffold UI)
- `invoices/`: invoicing subsystem (outgoing + incoming invoices, PDF storage, approvals)
- `logging_system/`: audit/operational/UI logging subsystem
- `post_cleanup/`: non-destructive archive of files moved out of the active tree

## Run locally

From the repo root:

```powershell
cd app
python -m pip install -r requirements.txt
python run.py
```

Or use the Windows helper:

```powershell
shell\start.bat
```

The app defaults to a local SQLite database in `app/database/planet_planner.sqlite` (created on first run).

## App architecture (core)

- App entry: `app/run.py` calls `create_app()` in `app/app.py`.
- Blueprint registration: `app/scaffold/blueprints.py` wires all feature blueprints, plus key routes like `/dashboard`, `/settings`, and `/kalkyl`.
- Scaffold shell:
  - `app/scaffold/router.py` intercepts normal browser navigations and renders `app/templates/scaffold_shell.html`.
  - Panels load actual content by fetching the route with `X-Scaffold-Fragment: 1`; `app/templates/layout.html` returns just the content block for these requests.
  - `app/static/js/scaffold/tiles.js` manages the multi-panel workspace, panel persistence, and fragment loading.
- Navigation API: `GET /config/navigation` (implemented in `app/scaffold/api.py`).
- Navigation configuration: `app/config/navigation.yaml`, validated by `app/scripts/validateYAML.py` and filtered by user roles.
- Socket.IO: initialized in `app/app.py` via `realtime/socket.py` and used to push nav reload events.

## Navigation configuration (`app/config/navigation.yaml`)

The YAML file defines the workspace shell and sidebar tree:

- `settings`: global UI settings
  - `app_title`
  - `default_route`
  - `max_panels`
- `sidebar`: list of nav items
  - `id`, `label`, `icon`, `route`
  - `roles` (role-based filtering)
  - `allow_multi_panel`
  - `badge` (dynamic counts via `scaffold/navigation.py`)
  - `children` (nested navigation)

When adding a new page:

1. Add a Flask route (blueprint or `app/scaffold/blueprints.py`).
2. Create a template in `app/templates/views/` that extends `layout.html`.
3. Add a matching item to `app/config/navigation.yaml`.

## Settings (user preferences)

- UI: `app/templates/views/settings.html`
- Frontend logic: `app/static/js/settings.js`
- API: `GET /api/settings` and `POST /api/settings` in `app/views/settings_views.py`
- Persistence: `app/services/settings_service.py` + `app/dao/user_settings_dao.py`

The settings panel supports theme, accent, typography, workspace defaults, and accessibility flags. Settings are applied live and stored per user.

## Invoices subsystem (`invoices/`)

The invoicing system is production-oriented with a strict dev/prod safety split:

- `INVOICE_MODE=dev` (default): no real emails sent, no inbox polling, PDFs stored locally, full UI enabled.
- `INVOICE_MODE=prod`: SMTP/IMAP logic can be enabled via env vars, but stays off unless explicitly configured.

### Outgoing invoices

- Created from project data (tasks, time entries, manual rows).
- Status flow: `draft -> sent -> paid` (or `cancelled`).
- Versioned edits: each save creates a new immutable snapshot and PDF version.

### Incoming invoices

- DEV: upload a PDF or simulate incoming invoices.
- PROD: IMAP polling logic is available and guarded by `INVOICE_MODE=prod`.
- Status flow: `received -> approved/rejected -> archived`.
- Supports project and account assignments, configured in Economic settings (`/settings/economy`, admin-only).

### 3-step verification workflow

Incoming invoices use a workflow with audit history:

1. Team leader approval
2. Project manager approval
3. CEO approval

The system attempts to auto-assign projects by regex (configured in Economic settings) and logs every step in `incoming_invoice_review_event`.

### Storage layout

PDFs are stored under `invoices/storage/`:

- `outgoing/<id>/current.pdf`
- `incoming/<id>/current.pdf`
- `versions/outgoing/<id>/v<version>.pdf`
- `versions/incoming/<id>/v<version>.pdf`

Only relative paths are stored in the DB; file paths are not exposed in the UI.

### Invoices configuration

Environment variables (prod use):

- `INVOICE_MODE=prod`
- SMTP: `INVOICE_SMTP_HOST`, `INVOICE_SMTP_PORT`, `INVOICE_SMTP_USERNAME`, `INVOICE_SMTP_PASSWORD`, `INVOICE_SMTP_FROM`, `INVOICE_SMTP_STARTTLS`
- IMAP: `INVOICE_IMAP_HOST`, `INVOICE_IMAP_PORT`, `INVOICE_IMAP_USERNAME`, `INVOICE_IMAP_PASSWORD`, `INVOICE_IMAP_MAILBOX`

Optional:

- `INVOICE_STORAGE_ROOT` (default `invoices/storage`)
- `INVOICE_MAX_UPLOAD_BYTES` (default 20MB)
- `INVOICE_ENABLE_DEV_SIMULATIONS` (default `1`)
- `PROJECT_ACCOUNT_AUTO_CREATE` (default `1`)
- `PROJECT_ACCOUNT_START_AT` (default `5000`)

Blueprints are registered dynamically in `app/scaffold/blueprints.py` via `invoices.get_blueprints()`.

## Logging subsystem (`logging_system/`)

The logging system provides operational, audit, and UI logs. It is designed to be non-blocking and privacy-aware.

### Log types

- `event_log`: API requests, UI events, exceptions
- `audit_log`: business events and explicit mutation logs

### Privacy and redaction

Sensitive data (tokens, passwords, emails, etc.) is redacted by default. Only safe metadata is logged unless explicitly allowed.

### Log viewer UI

- `/logs` (admin-only list)
- `/logs/event/<id>` and `/logs/audit/<id>`
- `/logs/export?kind=event|audit` (JSON)
- `/logs/export?kind=event|audit&format=csv` (CSV)

### UI event logging

Client-side logging lives in `logging_system/ui/logger.js` and posts to:

- `POST /api/log/ui`

Use `data-action` or `data-log-label` attributes to attach explicit labels.

### Logging configuration

Environment variables:

- `LOGGING_ENABLED` (default `1`)
- `LOGGING_MODE=dev|prod` (default `dev`)
- `LOG_ASYNC` (default `1`)
- `LOG_RETENTION_DAYS` (default `180`)
- `UI_EVENT_LOGGING_ENABLED` (default `1`)
- `LOG_DB_ENABLED` (default `1`)
- `LOG_FILE_ENABLED` (default `1` in dev, `0` in prod)
- `LOG_FILE_DIR` (default `logging_system/storage/file`)
- `LOG_HASH_IP` / `LOG_HASH_UA` (default `1` in prod)
- `LOG_HASH_SALT` (default `dev`)

The subsystem is initialized in `app/app.py` using `logging_system.init_app(app)`.

## Database

The app uses SQLite by default:

- DB file: `app/database/planet_planner.sqlite`
- DB lifecycle: `app/database/lifecycle.py` (open/close per request)
- Schema/init: `app/database/iData.py`

## Post-cleanup archive (reference)

This repo previously contained a cleanup archive. The details are kept here for traceability.

This folder contains a **non-destructive archive** of files that were removed from the active tree during cleanup.
Nothing was deleted; anything moved here can be restored by moving it back to its original path.

### Summary

- **Goal:** Reduce clutter and confusion by moving provably unused/legacy/backup artifacts out of the runtime tree.
- **Safety:** Server entrypoint is `shell/start.bat` (it runs from repo root), so only items not used by the running Flask app were moved.
- **Note:** `post_cleanup/app/scaffold/blueprints.py` is a **backup copy** of a refactored file (the live file remains in place).

### Moved Items

| Original path | New path | Why moved | Risk |
|---|---|---|---|
| `app/old_/` | `post_cleanup/app/old_/` | Legacy "old app" implementation; not referenced by the current server entrypoint | Low |
| `app/auth/` | `post_cleanup/app/auth/` | Legacy auth system (Blueprint + helpers) not registered by current app | Medium |
| `app/config/cli.py` | `post_cleanup/app/config/cli.py` | CLI tool not referenced by running server entrypoints | Medium |
| `app/cache/decrators.py` | `post_cleanup/app/cache/decrators.py` | Misspelled/dead module; no references found | Low |
| `app/views/main_view.py` | `post_cleanup/app/views/main_view.py` | Unregistered blueprint + missing template target; dead/broken | Low |
| `app/scripts/helthcheck.py` | `post_cleanup/app/scripts/helthcheck.py` | Unused script; current healthcheck lives in `app/scaffold/health.py` | Low |
| `app/utils/async_tool.py` | `post_cleanup/app/utils/async_tool.py` | No references found | Low |
| `app/utils/logger.py` | `post_cleanup/app/utils/logger.py` | No references found | Low |
| `app/utils/validators.py` | `post_cleanup/app/utils/validators.py` | No references found | Low |
| `app/templates/auth/login_inline.html` | `post_cleanup/app/templates/auth/login_inline.html` | Not referenced by routes/templates | Low |
| `app/templates/modals/gantt_overview_row.html` | `post_cleanup/app/templates/modals/gantt_overview_row.html` | Not referenced by routes/templates | Low |
| `app/templates/partials/_nav_recursive.html` | `post_cleanup/app/templates/partials/_nav_recursive.html` | Legacy scaffold menu partial; not used by current scaffold sidebar | Low |
| `app/templates/views/project_list_archive.html` | `post_cleanup/app/templates/views/project_list_archive.html` | Replaced by `app/templates/views/project_archived.html` | Low |
| `app/templates/views/project_logbook.html` | `post_cleanup/app/templates/views/project_logbook.html` | Logbook route now redirects to time view; template not used | Low |
| `app/templates/views/project_overview.html` | `post_cleanup/app/templates/views/project_overview.html` | Not referenced by routes/templates | Low |
| `app/templates/views/task.html` | `post_cleanup/app/templates/views/task.html` | Not referenced by routes/templates | Low |
| `app/templates/views/project_gantt.html.bak` | `post_cleanup/app/templates/views/project_gantt.html.bak` | Backup file | Low |
| `app/static/js/gantt.js.bak` | `post_cleanup/app/static/js/gantt.js.bak` | Backup file | Low |
| `app/static/css/blocks/gantt-board.css.bak` | `post_cleanup/app/static/css/blocks/gantt-board.css.bak` | Backup file | Low |
| `app/static/js/auth.js` | `post_cleanup/app/static/js/auth.js` | Not referenced by templates or other JS | Low |
| `app/static/css/main.css` | `post_cleanup/app/static/css/main.css` | Not referenced by templates | Low |
| `app/static/css/layout.css` | `post_cleanup/app/static/css/layout.css` | Not referenced by templates | Low |
| `app/static/.webassets-cache/` | `post_cleanup/app/static/.webassets-cache/` | Generated cache; no references found | Low |
| `app/static/images/banner.png` | `post_cleanup/app/static/images/banner.png` | No references found | Low |
| `app/static/images/banner_.png` | `post_cleanup/app/static/images/banner_.png` | No references found | Low |
| `app/static/images/headerLogo_.png` | `post_cleanup/app/static/images/headerLogo_.png` | Unused duplicate (active file is `headerLogo.png`) | Low |
| `app/static/images/headerLogo__.png` | `post_cleanup/app/static/images/headerLogo__.png` | Unused duplicate (active file is `headerLogo.png`) | Low |
| `app/app/static/` | `post_cleanup/app/app/static/` | Not served by Flask (static root is `app/static`); contained stale upload artifact | Low |
| `app/tree.txt` | `post_cleanup/app/tree.txt` | Generated listing artifact; not referenced by code | Low |

### Refactors (with backup copies)

| Live file (kept) | Backup copy | Change | Risk |
|---|---|---|---|
| `app/scaffold/blueprints.py` | `post_cleanup/app/scaffold/blueprints.py` | Added `/kalkyl` route to make the existing Dashboard link resolve | Low |

### Notes / Known Issues (pre-existing)

- `GET /__health.json` returns **500** because `app/scaffold/navigation.py` calls `socketio.emit(..., broadcast=True)` but the underlying Socket.IO server object does not accept `broadcast`. This existed before the cleanup and was not changed as part of this pass.
