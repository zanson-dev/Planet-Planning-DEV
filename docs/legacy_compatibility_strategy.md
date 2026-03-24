# Legacy Compatibility Strategy

## Purpose
Define one shared strategy for what is:
- active main structure
- temporary compatibility wrapper
- explicit legacy route layer
- `_old` archive candidate

This strategy applies to all ongoing refactors and should be updated when major route or module boundaries change.

## Terms
- **Main structure**: the current target module that owns active route/service logic.
- **Compatibility wrapper**: a thin module that only re-exports or delegates to the main structure.
- **Legacy layer**: explicit old URL surface kept for backward compatibility (`app/views/legacy/legacy_routes.py`).
- **`_old` archive**: preserved superseded implementation that is no longer active in default flow.

## Decision Matrix

| Situation | Decision | Required action |
| --- | --- | --- |
| Active traffic still uses old URL or import path | Keep compatibility wrapper | Keep delegation explicit, no business logic in wrapper |
| New structure is stable but migration still in progress | Keep wrapper for one planned phase | Add migration note in roadmap + TODO |
| No active usage, no dependency, low rollback risk | Remove wrapper | Update migration plan and tests in same change |
| Old implementation is risky to delete but replaced | Move to `_old` | Mark as archived, remove from active registration |

## Rules
1. Compatibility wrappers must be thin. They should only import/re-export or delegate.
2. New business logic must be added in the main structure, never in wrapper files.
3. Every `_old` move must be logged in `docs/legacy_inventory.md`, `docs/migration_plan.md`, and `docs/flask_refactor_map.md`.
4. Every larger split must keep route contracts stable unless a planned breaking change is explicitly documented.
5. Legacy URLs must be explicit and centralized in `app/views/legacy/legacy_routes.py`.

## Current Compatibility Surfaces (2026-03-24)
- `app/views/generated/domain_views.py` (compatibility wrapper to generated domain slices)
- `app/views/generated/core_views.py` (compatibility wrapper to generated core slices)
- `app/views/generated/domain_commercial_views.py` (compatibility wrapper to generated commercial domain slices)
- `app/views/generated/domain_operational_views.py` (compatibility wrapper to generated operational domain slices)
- `app/views/generated/meta_project_views.py` (compatibility wrapper to generated project-meta slices)
- `app/views/generated/meta_views.py` (compatibility wrapper to generated meta slices)
- `app/views/projects/project_views.py` (public compatibility entrypoint for project route slices)
- `app/views/projects/project_base.py` (compatibility helper entrypoint to project helper sub-slices)
- `app/views/admin/admin_views.py` (compatibility entrypoint for read/mutation split)
- `app/views/admin/admin_mutation_routes.py` (compatibility wrapper to admin mutation slices)
- `app/views/clients/manage_clients_views.py` (compatibility entrypoint for read/mutation split)
- `app/blueprints/api.py` (compatibility entrypoint for HR API split)
- `/hr_management/*` legacy prefix delegating into modern HR routes
- `app/views/legacy/legacy_routes.py` explicit legacy route map

## Candidate Exit Wave (2026-03-24)
Based on current in-repo references (`app/` + `tests/`), project wrapper modules below have no direct internal import dependencies.

Completed Wave 1 removals:
- `app/views/projects/project_finance_routes.py`
- `app/views/projects/project_time_diary_routes.py`
- `app/views/projects/project_ops_routes.py`

Completed Wave 2 removals:
- `app/views/projects/project_budget_routes.py`
- `app/views/projects/project_cost_estimate_routes.py`
- `app/views/projects/project_diary_routes.py`
- `app/views/projects/project_issue_deviation_routes.py`
- `app/views/projects/project_schedule_task_routes.py`
- `app/views/projects/project_structure_routes.py`
- `app/views/projects/project_time_routes.py`
- `app/views/projects/project_enterprise_routes.py`
- `app/views/projects/project_schedule_routes.py`
- `app/views/projects/project_documents_routes.py`
- `app/views/projects/project_core_routes.py`
- `app/views/projects/project_details_routes.py`
- `app/views/projects/project_procurement_routes.py`

Current Wave 3 candidates:
- none currently identified in project route-family wrappers

Pre-removal guardrails:
1. Verify no external import contracts depend on these module paths.
2. Keep function contracts stable via `project_views.py` and `app/views/legacy/legacy_routes.py`.
3. Remove wrappers in small waves with regression tests in the same change set.

## Refactor Checklist
1. Identify old and new module ownership.
2. Add or update wrapper only if a compatibility need exists.
3. Keep wrapper logic thin and side-effect free.
4. Add/update tests for route contracts and security gates.
5. Update `docs/legacy_inventory.md` and `docs/flask_refactor_map.md`.
6. Update `docs/prototype_roadmap.md` and `TO-DO.md`.
7. Decide whether wrapper stays, moves to `_old`, or is removed in next phase.

## Exit Criteria For Removing A Wrapper
- Route/import compatibility no longer required by legacy map, templates, tests, or integrations.
- Equivalent tests pass against the new owner module.
- Migration note is recorded in roadmap and migration plan.
