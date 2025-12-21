# post_cleanup rollback archive

This folder contains a **non-destructive archive** of files that were removed from the active tree during cleanup.
Nothing was deleted; anything moved here can be restored by moving it back to its original path.

## Summary

- **Goal:** Reduce clutter and confusion by moving provably unused/legacy/backup artifacts out of the runtime tree.
- **Safety:** Server entrypoint is `app/start.bat` (it runs from `app/`), so only items not used by the running Flask app were moved.
- **Note:** `post_cleanup/app/scaffold/blueprints.py` is a **backup copy** of a refactored file (the live file remains in place).

## Moved Items

| Original path | New path | Why moved | Risk |
|---|---|---|---|
| `app/old_/` | `post_cleanup/app/old_/` | Legacy “old app” implementation; not referenced by the current server entrypoint | Low |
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

## Refactors (with backup copies)

| Live file (kept) | Backup copy | Change | Risk |
|---|---|---|---|
| `app/scaffold/blueprints.py` | `post_cleanup/app/scaffold/blueprints.py` | Added `/kalkyl` route to make the existing Dashboard link resolve | Low |

## Notes / Known Issues (pre-existing)

- `GET /__health.json` returns **500** because `app/scaffold/navigation.py` calls `socketio.emit(..., broadcast=True)` but the underlying Socket.IO server object does not accept `broadcast`. This existed before the cleanup and was not changed as part of this pass.
