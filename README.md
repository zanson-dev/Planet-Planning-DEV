# Kalkyl

## Bootstrap

### Recommended setup
- Create or refresh the project environment: `bash scripts/bootstrap.sh`
- Start the app after bootstrap: `bash App.sh --start`
- Run combined local diagnostics: `bash App.sh --doctor`
- Create a local config baseline from the template when needed: `cp .env.example .env`

### Manual setup
- Install dependencies into repo `.venv`: `bash shell/install.sh`
- Run smokecheck: `./.venv/bin/python scripts/smokecheck.py`
- Run companion readiness check: `./.venv/bin/python scripts/mobile_companion_check.py`
- Smokecheck now prints a final warning summary grouped and prioritized by component when `/__health.json` is green but degraded
- Smokecheck retries transient SQLite `OperationalError` a few times before failing the database probe
- Inspect local SQLite health: `./.venv/bin/python scripts/db_repair.py status`
- Rebuild local SQLite from migrations after backup: `./.venv/bin/python scripts/db_repair.py rebuild --yes`
- Run the full verified local baseline: `VENV_SKIP_INSTALL=1 bash scripts/bootstrap.sh`
- Seed demo data: `./.venv/bin/python scripts/demo_data.py seed`
- Check demo data status: `./.venv/bin/python scripts/demo_data.py status`
- Reset only seeded demo data: `./.venv/bin/python scripts/demo_data.py reset`

### Optional feature flags
- App debug mode: `APP_DEBUG=1`
- App secret key: `SECRET_KEY=...`
- Session cookie HTTPS flag: `SESSION_COOKIE_SECURE=1`
- Session lifetime in minutes: `PERMANENT_SESSION_LIFETIME_MINUTES=480`
- Disable default security headers only for debugging edge cases: `SECURITY_HEADERS_ENABLED=0`
- Disable auth-form CSRF validation only for debugging edge cases: `CSRF_ENABLED=0`
- Login throttle threshold before temporary lockout: `LOGIN_MAX_ATTEMPTS=5`
- Login throttle rolling window in seconds: `LOGIN_WINDOW_SECONDS=300`
- Login lockout duration in seconds: `LOGIN_LOCKOUT_SECONDS=300`
- Auth forms under `/auth/login` and `/auth/register` now require a valid server-side CSRF token
- `/api/settings` now also requires a valid CSRF token via `X-CSRF-Token` on state-changing requests
- Admin fetch mutations under `/admin/*` now also require `X-CSRF-Token` when called via `X-Requested-With: fetch`
- Core project fetch mutations under `/projects/active/*` and project detail deviation-toggle now also require `X-CSRF-Token`
- Project operations fetch mutations for issues, deviations, notes, time entries, diary entries, and diary images now also require `X-CSRF-Token`
- Project schedule/gantt mutations for task create/update/delete and reorder now also require `X-CSRF-Token`
- Dashboard mutations under `/api/dashboards*`, `/api/widgets*`, `/api/display-routes*`, and dashboard permission routes now also require `X-CSRF-Token`
- CRM inline updates under `/clients/*/inline-update` and `/companies/*/inline-update`, plus `/system/api/timers/*`, now also require `X-CSRF-Token`
- Legacy `/task/*` routes now require login for reads and manager/admin plus `X-CSRF-Token` for mutations
- Classic HTML POST forms in team, clients, companies, CRM-manage, economy, and admin flows now also require CSRF and receive a hidden `csrf_token` from the shared layout
- Display PIN unlock, incoming/outgoing invoice forms, and `/hr/documents` now also reject missing or invalid CSRF tokens under the same baseline
- Incoming invoice upload now also validates supplier email, amount, currency, due date, filename, and PDF content type server-side; HR documents validate employee ID, file name/path, visibility, and date server-side before DAO writes
- Allow Werkzeug dev server in unsafe mode: `ALLOW_UNSAFE_WERKZEUG=1`
- Feature profile preset: `FEATURE_PROFILE=slim`
- Disable dashboards: `FEATURE_DASHBOARDS_ENABLED=0`
- Disable invoices: `FEATURE_INVOICES_ENABLED=0`
- Disable PPP assistant: `FEATURE_PPP_ENABLED=0`
- PPP now prefers dedicated local env keys: `PPP_LLM_ENDPOINT`, `PPP_LLM_MODEL`, `PPP_LLM_FORMAT`, `PPP_LLM_TIMEOUT_SEC`
- PPP now exposes explicit backend-mediated context/response contracts and sanitizes reply metadata plus suggested commands before returning them to the UI
- Disable logging UI/blueprints: `FEATURE_LOGGING_ENABLED=0`
- Disable client/company modules: `FEATURE_CLIENTS_ENABLED=0`
- Disable background workers during local debugging/tests: `ENABLE_WORKERS=0`
- Disable logging subsystem init during local debugging/tests: `ENABLE_LOGGING_INIT=0`
- Disable automatic DB init entirely: `ENABLE_DB_INIT=0`
- Keep DB file access but skip migrations during app startup: `ENABLE_DB_MIGRATIONS=0`
- Disable Socket.IO init during local debugging/tests: `ENABLE_SOCKET=0`

Example slim profile:
- `FEATURE_PROFILE=slim bash App.sh --start`
- Start with explicit debug config: `APP_DEBUG=1 SECRET_KEY=dev bash App.sh --start`
- Inspect running app processes: `bash App.sh --list`
- Stop both Linux and Windows `run.py` processes for this repo: `bash App.sh --stop`
- Recommended local env template: [.env.example](/mnt/c/Users/sebas/Documents/Code/Kalkyl/.env.example)
- `bash App.sh --list` now also prints health summary and warning count when the app is running
- `bash App.sh --list` also treats leftover Windows `run.py` processes as running state, which helps explain SQLite lock issues in WSL
- `bash App.sh --list` now also prints local DB readability and points to `scripts/db_repair.py rebuild --yes` when SQLite is unhealthy
- `bash App.sh --doctor` combines launcher status, DB repair status and smokecheck in one command
- `bash App.sh --doctor` now returns structured exit codes: `0` ok, `2` DB unreadable, `3` smokecheck failed, `4` no usable Python
- `DOCTOR_SMOKECHECK_BIN` can override the smokecheck runner for scripted diagnostics/tests
- Demo users now get an in-app guidance banner with direct links to the seeded core flows
- Key demo views now also have clearer empty states with next-step actions when project, dashboard, client, company, HR, or outgoing invoice data is missing
- Legendary UI has now started for real with a shared cinematic shell, upgraded header/footer, new design tokens, and premium hero/panel/KPI treatment in the project, dashboard, and client views
- Legendary UI now also reaches deeper into the demo with upgraded project detail, dashboard detail, and PPP assistant surfaces
- Legendary UI now also covers incoming/outgoing invoice detail and the project economy overview, so the financial demo flow follows the same premium shell
- Baseline tests now also verify that demo-admin can reach secondary support views such as contacts, contracts, client economy, system timers, team, and admin users
- Baseline tests now also verify seeded client reports, stage filtering, and CSV export for the client pipeline flow
- Demo data now also seeds one operational project flow with a real issue, deviation, deviation note, time row, and diary entry for the first demo project
- Demo data now also seeds one schedule flow for the first demo project with three gantt tasks and a verified schedule summary/task API
- Demo data now also seeds one budget flow for the second demo project with a verified budget page and project economy overview
- Demo data now also seeds one cost-estimate flow for the second demo project with verified cost-estimate and project-economy output
- Demo data now also seeds one incoming-invoice flow for the second demo project with verified incoming-list and project-economy output
- Baseline tests now also verify a real two-step approval on the seeded pending incoming invoice
- Baseline tests now also verify that economy project mapping can attach a detected pending incoming workflow to the correct demo project
- Baseline tests now also verify that cost-category mapping in economy settings controls the account used by a seeded incoming-invoice approval
- Baseline tests now also verify that economy pricing controls the hourly rate used when creating an outgoing invoice from seeded project time
- Baseline tests now also verify that refactored project mutation routes still handle issue creation/deletion, deviation notes, time entries, and diary entries through real POST/DELETE flows
- Baseline tests now also verify first PAL hardening for PPP: local-only LLM enforcement plus file-sandboxed MCP/Context7 loading inside `app/ai/ppp/`
- PPP baseline tests now also verify backend-mediated context/response contracts plus sanitization of `data_used`, `why`, and suggestion commands
- Baseline tests now also verify PPP command policy: explicit whitelist, read-only defaults, and PAL confirmation text for mutating commands
- PPP now also exposes a backend-controlled status contract to the widget, so the UI can show live PAL policy, local-only LLM posture, and MCP/Context7 availability instead of treating the assistant as a black box
- Baseline tests now also verify explicit session-cookie defaults plus basic security headers on auth routes
- Baseline tests now also verify login throttling after repeated failed auth attempts
- Baseline tests now also verify that HR mutations, exports, and audit views are no longer reachable with login alone and instead require admin or explicit permission mapping
- Generated `/api/*` CRUD blueprints are now admin-gated by default instead of being openly reachable with no server-side authorization
- Client, company, contract, contact, pipeline, and client-settings mutations now require explicit server-side manage permissions or admin role; client report CSV export is no longer login-only
- Core project mutations for create, update, and delete now require manager/admin access instead of plain authenticated access
- Project schedule, budget, and cost-estimate mutations now also require manager/admin access instead of plain authenticated access
- Project mutation flow has started moving out of the oversized route module into `app/services/project_mutation_service.py` as part of the Construction ERP refactor path, and now covers project create/update/delete plus schedule, budget, cost-estimate, time, diary, issue, and deviation mutations while keeping current routes stable
- Project query flow has also started moving into `app/services/project_query_service.py`, which now handles project detail, schedule, logbook, issue/deviation, and economy/budget/cost-estimate read bundles while current templates and routes stay intact
- CRM client/company flow has now also started moving into `app/services/crm_query_service.py` and `app/services/crm_mutation_service.py`, while `/clients` and `/companies` keep their current route contracts
- CRM support flows under `/contracts`, `/contacts`, `/clients/economy`, `/clients/reports`, and `/clients/settings` now also use `app/services/crm_manage_query_service.py` and `app/services/crm_manage_mutation_service.py` while preserving current routes and CSV export behavior
- Economy settings under `/settings/economy` now also use `app/services/economy_query_service.py` and `app/services/economy_mutation_service.py` for pricing, project mapping, cost-category mapping, defaults, and incoming-workflow settings while preserving current route behavior
- Incoming invoice flows under `/invoices/incoming` now also use `app/services/incoming_invoice_query_service.py` and `app/services/incoming_invoice_mutation_service.py` for list/detail bundles, upload/simulate, workflow actions, and approval/accounting mutations while preserving current routes
- Outgoing invoice flows under `/invoices/outgoing` now also use `app/services/outgoing_invoice_query_service.py` and `app/services/outgoing_invoice_mutation_service.py` for list/detail bundles, create-from-project, updates, and send/status mutations while preserving current routes
- Admin flows under `/admin` now also use `app/services/admin_query_service.py` and `app/services/admin_mutation_service.py` for roles, permissions, users, and fetch-based admin mutations while preserving current routes
- System timers under `/system` and user settings under `/api/settings` now also use dedicated query-/mutation-services, so those smaller operational modules follow the same refactor pattern as the larger ERP domains
- HR API flows under `/api/hr` now also use `app/services/hr_api_query_service.py` and `app/services/hr_api_mutation_service.py` for employees, leave, time, documents, cases, onboarding, and audit while preserving current routes and permissions
- HR API routes are now also split so read handlers live in `app/blueprints/hr_api_read_routes.py` and mutations live in `app/blueprints/hr_api_mutation_routes.py`, while `app/blueprints/api.py` remains the compatibility-facing module
- Auth flows under `/auth` now also use `app/services/auth_query_service.py` and `app/services/auth_mutation_service.py` for login, register, logout, throttling, and session orchestration while preserving current routes and security behavior
- Team routes under `/team` and the legacy task API under `/task` now also use dedicated query-/mutation-services and have direct route regression coverage in the baseline
- Generated `/api/*` CRUD routes now also have shared internal helper handling in `app/views/generated/generated_views.py`, and the baseline verifies real admin CRUD behavior on `/api/cache/*` in addition to the authz gate
- The generated CRUD layer now has real internal slices in `app/views/generated/common.py`, `app/views/generated/core_views.py`, `app/views/generated/meta_views.py`, and `app/views/generated/domain_views.py`, while `app/views/generated/generated_views.py` mainly acts as aggregator plus authz gate
- App assembly under `app/scaffold/blueprints.py` is now also split so grouped blueprint registration lives in `app/scaffold/blueprint_registry.py` and shell/root routes live in `app/scaffold/shell_routes.py`
- Legacy project compatibility routes under `app/views/legacy/legacy_routes.py` are now registered from a declarative map and have direct regression coverage in the baseline
- The project route layer is now also split so operations/time/diary/issues/deviations live in `app/views/projects/project_ops_routes.py` and finance/budget/cost-estimate live in `app/views/projects/project_finance_routes.py`, while `project_views.py` remains the compatibility-facing module
- Admin routes are now also split so read handlers live in `app/views/admin/admin_read_routes.py` and mutations live in `app/views/admin/admin_mutation_routes.py`, while `admin_views.py` remains the compatibility-facing module
- CRM manage routes are now also split so read handlers live in `app/views/clients/manage_clients_read_routes.py` and mutations live in `app/views/clients/manage_clients_mutation_routes.py`, while `manage_clients_views.py` remains the compatibility-facing module
- `pp_mobile_companion` is now part of the repo baseline loop via `scripts/mobile_companion_check.py`, which verifies that the separate Flask companion backend and Flutter app skeleton still match the expected structure during bootstrap

### Env Conventions
- Preferred debug key: `APP_DEBUG`
- Legacy `DEBUG` is still accepted for compatibility, but new config should use `APP_DEBUG`
- Preferred server keys: `SERVER_GATE` and `SERVER_PATH`
- Preferred local baseline: copy [.env.example](/mnt/c/Users/sebas/Documents/Code/Kalkyl/.env.example) and adjust only the values you need

## HR System

### Start
- Install dependencies: `bash shell/install.sh`
- Run migrations: `./.venv/bin/python app/database/migrations/migrate.py`
- Start app: `bash App.sh --start`  

### HR Routes
- Dashboard: `/hr`
- Employees: `/hr/employees`
- Leave: `/hr/leave`
- Time: `/hr/time`
- Documents: `/hr/documents`
- Cases: `/hr/cases`
- Onboarding: `/hr/onboarding`
- Audit: `/hr/audit`

### HR API
- `GET/POST /api/hr/employees`
- `PUT/DELETE /api/hr/employees/<id>`
- `GET/POST /api/hr/leave`
- `PUT/DELETE /api/hr/leave/<id>`
- `GET/POST /api/hr/time`
- `PUT/DELETE /api/hr/time/<id>`
- `GET/POST /api/hr/documents`
- `PUT/DELETE /api/hr/documents/<id>`
- `GET/POST /api/hr/cases`
- `PUT/DELETE /api/hr/cases/<id>`
- `GET/POST /api/hr/onboarding`
- `GET /api/hr/audit`

### Legacy Compatibility
- HR legacy routes redirect to the new module:
  - `/hr_management/employees` -> `/hr/employees`
  - `/hr_management/departments` -> `/hr/employees`
  - `/hr_management/attendance` -> `/hr/time`
- Admin role/permission endpoints remain under `/admin/*` and still use the existing tables.

### Permissions
- Existing role/permission tables are reused: `role`, `permission`, `permission_group`, `role_permission_map`, `user_role_map`.
- Use `/admin/roles` and `/admin/perms` to manage them.

### Testing
- Run smokecheck: `./.venv/bin/python scripts/smokecheck.py`
- Run tests: `./.venv/bin/python -m pytest`

## Demo Data

- Seed prototype demo data: `./.venv/bin/python scripts/demo_data.py seed`
- Reset prototype demo data: `./.venv/bin/python scripts/demo_data.py reset`
- Demo login after seed: `demo_admin / password123`
- The demo data flow only manages records created by the script itself via `DEMO` markers.
- Recommended walkthrough: [docs/demo_scenario.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/demo_scenario.md)
- Module and route ownership map: [docs/module_ownership.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/module_ownership.md)

## PP Mobile Companion

- Companion root: [pp_mobile_companion](/mnt/c/Users/sebas/Documents/Code/Kalkyl/pp_mobile_companion)
- Backend starter: [backend](/mnt/c/Users/sebas/Documents/Code/Kalkyl/pp_mobile_companion/backend)
- Flutter starter: [mobile_app](/mnt/c/Users/sebas/Documents/Code/Kalkyl/pp_mobile_companion/mobile_app)
- Repo baseline now verifies the companion skeleton with `./.venv/bin/python scripts/mobile_companion_check.py`
- Companion integration plan: [docs/mobile_companion_integration.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/mobile_companion_integration.md)
- Current intent is to keep the companion in the delivery loop as a parallel product surface, then integrate auth, shared data contracts, and demo support in later roadmap phases
