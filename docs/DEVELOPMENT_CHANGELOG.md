# DEVELOPMENT CHANGELOG

This changelog tracks development changes in the Kalkyl repository. Add new entries at the top.

Sources for this file:
- Code changes made in this repo.
- Database migrations in `app/database/migrations/*.sql`.
- Baseline schema + seed script in `app/database/sql_query/_0003_planetplanner.py`.

## 2025-12-21

### Added
- Added a `/settings/user_settings` page route that renders `views/settings.html` for the sidebar Settings entry.
- Added a GitLab CI pipeline (`.gitlab-ci.yml`) that installs deps, validates navigation YAML, and runs `compileall`.
- Added `docs/DEVELOPMENT_CHANGELOG.md` for ongoing development notes.

### Changed
- Aligned the settings API to `/api/settings` to match the frontend client in `app/static/js/settings.js`.
- Rewrote the root `README.md` with detailed documentation for the core app, invoicing subsystem, and logging system.

### Fixed
- Repaired YAML structure errors in `app/config/navigation.yaml` that caused parser failures.
- Fixed the Settings sidebar item and route mapping so the Settings page no longer returns HTTP 404.

## Schema evolution (from migrations)

### 0023 incoming invoice split allocations
- Added `cost_category_account_map` to map cost categories to accounts (references `cost_category`).
- Added `cost_category_id` to `incoming_invoice_allocation` with an index for category filtering.

### 0022 incoming invoice workflow
- Added `project_approver_map` for per-project approvers (team leader, project manager).
- Added `incoming_invoice_workflow` for multi-step approval state, assignee, and detected project data.
- Added `incoming_invoice_review_event` for an audit trail of approvals and actions.

### 0021 cost estimate item accounts
- Added `account_number` to `cost_estimate_item` with index support.

### 0020 invoice accounting
- Added accounting core tables: `account`, `invoice_account_settings`, `project_account_map`.
- Added `incoming_invoice_allocation` for per-project/account allocations.
- Added approval metadata fields to `incoming_invoice` (approved account/project, timestamps, notes).

### 0019 invoices
- Added outgoing invoices with line items and version snapshots (`outgoing_invoice*`).
- Added incoming invoices with version snapshots (`incoming_invoice*`).
- Added indexes for invoice lookups (status, project, invoice number).

### 0018 user settings
- Added per-user settings store (`user_settings`) with JSON payloads.

### 0017 client list
- Added `clientlist` for customers and contacts independent of app users.
- Linked `project` to `clientlist` via `project.client_id`.

### 0016 project customer
- Linked `project` to `customers` via `project.customer_id`.

### 0015 time entry deviation
- Linked `time_entry` to `project_deviation` for deviation tracking on time logs.

### 0014 deviation notes
- Added `project_deviation_note` for notes per deviation.

### 0013 project deviation
- Added `project_deviation` to track contractual deviations and impact.

### 0012 issue project
- Linked `issues` to `project` via `issues.project_id`.

### 0011 diary image blobs
- Added binary storage and content type to `project_diary_image`.

### 0010 diary images
- Added `project_diary_image` for logbook attachments.

### 0009 time and project diary
- Added `time_entry` for per-user/project time logs (with project and task links).
- Added `project_diary` for daily logbook entries per project.

### 0008 task type
- Added `type` to `gantt_task` with backfill for subheaders.

### 0007 backfill subheaders
- Backfilled `gantt_task` subheader flags and group assignments.

### 0006 gantt task grouping
- Added `is_subheader` and `group_id` to `gantt_task` and indexes for grouping.

### 0005 projects, tasks, audit
- Added `projects` and `tasks` tables plus `audit_log` with project/task indexes.

### 0002 role permissions
- Added `role_permissions` table for permission definitions.

### 0001 init
- Added `cache` table for key/value storage.

## Baseline schema and seed data (from _0003_planetplanner.py)

### Schema foundations
- Users, teams, and roles: `user`, `team`, `role`, `permission_group`, `permission`, `role_permission_map`, `user_role_map`.
- Projects and status metadata: `project`, `project_archive`, `project_status`, `project_type`, `priority_list`, `color`.
- Planning and tracking: `calendar`, `calendar_types`, `issues`, `issue_item`.
- Customer and site data: `customers`, `customer_types`, `customer_businesses`, `site`, `site_types`, `area`, `area_types`.
- Estimation and budgeting: `cost_estimate`, `cost_estimate_item`, `budget`, `budget_item`, `budget_archive`.
- Schematics and attachments: `schematics`.

### Seed data
- Permission groups and core permissions for Project, Customer, Finance, and Settings.
- Roles seeded as Admin, Manager, Worker, and Viewer with mapped permissions.
- Reference data for project status, priorities, color palette, and project types.

### Notes
- Migration 0005 creates a `projects` table (plural) separate from the `project` table in the baseline schema; confirm which is active in production.
- Migrations 0006-0008 assume a `gantt_task` table, which is not defined in the baseline schema file.
- Migration 0023 references `cost_category`, which is not defined in the baseline schema file.
