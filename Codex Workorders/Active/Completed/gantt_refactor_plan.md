# Gantt Refactor Plan (Final)

## Current + New Gantt Implementation (Files)
- Old (backup):
  - `app/templates/views/project_gantt_old.html`
  - `app/static/js/gantt.js`
  - `app/static/css/blocks/gantt-board.css`
  - `app/static/css/gantt-theme.css`
- New:
  - `app/templates/views/project_gantt.html`
  - `app/static/css/gantt_new.css`
  - `app/static/js/gantt/gantt_new.js`
  - `app/static/js/gantt/gantt_model.js`
  - `app/static/js/gantt/gantt_grid.js`
  - `app/static/js/gantt/gantt_timeline.js`
  - `app/static/js/gantt/gantt_interactions.js`
  - `app/static/js/gantt/gantt_utils.js`
  - `app/services/gantt_service.py`
  - `app/views/api/gantt_views.py`
  - `app/database/migrations/0026_gantt_status.sql`
  - `app/scaffold/blueprints.py` (registers new API)

## Data Structures
- DB table: `gantt_task`
  - Existing columns: `task_id`, `project_id`, `name`, `start`, `end`, `progress`, `assigned_to`, `dependencies`,
    `notes`, `color`, `budget_category_id`, `sort_order`, `is_subheader`, `group_id`, `type`, `created_at`, `updated_at`
  - New column: `status` (migration `0026_gantt_status.sql`)
- Canonical API task shape (NEW Gantt):
  - `id`, `project_id`, `name`, `description`, `start_date`, `end_date`, `duration_days`, `percent_complete`,
    `assigned_to`, `predecessors`, `sort_order`, `color`, `status`, `type`, `is_subheader`, `updated_at`
  - Mapping: `description` -> `notes`, `percent_complete` -> `progress`, `predecessors` -> `dependencies` (CSV)

## New API Endpoints (JSON)
- `GET /api/gantt/project/<project_id>/tasks`
- `POST /api/gantt/project/<project_id>/tasks`
- `PUT /api/gantt/task/<task_id>`
- `DELETE /api/gantt/task/<task_id>`
- `POST /api/gantt/project/<project_id>/reorder`
- `PUT /api/gantt/task/<task_id>/predecessors`

## How to Switch Back to the Old Gantt
- Render the old template instead of the new one:
  - In `app/views/projects/project_views.py`, change the schedule view to use `views/project_gantt_old.html`.
- The old template already references the legacy scripts/styles (`/static/js/gantt.js`, `/static/css/blocks/gantt-board.css`, `/static/css/gantt-theme.css`).

