# Dashboards

## Data Model
- `dashboards`: top-level dashboard metadata and owner.
- `dashboard_widgets`: widget instances placed on a dashboard, with `position_json` and `options_json`.
- `dashboard_permissions`: explicit sharing rules (USER/ROLE/TEAM).
- `display_routes`: kiosk / monitor display routes.
- `dashboard_audit_log`: local audit trail for dashboard mutations.

## Widget Registry
Widgets are auto-registered from `app/services/widgets/*.py`.
Each entry is a dict with:
- `key`, `name`, `category`
- `default_size`
- `config_schema` (simple schema used to validate `options_json`)
- `resolver` (server-side data function)
- `renderer_hint` (client-side renderer)
- `permissions_needed` (permission names, e.g. `PROJECT_VIEW`)

Add a new widget:
1) Create a new file in `app/services/widgets/`.
2) Export a `WIDGETS = [ ... ]` list.
3) Use only safe data sources and internal DB queries.

## Safe Query Builder
Table widgets use a strict allowlist defined in `app/services/widgets_service.py`:
- Only tables in `SAFE_TABLES` are queryable.
- Only columns in the allowlist can be selected.
- Filters and sorting are parameterized and validated.

## Kiosk / Display Routes
- Create display routes from the dashboard builder.
- Visit `/display/<route_slug>` for kiosk mode.
- If `requires_pin` is enabled, visitors must provide a PIN before viewing.

## Permissions
- Owners can view/edit/share by default.
- Shared access is stored in `dashboard_permissions`.
- Widget resolvers can specify `permissions_needed` which are checked against role permissions.

## Seed Data
Use `DashboardsService.seed_defaults(user_id)` to create the sample dashboards and widgets.
You can run the helper script:
`python app/scripts/seed_dashboards.py --user-id 1`
