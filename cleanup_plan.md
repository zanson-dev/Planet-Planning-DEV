# HR Refactor Cleanup Plan

## Current Structure (Inventory)
- App entry: `app/app.py` (app factory + blueprint registration + DB lifecycle)
- Blueprint registry: `app/scaffold/blueprints.py`
- Views (Flask routes):
  - Auth: `app/views/auth/auth_views.py`
  - Admin: `app/views/admin/admin_views.py`
  - Projects: `app/views/projects/project_views.py`, `app/views/projects/projects_views.py`
  - Team: `app/views/team/team_views.py`
  - Clients: `app/views/clients/client_views.py`
  - Settings/System: `app/views/settings/settings_views.py`, `app/views/system/system_views.py`
  - Legacy adapter routes: `app/views/legacy/legacy_routes.py`
  - Generated CRUD APIs: `app/views/generated/generated_views.py`
  - Misc API: `app/views/api/api_views.py`
- Templates (selected):
  - Auth: `app/templates/auth/login.html`, `app/templates/auth/register.html`
  - Admin: `app/templates/views/admin_roles.html`, `app/templates/views/admin_permissions.html`, `app/templates/views/admin_users.html`
  - Layout: `app/templates/layout.html`, `app/templates/scaffold_shell.html`, partials in `app/templates/partials/`
- Static assets (selected):
  - Admin JS: `app/static/js/admin_roles.js`, `app/static/js/admin_permissions.js`, `app/static/js/admin_users_inline.js`
  - Theme/blocks: `app/static/css/base.css`, `app/static/css/blocks/*.css`
- Services/DAO:
  - Auth/user: `app/services/user_service.py`, `app/dao/user_dao.py`
  - Permissions: `app/services/permissions_service.py`
  - Generated DAOs: `app/dao/generated_daos.py` (role/permission/user_role_map)

## Existing Auth / RBAC
- Auth flow: session-based login in `app/views/auth/auth_views.py` using `utils.auth.login_required`.
- Roles/permissions data tables exposed via generated endpoints:
  - `/api/role`, `/api/permission`, `/api/permission_group`, `/api/role_permission_map`, `/api/user_role_map`.
- Admin UIs: `admin_roles.html`, `admin_permissions.html`, `admin_users.html` + matching JS.
- Roles used in code via `scaffold.permissions.user_roles()` and `services/permissions_service.py`.

## Legacy Endpoints That Must Stay Compatible
- Auth routes: `/auth/login`, `/auth/register`, `/auth/logout`
- Admin pages: `/admin/roles`, `/admin/permissions`, `/admin/users`
- Generated APIs:
  - `/api/role`, `/api/permission`, `/api/permission_group`, `/api/role_permission_map`, `/api/user_role_map`, `/api/user`
- Any existing JSON shape consumed by `app/static/js/admin_roles.js`, `app/static/js/admin_permissions.js`, `app/static/js/admin_users_inline.js`.

## Plan for Refactor
1) Create new HR module structure under `app/` (blueprints, services, dao, models, utils) while preserving current behavior.
2) Move replaced legacy views/routes/templates into `/_old/` and keep them untouched.
3) Build a legacy adapter blueprint that keeps old URL paths stable while delegating to new services.
4) Incrementally replace admin/auth pages with new BEM UI while preserving payload shape and functionality.
5) Add tests that hit legacy endpoints to prevent regressions.

