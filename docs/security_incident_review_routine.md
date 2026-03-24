# Security Incident & Audit Review Routine

Syfte:
- definiera en enkel incident-/review-rutin ovanpå befintlig retention-policy
- göra security-loggar praktiskt användbara i drift och demo
- stänga dokumentationsgapet för audit review i Fas 8

Datum: 2026-03-23

## 1) Datakällor

Primära källor:
- `/logs` (admin)
- `/logs/export?kind=event|audit` (JSON/CSV)
- `logging_system/storage/file/event_log.jsonl` (fil-lager i dev)

Nyckelhändelser:
- `security.request_throttled`
- `security.authorization_denied`
- `security.authentication_required`
- `security.csrf_rejected`
- `admin.mutation`

## 2) Operativ rytm

Daglig snabbgranskning (5-10 min):
- filtrera senaste 24h för `security.*`
- kontrollera toppbucketar för throttling
- notera återkommande 401/403/429-mönster per route

Veckovis fördjupning (30-45 min):
- sammanfatta trend per event_type
- granska ovanliga admin-mutationer
- verifiera att retention och export fungerar
- skriv kort reviewnotering i release-/ops-logg

## 3) Trigger för incidentflagg

Flagga incident om något av följande inträffar:
- plötslig ökning av `security.request_throttled` på en enskild route
- upprepade `security.authorization_denied` mot admin- eller exportvägar
- upprepade `security.csrf_rejected` i känsliga flöden
- misstänkt admin-mutation utanför planerat ändringsfönster

## 4) Första respons (runbook light)

1. Bekräfta tidsfönster och berörda routes.
2. Exportera relevanta event-/auditloggar.
3. Isolera actor/IP-mönster från loggdata.
4. Bedöm om temporärt striktare throttle behövs.
5. Dokumentera orsak, åtgärd och uppföljning.

## 5) Rollfördelning

- Incident owner: tech lead eller driftansvarig
- Logggranskare: admin med åtkomst till `/logs`
- Godkännare av ändringsåtgärd: ansvarig för modulen (security/admin/invoices/projekt)

## 6) Retention-koppling

Retention styrs av:
- `LOG_RETENTION_DAYS`

Rutin:
- verifiera värdet vid varje release
- bekräfta att export/arkivering kan köras innan retentiongräns passeras
- säkerställ att åtkomst till exporterade loggar är begränsad

## 7) Scope

Denna rutin är avsiktligt enkel och demo-/SMB-anpassad.
Vid skarp enterprise-drift bör den utökas med:
- automatiska larmregler
- SIEM-integration
- formell incidentklassning och postmortem-process
