# Flask Refactor Map

## Purpose
This document maps the current Flask structure to the intended Construction ERP refactor direction.

## Current To Target Mapping

### App Shell
- current:
  - `app/app.py`
  - `app/scaffold/*`
- target direction:
  - remain shared platform shell
  - continue centralizing health, diagnostics, permissions, and navigation

### Authentication
- current:
  - `app/views/auth/*`
- target direction:
  - remain dedicated auth domain
  - continue security hardening and session controls
  - auth routes now also use `app/services/auth_query_service.py` and `app/services/auth_mutation_service.py` for login/register/logout flow orchestration while preserving existing routes and security behavior

### Projects / Planning / Estimating
- current:
  - `app/views/projects/project_views.py`
  - `app/views/projects/projects_views.py`
  - `app/views/api/*`
- target direction:
  - split into clearer project core, planning, logbook, and estimating responsibilities
  - first extraction now started via `app/services/project_mutation_service.py` for create/update/delete, planning mutations, budget/cost-estimate mutations, and project operations such as time, diary, issues, and deviations while preserving existing routes
  - query extraction now also started via `app/services/project_query_service.py` for project detail, planning, logbook, issue/deviation, and economy/budget/cost-estimate read models while preserving current templates and endpoints

### CRM / Client Domain
- current:
  - `app/views/clients/*`
  - `app/views/companies/*`
- target direction:
  - converge into a unified CRM/customer domain while preserving current routes
  - first service/query extraction now started via `app/services/crm_query_service.py` and `app/services/crm_mutation_service.py` for client/company list views, APIs, and mutation flows
  - CRM support/query extraction now also started via `app/services/crm_manage_query_service.py` and `app/services/crm_manage_mutation_service.py` for contracts, contacts, reports, settings, and client economy
  - CRM manage routes are now also split into `app/views/clients/manage_clients_read_routes.py` and `app/views/clients/manage_clients_mutation_routes.py`, while `manage_clients_views.py` remains the compatibility-facing entrypoint

### HR
- current:
  - `app/blueprints/*` for HR
- target direction:
  - keep HR as a distinct domain
  - standardize permissions, forms, and service extraction
  - `/api/hr/*` now also uses `app/services/hr_api_query_service.py` and `app/services/hr_api_mutation_service.py` while preserving existing route and permission behavior
  - HR API route handlers are now also split into `app/blueprints/hr_api_read_routes.py` and `app/blueprints/hr_api_mutation_routes.py`, while `app/blueprints/api.py` remains the compatibility-facing entrypoint

### Finance / Invoices
- current:
  - `invoices/*`
  - `app/views/economy/*`
- target direction:
  - preserve invoice subsystem while aligning it more tightly with economy/project controls
  - service/query extraction now started for economy settings via `app/services/economy_query_service.py` and `app/services/economy_mutation_service.py`
  - incoming invoice flow now also uses `app/services/incoming_invoice_query_service.py` and `app/services/incoming_invoice_mutation_service.py` for list/detail read models and workflow/accounting mutations while preserving existing `/invoices/incoming/*` routes
  - outgoing invoice flow now also uses `app/services/outgoing_invoice_query_service.py` and `app/services/outgoing_invoice_mutation_service.py` for list/detail bundles, project-driven invoice creation, and send/status mutations while preserving existing `/invoices/outgoing/*` routes

### Admin / System / Settings
- current:
  - `app/views/admin/*`
  - `app/views/system/*`
  - `app/views/settings/*`
- target direction:
  - keep distinct but reduce overlap in permissions, validation, and UI patterns
  - admin routes now also use `app/services/admin_query_service.py` and `app/services/admin_mutation_service.py` for roles, permissions, user admin, and fetch responses while preserving existing `/admin/*` routes
  - admin route handlers are now also split into `app/views/admin/admin_read_routes.py` and `app/views/admin/admin_mutation_routes.py`, while `admin_views.py` remains the compatibility-facing entrypoint
  - system timer routes now also use `app/services/system_query_service.py` and `app/services/system_mutation_service.py`, while `/api/settings` now uses `app/services/user_settings_query_service.py` and `app/services/user_settings_mutation_service.py`

### Project Domain Route Split
- current:
  - `app/views/projects/project_views.py`
- target direction:
  - keep one compatibility-facing project module, but split operations/time/diary/issues/deviations and finance/budget/cost-estimate routes into dedicated route slices
  - continue toward the project structure defined in `docs/construction_project_structure.md`, where `/project/{id}` becomes a command center for explicit slices such as overview, team, contract, finance, planning, production, procurement, documents, quality, changes, resources, and reporting
  - current route split is only a transitional first step; the long-term target is not just thinner files, but a clearer enterprise project structure
  - `app/views/projects/project_ops_routes.py` and `app/views/projects/project_finance_routes.py` now own those route groups while `project_views.py` remains the public compatibility module
  - likely next route slices after current split:
    - project_overview / governance / contract
    - project_documents / drawings / approvals
    - project_procurement / suppliers / subcontractors
    - project_quality / deviations / safety
    - project_reporting / dashboards / history

### Team / Operational Helpers
- current:
  - `app/views/team/*`
  - `app/views/api/api_views.py`
- target direction:
  - keep smaller operational modules, but move direct route logic into explicit query-/mutation-services
  - team routes now use `app/services/team_query_service.py` and `app/services/team_mutation_service.py`
  - legacy task API routes now use `app/services/task_api_query_service.py` and `app/services/task_api_mutation_service.py`

### Generated CRUD
- current:
  - `app/views/generated/generated_views.py`
- target direction:
  - treat as transitional shared layer
  - shrink direct business reliance over time
  - standardize internal CRUD handling behind shared helpers while routes remain stable
  - split the file incrementally into smaller slices such as `common.py`, `core_views.py`, `meta_views.py`, and `domain_views.py` before attempting deeper domain removal
  - keep only low-risk shared data APIs here; move user-facing business behavior into explicit domain services first

### Scaffold / App Assembly
- current:
  - `app/scaffold/blueprints.py`
- target direction:
  - keep one public app-assembly entrypoint, but move blueprint registration and shell/root routes into separate registry modules
  - `app/scaffold/blueprint_registry.py` now owns grouped blueprint registration while `app/scaffold/shell_routes.py` owns shell-level root routes

### Legacy Compatibility
- current:
  - `app/views/legacy/legacy_routes.py`
- target direction:
  - preserve legacy URLs explicitly, but register them from declarative route maps instead of one handwritten wrapper per route
  - keep legacy as compatibility layer only; route logic should still live in the active project domain

## First Refactor Priority
1. keep documenting current ownership and migration boundaries
2. split oversized project domain logic without breaking routes
3. reduce generated CRUD dependence for user-facing business flows
4. unify CRM/client/company domain behavior
5. split invoice domain logic out of oversized route handlers
6. keep legacy wrappers explicit and documented
