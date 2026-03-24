# Security CSRF Route Inventory

Syfte:
- dokumentera tackning for state-changing routes
- markera route-klasser som `klart`, `delvis` eller `out-of-scope`
- visa vilka restpunkter som faktiskt aterstar efter CSRF-hardening

Datum: 2026-03-23

## 1) Metod

Inventeringen bygger pa genomgang av:
- route-deklarationer med state-changing metoder (`POST`, `PUT`, `PATCH`, `DELETE`)
- faktisk anvandning av `validate_csrf()` i respektive handler
- klassning av read-only POST-specialfall

## 2) Tackning som ar klar

Foljande route-klasser har konsekvent CSRF-kontroll i muterande floden:

| Route-klass | Exempel | Status |
|---|---|---|
| Auth-former | `/auth/login`, `/auth/register` | `klart` |
| Admin-mutationer | `/admin/roles/*`, `/admin/perms/*`, `/admin/users/*` | `klart` |
| Dashboard-mutationer | `/api/dashboards*`, `/api/widgets*`, `/api/display-routes*`, permissions-mutationer | `klart` |
| Projekt karnmutationer | `/projects/active/create`, `/projects/active/<pid>/update`, `/projects/active/<pid>/delete`, dokument/procurement/production/risks | `klart` |
| Project finance mutationer | `/projects/active/<pid>/budget/*`, `/cost-estimate/*`, invoice-approvers | `klart` |
| Project ops / task API (legacy `/task`) | schema/task/diary/issues/deviation mutationer | `klart` |
| HR klassiska formular | `/hr/employees`, `/hr/cases`, `/hr/onboarding`, `/hr/leave`, `/hr/time` (POST) | `klart` |
| HR API mutationer | `/api/hr/*` (`POST/PUT/DELETE`) | `klart` |
| CRM HTML/fetch-mutationer | `/clients/*`, `/companies/*`, `/contracts/*`, `/contacts/*`, opportunities/settings | `klart` |
| Clients API mutation | `/api/clients/` (POST) | `klart` |
| Gantt API mutationer | `/api/gantt/project/<id>/tasks`, `/api/gantt/task/<id>`, reorder/predecessors | `klart` |
| PPP API mutationer | `/api/ppp/message`, `/api/ppp/suggestions`, `/api/ppp/feedback` | `klart` |
| Settings/system/economy mutationer | `/api/settings`, `/system/api/timers/*`, `/settings/economy/*` | `klart` |
| Invoices mutationer | `/invoices/incoming/*` POST mutationer, `/invoices/outgoing/*` POST mutationer | `klart` |
| Display PIN-post | `/display/<route_slug>` (PIN-POST) | `klart` |

## 3) Restlista

Kvarvarande status i denna inventering:

| Route-klass | Exempel | Klassning |
|---|---|---|
| Generated CRUD mutationer (admin-only) | `/api/area*`, `/api/project*`, `/api/customers*`, m.fl. | `out-of-scope` i nuvarande demo, men bor hardas om ytan anvands skarpt |

Notering:
- Legacy `/project/*`-mutationer gar via samma handlers som `/projects/active/*` och foljer darmed samma CSRF-status.
- `POST /api/widgets/data` klassas som read-endpoint (dataupplosning), inte mutation.

## 4) Explicit out-of-scope i denna inventering

- read-only GET-vagar
- `GET /auth/logout` (state-changing via session clear men inte form/API-mutation i denna klassning)

## 5) Slutsats

CSRF-restgapen for project finance, HR pages/API, gantt/clients API och PPP API ar nu stangda.
Nasta beslutspunkt i security-sparet ar ownership/resource-scope-gates for `delvis`-klasser enligt `docs/security_tenant_scope_inventory.md`.
