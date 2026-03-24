# Security Route Inventory (Download / Export / Admin)

Syfte:
- ge en explicit inventering av kvarvarande download/export/admin-specialfall
- markera varje väg som `klart` eller `out-of-scope` för throttle/audit
- stänga restpunkten i Fas 8 kring route-inventering

Datum: 2026-03-23

## Scope

Denna inventering täcker:
- filnedladdning och exportsvar
- admin-mutationer under `/admin/*`
- läs-vägar i samma ytor som medvetet inte throttlas

## 1) Download / Export Routes

| Route | Bucket | Throttle | Audit (`security.request_throttled`) | Status |
|---|---|---|---|---|
| `/logs/export` | `logs.export` | Ja | Ja | `klart` |
| `/hr/employees/export` | `hr.employees.export` | Ja | Ja | `klart` |
| `/clients/reports/export.csv` | `clients.reports.export` | Ja | Ja | `klart` |
| `/invoices/files/outgoing/<id>/current` | `outgoing.pdf.current` | Ja | Ja | `klart` |
| `/invoices/files/outgoing/<id>/version/<v>` | `outgoing.pdf.version` | Ja | Ja | `klart` |
| `/invoices/files/incoming/<id>/current` | `incoming.pdf.current` | Ja | Ja | `klart` |
| `/invoices/files/incoming/<id>/version/<v>` | `incoming.pdf.version` | Ja | Ja | `klart` |
| `/invoices/files/incoming/<id>/download` | `incoming.pdf.download` | Ja | Ja | `klart` |
| `/projects/active/diary/image/<id>` (GET) | `projects.diary.image` | Ja | Ja | `klart` |

## 2) Admin Mutation Routes

Alla muterande admin-routes ligger under throttle + audit i aktiva modulerna `app/views/admin/admin_role_permission_mutation_routes.py` och `app/views/admin/admin_user_mutation_routes.py` (med `app/views/admin/admin_mutation_routes.py` som kompatibilitetswrapper):

- `admin.roles.create`
- `admin.roles.update`
- `admin.roles.permissions`
- `admin.permission_groups.create`
- `admin.permission_groups.update`
- `admin.permissions.create`
- `admin.permissions.update`
- `admin.users.update`
- `admin.users.roles`
- `admin.users.password`

Status: `klart`

## 3) Out-of-scope (medvetet ej throttlade i denna klass)

Följande är read-only/admin-läsning och markeras som `out-of-scope` för just download/export/admin-mutation-throttling:

- `/admin/users` (GET)
- `/admin/roles` (GET)
- `/admin/perms` (GET)
- `/logs` (GET)
- `/logs/event/<id>` (GET)
- `/logs/audit/<id>` (GET)

Motivering:
- dessa vägar muterar inte data och är inte export/download-endpoints
- de skyddas i stället av authz-gates (`ADMIN`/permission) och central audit för säkerhetsrelevanta deny-händelser

## 4) Verifieringsyta (tester)

Inventeringen stöds av befintlig regressionsyta:
- `tests/test_logs_security.py` (`logs.export`)
- `tests/test_security_authorization.py` (`hr.employees.export`, `clients.reports.export`)
- `tests/test_invoice_route_security.py` (`incoming.pdf.download`, `outgoing.pdf.current`)
- `tests/test_project_mutation_routes.py` (`projects.diary.image`)
- `tests/test_admin_routes.py` (admin-throttle + audit)

Notering:
- inte varje bucket har en egen dedikerad testfunktion ännu, men samtliga inventerade vägar är kodmässigt kopplade till samma throttle/audit-mönster.
