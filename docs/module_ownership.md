# Module Ownership Map

## Purpose
This document defines which modules belong to the prototype baseline, which route prefixes they own, and which feature flags can remove them from a lighter app profile.

Use it when:
- deciding whether a bug belongs to the core prototype or an optional subsystem
- adding a new route and needing to place it under the right module
- extending `FEATURE_PROFILE=slim` or adding more feature flags
- preparing a demo and verifying which areas must stay green

## Ownership Rules
- Core modules must work in both the default profile and the prototype baseline used by smokecheck and CI.
- Optional modules may be disabled by feature flags without breaking app startup, login, navigation, or the shell.
- New routes should inherit the ownership of their closest existing prefix instead of creating overlapping responsibility.
- If a module has a feature flag, navigation, blueprint registration, UI assets, and tests should all follow the same flag.

## Core Prototype Modules

### Shell and Authentication
- Owner files:
  - `app/app.py`
  - `app/scaffold/blueprints.py`
  - `app/scaffold/context.py`
  - `app/scaffold/navigation.py`
  - `app/scaffold/health.py`
  - `app/views/auth/auth_views.py`
- Primary routes:
  - `/`
  - `/dashboard`
  - `/home`
  - `/homepage`
  - `/login`
  - `/auth/*`
  - `/__health`
  - `/__health.json`
  - `/config/navigation`
- Feature flag: none, always core
- Demo relevance: mandatory
- CI relevance: mandatory
- Notes:
  - This is the minimum shell that must survive every profile.
  - Login, navigation, template fragments, and healthcheck are part of the smokecheck contract.

### Projects and Time
- Owner files:
  - `app/views/projects/project_views.py`
  - `app/views/projects/projects_views.py`
  - `app/views/api/api_views.py`
  - `app/views/api/gantt_views.py`
- Primary routes:
  - `/projects/*`
  - `/projects/active*`
  - `/task/*`
  - `/api/gantt/*`
  - `/time`
  - `/kalkyl`
- Feature flag: none, currently core
- Demo relevance: mandatory
- CI relevance: covered by login-to-project flow
- Notes:
  - Projects are part of the main prototype story and should remain available even in slim mode.
  - If project-side integrations are split later, they should be behind narrower flags rather than weakening the core project routes.

### HR
- Owner files:
  - `app/blueprints/dashboard.py`
  - `app/blueprints/employees.py`
  - `app/blueprints/leave.py`
  - `app/blueprints/time.py`
  - `app/blueprints/documents.py`
  - `app/blueprints/cases.py`
  - `app/blueprints/onboarding.py`
  - `app/blueprints/audit.py`
  - `app/blueprints/api.py`
  - `app/blueprints/legacy.py`
- Primary routes:
  - `/hr`
  - `/hr/employees/*`
  - `/hr/leave/*`
  - `/hr/time/*`
  - `/hr/documents/*`
  - `/hr/cases/*`
  - `/hr/onboarding/*`
  - `/hr/audit/*`
  - `/api/hr/*`
  - `/hr_management/*`
- Feature flag: none, currently core
- Demo relevance: mandatory
- CI relevance: covered by seeded HR flow
- Notes:
  - `/hr_management/*` remains legacy compatibility and should keep delegating into the modern HR module.
  - If HR becomes optional later, both modern and legacy prefixes must toggle together.

### Settings, Admin, System
- Owner files:
  - `app/views/admin/admin_views.py`
  - `app/views/settings/settings_views.py`
  - `app/views/system/system_views.py`
  - `app/views/economy/economy_views.py`
- Primary routes:
  - `/admin/*`
  - `/api/settings/*`
  - `/settings/*`
  - `/settings/economy*`
  - `/system/*`
- Feature flag: none, currently core
- Demo relevance: secondary
- CI relevance: indirect
- Notes:
  - These routes support configuration and administration rather than the main demo walkthrough.
  - They should not be coupled to optional modules unless a route is truly owned by that optional subsystem.

## Optional Modules

### Clients and Companies
- Owner files:
  - `app/views/clients/client_views.py`
  - `app/views/clients/manage_clients_views.py`
  - `app/views/companies/company_views.py`
- Primary routes:
  - `/clients`
  - `/clients/*`
  - `/companies`
  - `/contracts`
  - `/contacts`
  - `/api/clients/*`
- Feature flag:
  - `FEATURE_CLIENTS_ENABLED`
- Demo relevance: important
- CI relevance: covered by seeded client/company flow
- Notes:
  - Navigation is already bound to the feature flag and should stay in sync with blueprint registration.
  - This module is optional for a slim prototype but part of the richer default demo story.

### Dashboards
- Owner files:
  - `app/routes/dashboards_routes.py`
  - `app/routes/dashboards_api.py`
  - `app/routes/display_routes.py`
- Primary routes:
  - `/dashboards/*`
  - `/api/dashboards/*`
  - `/display/*`
- Feature flag:
  - `FEATURE_DASHBOARDS_ENABLED`
- Demo relevance: important
- CI relevance: covered by seeded dashboard flow
- Notes:
  - The dashboard UI, API, and display routes should always move together.
  - Static assets and nav entries should remain guarded by the same flag.

### Invoices
- Owner files:
  - `invoices/views/outgoing_views.py`
  - `invoices/views/incoming_views.py`
  - `invoices/views/files_views.py`
  - `invoices/views/assets_views.py`
- Primary routes:
  - `/invoices/outgoing/*`
  - `/invoices/incoming/*`
  - `/invoices/files/*`
- Feature flag:
  - `FEATURE_INVOICES_ENABLED`
- Demo relevance: important
- CI relevance: covered by seeded invoice flow
- Notes:
  - Invoice blueprint loading is intentionally tolerant so the core app can still boot if the subsystem is unavailable.
  - This is a good pattern for other optional subsystems.

### Logging UI
- Owner files:
  - `logging_system/views/logs_view.py`
  - `logging_system/__init__.py`
- Primary routes:
  - `/logs`
  - `/api/log/ui`
- Feature flags:
  - `FEATURE_LOGGING_ENABLED`
  - `LOGGING_ENABLED`
- Demo relevance: secondary
- CI relevance: indirect
- Notes:
  - `FEATURE_LOGGING_ENABLED` controls whether the subsystem is wired into the app at all.
  - `LOGGING_ENABLED` controls operational behavior inside the subsystem after it is enabled.

### PPP Assistant
- Owner files:
  - `app/ai/ppp/__init__.py`
  - `app/ai/ppp/*`
- Primary routes:
  - `/api/ppp/*`
- Feature flag:
  - `FEATURE_PPP_ENABLED`
- Demo relevance: optional
- CI relevance: covered indirectly by feature-flag tests
- Notes:
  - PPP is explicitly non-core for the prototype baseline.
  - New AI-assisted routes should stay behind the same flag unless there is a strong reason to split them.

### PP Mobile Companion
- Owner files:
  - `pp_mobile_companion/backend/app/*`
  - `pp_mobile_companion/mobile_app/lib/*`
  - `scripts/mobile_companion_check.py`
- Primary routes:
  - separate companion backend, currently rooted under `pp_mobile_companion/backend`
  - planned mobile API prefixes:
    - `/auth/*`
    - `/dashboard`
    - `/work-orders/*`
    - `/time-entries/*`
    - `/diary/*`
    - `/trips/*`
- Feature flag:
  - none in main app yet
- Demo relevance: planned
- CI relevance: structural readiness now covered in bootstrap baseline
- Notes:
  - The companion is not yet wired into the main Flask app and should be treated as a parallel deliverable.
  - Until runtime integration exists, the baseline contract is structural: backend skeleton, mobile skeleton, documented entrypoints, and repo-level readiness checks.
  - When companion auth and shared data contracts are integrated with the main app, this module should gain explicit ownership for shared auth/session/API adapters.

## Shared and Cross-Cutting Areas

### Generated CRUD APIs
- Owner files:
  - `app/views/generated/generated_views.py`
- Primary routes:
  - `/api/area*`
  - `/api/budget*`
  - `/api/calendar*`
  - `/api/project*`
  - `/api/user*`
  - and related `/api/*` generated endpoints
- Feature flag: none today
- Demo relevance: low to medium
- CI relevance: indirect
- Notes:
  - Treat these as a shared platform layer rather than a user-facing module.
  - Avoid routing user-facing navigation directly to generated endpoints unless there is a clear ownership decision.

### Workers and Side Effects
- Owner files:
  - `app/app.py`
  - `app/workers/*`
- Trigger surface:
  - background worker startup
  - logging init
  - migrations and startup hooks
- Feature flags:
  - `ENABLE_WORKERS`
  - `ENABLE_LOGGING_INIT`
  - `ENABLE_DB_INIT`
  - `ENABLE_DB_MIGRATIONS`
  - `ENABLE_SOCKET`
- Demo relevance: low
- CI relevance: high risk if startup side effects leak into tests
- Notes:
  - Worker startup, logging init, migrationskörning och socket-init är nu env-styrda så smokecheck och tester kan starta appen utan onödiga startup-sid-effekter.
  - Startup side effects should keep moving out of the critical path for `create_app()`.

## Current Profiles

### Default
- Enabled modules:
  - shell/auth
  - projects/time
  - HR
  - settings/admin/system
  - clients/companies
  - dashboards
  - invoices
  - logging UI
  - PPP
  - PP mobile companion (planned parallel deliverable)

### Slim
- Set via:
  - `FEATURE_PROFILE=slim`
- Disabled modules:
  - dashboards
  - invoices
  - PPP
- Still enabled:
  - shell/auth
  - projects/time
  - HR
  - settings/admin/system
  - clients/companies
  - logging UI
- Intended use:
  - lighter prototype startup
  - lower integration surface during debugging
  - a safer profile when optional UI areas are unstable

## Change Checklist
- Add the route under the correct existing prefix owner.
- Decide whether the route belongs to the core prototype or an optional subsystem.
- If optional, gate blueprint registration, navigation, UI assets, and tests with the same feature flag.
- Update `docs/prototype_roadmap.md` if the module boundary changes the prototype plan.
- Update demo docs if the route affects the recommended walkthrough.
