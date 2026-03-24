# Security Gap List

Levande restlista ovanpa [security.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security.md), [security_production_hardening.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_production_hardening.md), [security_route_inventory.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_route_inventory.md), [security_throttle_bucket_policy.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_throttle_bucket_policy.md), [security_incident_review_routine.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_incident_review_routine.md), [security_tenant_scope_inventory.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_tenant_scope_inventory.md), [security_csrf_route_inventory.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_csrf_route_inventory.md), [security_file_storage_policy.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/security_file_storage_policy.md), [prototype_roadmap.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/prototype_roadmap.md) och [TO-DO.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/TO-DO.md).

Syfte:
- gora kvarvarande sakerhetsarbete konkret och verifierbart
- skilja mellan `klart`, `delvis klart` och `oppet gap`
- ge en tydlig slutlista for nar Fas 8 faktiskt kan markeras som klar

Statusnyckel:
- `Klar`: etablerad i kod och verifierad i test eller baseline
- `Delvis klar`: grund finns, men det finns fortfarande tydliga luckor
- `Oppet gap`: annu inte implementerat eller inte tillrackligt styrt/verifierat

## 1. Authentication & Session

- `Klar`: login throttling och temporar lockout
- `Klar`: session rotation efter login
- `Klar`: logout invalidation och auth/session-audit
- `Klar`: CSRF pa login/register
- `Delvis klar`: cookie-policy ar env-styrd och verifierbar, men `Secure`-cookie ar fortfarande ett driftval snarare an ett hart produktionskrav i lokal baseline
- `Klar`: password reset och email verification ar explicit markerade som framtida demospar

## 2. Authorization

- `Klar`: deny-by-default for HR, generated CRUD, CRM, projekt och exports
- `Klar`: explicita admin/manager/permission-gates audit-loggas
- `Klar`: samlad tenant-/scope-inventering finns i `docs/security_tenant_scope_inventory.md`
- `Klar`: beslut om prioriteringsordning for `delvis`-klasser ar dokumenterat (Wave 1-3)
- `Klar`: Wave 1-3 ar implementerade for projektdoman, gantt API, outgoing invoices och PPP API med explicit ownership/resource-scope-gates dar beslutats

## 3. CSRF & State-Changing Requests

- `Klar`: auth, settings, admin, dashboards, projekt, CRM, legacy `/task`, form-POST-vyer och specialfall
- `Klar`: blockerade CSRF-forsok loggas i kansliga auth- och adminfloden
- `Klar`: samlad restinventering finns i `docs/security_csrf_route_inventory.md`
- `Klar`: identifierade restgap i project finance, HR pages/API, gantt/clients API och PPP API ar tackta

## 4. Input Validation

- `Klar`: incoming invoice upload validerar filnamn, PDF-signatur, MIME, storlek och formularfalt
- `Klar`: HR-dokument validerar metadata server-side
- `Klar`: project diary image upload validerar antal, filnamn, storlek, allowlistad content type och magic-byte-signatur
- `Delvis klar`: vissa aldre formular- och queryvagar saknar annu en dokumenterad allowlist-/schemaoversyn

## 5. File Uploads & Downloads

- `Klar`: invoice PDF view/download throttlas och audit-loggas
- `Klar`: project diary image download throttlas och audit-loggas
- `Klar`: project diary image upload throttlas och valideras
- `Klar`: samlad lagrings-/scanpolicy finns i `docs/security_file_storage_policy.md`
- `Klar`: forsta virus scanning-hook for incoming PDF-floden ar implementerad med karantan + scan och blockeringslogg (`security.upload_blocked` / `security.upload_scan_failed`)

## 6. Rate Limiting & Abuse Protection

- `Klar`: login, dashboard mutationer, invoice uploads/approvals, exports, adminmutationer och vissa downloadvagar
- `Klar`: samlad route-inventering for download/export/adminspecialfall finns i `docs/security_route_inventory.md` med `klart`/`out-of-scope`
- `Klar`: samlad standardpolicy for bucket-klasser och namngivning finns i `docs/security_throttle_bucket_policy.md`

## 7. Secure Error Handling

- `Klar`: central safe error rendering for HTML/API
- `Klar`: request-size-baslinje via `MAX_CONTENT_LENGTH`
- `Delvis klar`: felhanteringen ar centraliserad, men fler domanspecifika undantag kan fortfarande behova stramas upp

## 8. Logging & Auditability

- `Klar`: auth, admin, authorization denials, throttling och flera security-rejections loggas
- `Klar`: blockerade abuseforsok ger bade `429` och audit-spar
- `Klar`: incident-/review-rutin ovanpa retention finns dokumenterad i `docs/security_incident_review_routine.md`

## 9. Secrets & Secure Defaults

- `Klar`: `SECRET_KEY`, debug och driftvarden ar env-styrda
- `Delvis klar`: secure defaults finns, men lokal fallback som `change-me` behover fortsatt tydlig driftavgransning
- `Klar`: separat production-hardening-checklista finns i `docs/security_production_hardening.md`

## 10. Recommended Next Closers

Foljande steg bedoms stanga flest aterstaende sakerhetsluckor med minst implementeringsrisk:

1. Dokumentera och verifiera schema-/allowlist-oversyn for aldre formular- och queryvagar som fortfarande ar markerade `delvis klar`.
