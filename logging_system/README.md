# Logging system

This subsystem provides **operational**, **audit**, and **UI** logging for the application.

## Goals

- Non-blocking and fault-tolerant: failures never block user actions.
- Privacy-aware: secrets and PII are redacted by default.
- Audit-grade: time-ordered audit trail with actor + request context.

## Log types

- `event_log` (operational + access + UI):
  - `api_request` / `request`
  - `ui_event`
  - `exception`
- `audit_log` (business/audit trail):
  - invoice lifecycle events, approvals, rejections, edits
  - explicit entity mutation logs when `safe_log_mutation(...)` is used

## Privacy rules

The sanitizer redacts:

- Credentials: `password`, `token`, `authorization`, `cookie`, etc.
- Emails and credit-card-like numbers in strings
- Common PII keys (email/phone/name/address) unless explicitly allowed

Only **metadata** is logged by default (keys, sizes, status codes), not raw bodies.

## Configuration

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

## Log viewer UI

- Admin-only list view: `/logs`
- Detail view: `/logs/event/<id>` or `/logs/audit/<id>`
- Export JSON: `/logs/export?kind=event|audit`
- Export CSV: `/logs/export?kind=event|audit&format=csv`

## UI event logging

Client-side capture is implemented in `logging_system/ui/logger.js` and posts to:

- `POST /api/log/ui`

Only safe metadata is included (element id/tag + route). For explicit labels, use
`data-action` or `data-log-label` attributes on buttons/forms.

## Extending

- Use `current_app.extensions.get("app_logger")` to emit logs safely.
- For audit events, prefer `logging_system.services.audit_service.safe_log_mutation(...)`.
