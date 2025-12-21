# DEVELOPMENT CHANGELOG

This changelog tracks development changes in the Kalkyl repository. Add new entries at the top.

## 2025-12-21

### Added
- Added a `/settings/user_settings` page route that renders `views/settings.html` for the sidebar Settings entry.

### Changed
- Aligned the settings API to `/api/settings` to match the frontend client in `app/static/js/settings.js`.
- Rewrote the root `README.md` with detailed documentation for the core app, invoicing subsystem, and logging system.

### Fixed
- Repaired YAML structure errors in `app/config/navigation.yaml` that caused parser failures.
- Fixed the Settings sidebar item and route mapping so the Settings page no longer returns HTTP 404.

