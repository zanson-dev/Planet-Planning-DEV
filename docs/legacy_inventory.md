# Legacy Inventory

## Purpose
This document records legacy or transitional areas that should be preserved, isolated, or treated carefully during ERP refactor work.
<<<<<<< Updated upstream
Decision rules for wrappers and `_old` transitions are defined in `docs/legacy_compatibility_strategy.md`.
=======
>>>>>>> Stashed changes

## Current Legacy / Transitional Areas

### Legacy Route Wrappers
- `app/views/legacy/legacy_routes.py`
<<<<<<< Updated upstream
- `app/views/admin/admin_mutation_routes.py` (compatibility wrapper)
- `app/views/generated/core_views.py` (compatibility wrapper)
- `app/views/generated/domain_commercial_views.py` (compatibility wrapper)
- `app/views/generated/domain_operational_views.py` (compatibility wrapper)
- `app/views/generated/domain_views.py` (compatibility wrapper)
- `app/views/generated/meta_project_views.py` (compatibility wrapper)
- `app/views/generated/meta_views.py` (compatibility wrapper)
- `app/views/projects/project_base.py` (compatibility helper entrypoint to split project helper submodules)
- role:
  - maintains backward-compatible wrappers into current project functionality

### Completed Wrapper Removals (2026-03-24)
- `app/views/projects/project_finance_routes.py` (Wave 1 removed)
- `app/views/projects/project_time_diary_routes.py` (Wave 1 removed)
- `app/views/projects/project_ops_routes.py` (Wave 1 removed)
- `app/views/projects/project_budget_routes.py` (Wave 2 removed)
- `app/views/projects/project_cost_estimate_routes.py` (Wave 2 removed)
- `app/views/projects/project_diary_routes.py` (Wave 2 removed)
- `app/views/projects/project_issue_deviation_routes.py` (Wave 2 removed)
- `app/views/projects/project_schedule_task_routes.py` (Wave 2 removed)
- `app/views/projects/project_structure_routes.py` (Wave 2 removed)
- `app/views/projects/project_time_routes.py` (Wave 2 removed)
- `app/views/projects/project_enterprise_routes.py` (Wave 2 removed)
- `app/views/projects/project_schedule_routes.py` (Wave 2 removed)
- `app/views/projects/project_documents_routes.py` (Wave 2 removed)
- `app/views/projects/project_core_routes.py` (Wave 2 removed)
- `app/views/projects/project_details_routes.py` (Wave 2 removed)
- `app/views/projects/project_procurement_routes.py` (Wave 2 removed)

### Wrapper Exit Candidates (2026-03-24)
The project route-family wrapper wave is closed after Wave 2. Next compatibility-exit candidates are now expected to come from non-project domains (for example generated/admin compatibility wrappers), based on import scans and route contract verification.

=======
- role:
  - maintains backward-compatible wrappers into current project functionality

>>>>>>> Stashed changes
### HR Legacy Prefix
- `/hr_management/*`
- role:
  - compatibility surface that still delegates into the modern HR module

### Generated CRUD Layer
- `app/views/generated/generated_views.py`
- role:
  - broad shared CRUD surface, low cohesion, candidate for gradual replacement
- status:
  - keep operational but avoid expanding user-facing dependence on it

### Old Gantt Template
- `app/templates/views/project_gantt_old.html`
- role:
  - preserved prior implementation
- status:
  - keep as explicit old variant until planning refactor settles

## Candidates For Future `_old` Moves
- large project view slices when split into dedicated submodules
- dashboard variants if a new unified dashboard shell replaces current view composition
- document flows if upgraded into a more coherent document-management domain

## Inventory Rules
- Do not silently delete legacy behavior that still protects compatibility.
- If a replacement is built beside a legacy version, update this file immediately.
- Every `_old` move should also be reflected in `migration_plan.md` and `flask_refactor_map.md`.
