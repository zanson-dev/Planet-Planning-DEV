# Security Tenant / Scope Inventory

Syfte:
- ge en samlad inventering av tenant-/scope-kontroller per route-klass
- markera varje klass som `klart`, `delvis` eller `out-of-scope` i nuvarande demoarkitektur
- dokumentera beslutad prioriteringsordning for ownership/resource-scope-gates

Datum: 2026-03-23

## 1) Arkitekturantagande

Nuvarande app ar i praktiken single-tenant i standarddemon:
- ingen generell `tenant_id`-modell finns genomgaende i domantabeller/routing
- huvudsaklig accessmodell ar login + roll/permission-gates
- tenant-grans markeras darfor som `out-of-scope` dar domanen inte explicit modellerar org/tenant

## 2) Inventering per route-klass

| Route-klass | Primar gate | Scope-/ownership-kontroll | Status |
|---|---|---|---|
| Dashboard API (`/api/dashboards*`, `/api/widgets*`, `/api/display-routes*`) | `login_required` + `PermissionsService` | `can_view` / `can_edit` / `can_share` + owner/ACL | `klart` |
| Incoming invoices (`/invoices/incoming/*`, `/invoices/files/incoming/*`) | `login_required` + role-gate | `IncomingWorkflowStore.can_view_incoming` / `can_act_on_incoming` | `klart` |
| Admin mutation/read (`/admin/*`) | `ADMIN`-gate | global admin-yta, ingen tenantmodell | `out-of-scope` |
| Generated CRUD API (`/api/*` fran generated blueprints) | `before_request` admin-only | global metadata-/adminyta, ingen tenantmodell | `out-of-scope` |
| Economy/System settings (`/settings/economy/*`, `/system/*`) | `ADMIN`-gate | global drift-/adminyta, ingen tenantmodell | `out-of-scope` |
| Projektdoman (`/projects/active/*` + legacy `/project/*`) | `login_required` + delvis admin/manager | explicit ownership/resource-scope-gate pa projekt- och projektbundna child-resurser | `klart` |
| Gantt API (`/api/gantt/*`) | `login_required` | explicit scope-gate for `project_id` och `task_id -> project_id` | `klart` |
| Outgoing invoices (`/invoices/outgoing/*`, `/invoices/files/outgoing/*`) | `login_required` + role gate | explicit project-bound ownership/resource-scope-gate per invoice | `klart` |
| CRM/Clients/Companies (`/clients*`, `/companies*`, `/api/clients*`) | `login_required` + permission-gates | global dataset i demo, ingen tenant-/owner-gate per kundpost | `out-of-scope` |
| HR page/API (`/hr/*`, `/api/hr/*`) | `login_required` + permission-gates | ingen explicit tenantmodell; personscope styrs framst av permissionniva | `out-of-scope` |
| PPP API (`/api/ppp/*`) | sessionkontext + intern command/permission-logik | explicit project-scope-gate for projektbundna kommandon med krav pa project_id | `klart` |

## 3) Klara scope-kontroller (nyckelstallen)

- Dashboard-resurser:
  - `app/routes/dashboards_api.py`
  - `app/services/permissions_service.py`
- Incoming-invoice-scope:
  - `invoices/views/incoming_views.py`
  - `invoices/views/files_views.py`
  - `invoices/models/workflow.py`
- Projektdoman + gantt wave 1:
  - `app/views/projects/project_views.py`
  - `app/views/projects/project_enterprise_read_routes.py`
  - `app/views/projects/project_enterprise_mutation_routes.py`
  - `app/views/projects/project_enterprise_routes.py`
  - `app/views/projects/project_ops_routes.py`
  - `app/views/projects/project_time_routes.py`
  - `app/views/projects/project_diary_routes.py`
  - `app/views/projects/project_time_diary_routes.py`
  - `app/views/projects/project_issue_deviation_routes.py`
  - `app/views/projects/project_schedule_task_routes.py`
  - `app/views/projects/project_budget_routes.py`
  - `app/views/projects/project_cost_estimate_routes.py`
  - `app/views/projects/project_finance_routes.py`
  - `app/views/api/gantt_views.py`
  - `tests/test_security_authorization.py`
- Outgoing invoices wave 2:
  - `invoices/views/outgoing_views.py`
  - `invoices/views/files_views.py`
  - `app/views/projects/project_views.py`
  - `tests/test_security_authorization.py`
- PPP API wave 3:
  - `app/ai/ppp/__init__.py`
  - `app/ai/ppp/permissions.py`
  - `app/views/projects/project_views.py`
  - `tests/test_security_authorization.py`

## 4) Beslut 2026-03-23: prioritering for `delvis`-klasser

Foljande beslut ar taget for nasta implementeringssteg:

1. **Wave 1 (forst ut): Projektdoman + Gantt API** (`klart 2026-03-23`)
   - Motiv: hog mutationsfrekvens, samma `project_id`-modell, storst riskreduktion per insats.
   - Mal: införa en gemensam resource-scope-gate for projektbundna mutationer.
2. **Wave 2: Outgoing invoices** (`klart 2026-03-23`)
   - Motiv: tydlig koppling till projekt och ekonomiflode, behov av konsekvent project-bound access.
   - Mal: knyta invoice-mutationer till project-scope i stallet for enbart rollgate.
3. **Wave 3: PPP API** (`klart 2026-03-23`)
   - Motiv: routeytan ar redan whitelist-styrd och delvis read-only, men scope till aktuell vy/projekt ska hardas.
   - Mal: krava explicit projektkontext for projektbundna kommandon.

Notering:
- `out-of-scope`-klasser i denna inventering fortsatter vara out-of-scope tills demoarkitekturen byter till explicit multi-tenant/record ownership-modell.

## 5) Slutsats

Inventeringen ar samlad och beslut om nasta ownership/resource-scope-prioritering ar dokumenterat.

Nuvarande status:
- tenant-boundary ar i huvudsak `out-of-scope` i single-tenant demo
- explicit resurs-scope ar `klart` for dashboards, incoming invoices, projektdoman, gantt API, outgoing invoices och PPP API
- kvarvarande scope-forbattringar ligger utanfor nuvarande wave-plan och blir nasta beslutspunkt vid behov
