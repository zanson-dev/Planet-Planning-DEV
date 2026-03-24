# Security Throttle Bucket Policy

Syfte:
- definiera en samlad bucket-policy för `consume_request_throttle`
- ge en konsekvent namngivning per route-klass
- göra throttling-beteendet enklare att granska och utöka

Datum: 2026-03-23

## 1) Standardformat

Bucket-namn ska följa:
- lowercase
- punktseparerat format: `<domain>.<resource>.<action>`
- inga dynamiska id:n i bucket-namn

Exempel:
- `logs.export`
- `clients.reports.export`
- `incoming.pdf.download`
- `admin.users.password`

## 2) Bucket-klasser

| Klass | Mönster | Exempel |
|---|---|---|
| Export | `*.export` | `logs.export`, `hr.employees.export` |
| Fil-view/download | `*.pdf.*` eller `projects.diary.image*` | `incoming.pdf.current`, `projects.diary.image` |
| Admin mutation | `admin.*` | `admin.roles.create`, `admin.users.roles` |
| Dashboard mutation | `dashboards.*` | `dashboards.create`, `dashboards.import` |
| Incoming invoice mutation | `incoming.*` | `incoming.upload`, `incoming.approve` |
| Projekt-operationsupload | `projects.*` | `projects.diary.image_upload` |

## 3) Standardgränser (nuvarande runtime)

Nuvarande throttle-anrop använder appens globala värden:
- `REQUEST_THROTTLE_MAX_ATTEMPTS`
- `REQUEST_THROTTLE_WINDOW_SECONDS`
- `REQUEST_THROTTLE_LOCKOUT_SECONDS`

Policy:
- alla nya abuse-känsliga routes ska alltid få en explicit bucket
- bucket ska loggas i `security.request_throttled` payload
- `Retry-After` ska returneras på blockerade försök

## 4) Klassning för nya routes

När ny route läggs till:
1. klassificera route enligt tabellen ovan
2. välj bucket enligt `<domain>.<resource>.<action>`
3. koppla route till `consume_request_throttle`
4. logga blockering som `security.request_throttled`
5. lägg regressionstest för minst en representativ route i klassen

## 5) Out-of-scope för bucket-throttle

Read-only admin/list/detail-vägar utan export/download räknas normalt som out-of-scope för route-throttle i denna policy, och skyddas i stället av:
- authz-gates
- audit/deny-loggning
- central säker felhantering

## 6) Spårbar koppling

Relaterade dokument:
- `docs/security_gaplist.md`
- `docs/security_route_inventory.md`
- `docs/security_production_hardening.md`
