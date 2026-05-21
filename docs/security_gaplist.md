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

## 11. First Audit Batch (2026-05-20)

Foljande batch ar nu utpekad for den sista tydliga closern i Fas 8.

- `Delvis klar`: HR page CRUD-formular under `app/blueprints/`
  - `/hr/employees`
  - `/hr/leave`
  - `/hr/time`
  - `/hr/cases`
  - `/hr/onboarding`
  - Motiv: dessa vyer har CSRF, permission-gates och enkel payload-normalisering, men saknar annu dokumenterad schemaoversyn for typer, datum, tillatna statusvarden, faltlangder och tomma/defaultade falt.
- `Klar`: `/hr/documents`
  - Motiv: denna route ar redan hardad med server-side metadata-validering och tackt av `tests/test_input_validation.py`, sa den ingar inte i den sista HR-batchen.
- `Klar`: `/settings/economy?tab=...`
  - Motiv: queryparametern ar explicit boundad till `_ECONOMY_TABS` i `app/views/economy/economy_views.py`.
- `Klar`: `/hr/employees/export?format=...`
  - Motiv: queryparametern faller tillbaka till `csv` och har ett litet explicit grenval i `app/blueprints/employees.py`.
- `Klar`: `/invoices/outgoing/create?project_id=...`
  - Motiv: `project_id` lases som `int` och scope-gatas innan bundle renderas i `invoices/views/outgoing_views.py`.

## 12. Exit Criteria For This Closer

Fas 8 kan flytta denna closer mot `klart` nar:

1. HR page CRUD-formularen ovan antingen har dokumenterad schema-/allowlist-status som `klart` eller uttrycklig demoavgransning som `out-of-scope`.
2. Eventuella kodandringar som behovs for samma batch har regressionsverifiering dar det ar rimligt.
3. `TO-DO.md` och `docs/prototype_roadmap.md` fortsatt pekar pa samma sista security-closer.

## 13. Audit Decision Template

For varje `delvis klar`-route i HR-batchen ska nasta genomgang uttryckligen svara pa:

1. Datatyper:
   - ar numeriska falt, datumfalt och enum-liknande falt tydligt styrda?
2. Allowlist:
   - finns explicit tillatna status-/kategori-/typvarden, eller accepteras fri text?
3. Boundaries:
   - finns rimliga faltlangder, tomvardsregler och fallbackbeteenden?
4. Closure:
   - kan gapet stangas med dokumenterad schemaregel, eller behovs faktisk service-/validatorhardning i kod?

## 14. Current Triage Hypothesis

Den nuvarande arbetsbedomningen ar:

- Troligare `kodhardning forst`:
  - `/hr/leave`
  - `/hr/time`
  - Motiv: datumfalt, timmar och status-/typvarden ar tydligare kandidater for explicit schema-/enumstyrning.
- Troligare `dokumentationsvag eller mindre hardning forst`:
  - `/hr/employees`
  - `/hr/cases`
  - `/hr/onboarding`
  - Motiv: flera falt ar fria text- eller katalogfalt dar forsta steget kan vara att tydliggora boundaries och rekommenderad allowlist innan tyngre validatorlogik byggs.

## 15. First Route Assessments

### `/hr/leave`

- Datatyper:
  - `employee_id` bor styras som positiv integer
  - `start_date` och `end_date` bor styras som ISO-datum
- Allowlist:
  - `leave_type` verkar idag vara fri text och bor fa explicit allowlist eller dokumenterad enumstrategi
  - `status` har implicit fallback `pending`, men bor ha explicit allowlist i stil med `pending` / `approved` / `rejected`
- Boundaries:
  - `reason` verkar idag sakna tydlig langdgrans
  - relationen `start_date <= end_date` bor hardas i kod, inte bara dokumenteras
- Closure:
  - denna route ser ut som `kodhardning forst`

### `/hr/time`

- Datatyper:
  - `employee_id` bor styras som positiv integer
  - `entry_date` bor styras som ISO-datum
  - `hours` bor styras som numeriskt falt med rimligt spann
- Allowlist:
  - inga tydliga enumfalt finns, sa fokus ligger mer pa typstyrning och boundaries
- Boundaries:
  - `hours` bor sannolikt ha min/max-regel och tydlig decimalhantering
  - `notes` verkar idag sakna tydlig langdgrans
- Closure:
  - denna route ser ocksa ut som `kodhardning forst`

### `/hr/employees`

- Datatyper:
  - `first_name`, `last_name`, `department` och `title` ar fria textfalt utan central schemaregel
  - `email` bor atminstone folja enkel e-postnormalisering eller dokumenterad demoavgransning
  - `hire_date` skickas som fri text och bor dokumenteras som ISO-datum om den ska betraktas som styrd
- Allowlist:
  - `status` verkar idag vara fri text i page-vagen, trots fallback `active` i service-lagret
  - `department` och `title` ser mer ut som katalogfalt an harda enums, sa de kan inledningsvis stangas med dokumenterad boundary snarare an strikt allowlist
- Boundaries:
  - inga tydliga maxlangder syns for namn, e-post eller telefon
  - tomma strangar trimmas redan i route-lagret, vilket ar en rimlig demo-baslinje men inte en full schemaregel
- Closure:
  - denna route ser ut som `dokumenterad schemaregel forst`, eventuellt med mindre hardning for `email` och `hire_date`

### `/hr/cases`

- Datatyper:
  - `employee_id` bor styras som positiv integer om kopplingen ska vara verklig och inte bara demo-los
  - `title`, `assigned_to` och `description` ar fria textfalt utan tydliga langdregler
- Allowlist:
  - `status` har fallback `open` men ingen explicit allowlist i page/service-lagret
  - `priority` har fallback `medium` men ingen explicit allowlist i page/service-lagret
- Boundaries:
  - `description` ser ut som faltet med storst risk for obegransad fri text
  - `assigned_to` verkar idag acceptera fri text i stallet for styrd relation eller katalog
- Closure:
  - denna route ser ut som `dokumenterad schemaregel eller mindre hardning forst`; tydligast gap ar enumregler for `status` och `priority`

### `/hr/onboarding`

- Datatyper:
  - `name` och `description` ar rena textfalt utan format- eller langdregler
  - inga numeriska eller datumstyrda falt gor denna route enklare an leave/time
- Allowlist:
  - inga enum- eller statusfalt finns i nuvarande page-vag
- Boundaries:
  - `name` bor sannolikt vara obligatoriskt och ha tydlig maxlangd
  - `description` bor ha dokumenterad langdgrans om mallen ska kunna betraktas som styrd
- Closure:
  - denna route ser ut som `dokumenterad schemaregel forst`, med eventuell liten boundary-hardning om tomma/langa namn tillats i praktiken

## 16. First Closure Split

Utifran nuvarande genomgang ser den sista HR-batchen ut att dela sig sa har:

- `Kodhardning forst`:
  - `/hr/leave`
  - `/hr/time`
  - Motiv: dessa tva vagar har verkliga typ- och relationsregler som bor styras i service-/validatorlogik, inte bara i dokumentation.
- `Dokumenterad schemaregel eller mindre hardning forst`:
  - `/hr/employees`
  - `/hr/cases`
  - `/hr/onboarding`
  - Motiv: dessa vagar domineras av fria textfalt och enklare enum-/boundaryfragor, sa nasta rimliga steg ar att dokumentera avsedd schemaform innan tyngre valideringsarbete prioriteras.



## 17. First Hardening Plan For `/hr/leave` And `/hr/time`

Den forsta kodbatchen i Fas 8 bor nu uttryckligen se ut sa har:

### `/hr/leave`

- Validatorregler:
  - `employee_id` maste parseas som positiv integer
  - `start_date` och `end_date` maste parseas som ISO-datum
  - `start_date` far inte ligga efter `end_date`
  - `leave_type` bor bindas till en liten allowlist eller tydlig demo-enum
  - `status` bor bindas till en liten allowlist som `pending` / `approved` / `rejected`
  - `reason` bor ha tydlig maxlangd
- Implementeringsordning:
  - lagg valideringen i service-/validatorlogik, inte bara i route-lagret
  - returnera tydliga fel for ogiltiga datum, enumvarden och relationsbrott
  - lagg regressionsfall for happy path, ogiltigt datumspann och ogiltiga enumvarden

### `/hr/time`

- Validatorregler:
  - `employee_id` maste parseas som positiv integer
  - `entry_date` maste parseas som ISO-datum
  - `hours` bor parseas som numeriskt falt med dokumenterat min/max-spann
  - `notes` bor ha tydlig maxlangd
- Implementeringsordning:
  - lagg valideringen i service-/validatorlogik innan data skrivs till `hr_time_entry`
  - returnera tydliga fel for ogiltiga timmar eller datumstrangar
  - lagg regressionsfall for happy path, ogiltigt `hours`-spann och ogiltigt datumformat

### Gemensam exitbild

- Forsta hardningsbatchen ar klar nar service-lagret inte langre accepterar fria datum-/numeriska specialfall for dessa tva vagar.
- Route-lagret bor da bara normalisera input och visa validatorfelet, inte aga egen dold schemaregel.
- Efter denna batch kan resterande HR-vagar fortsatt stangas via dokumenterad schemaregel eller mindre boundary-hardning.

## 18. First Regression Matrix For HR Hardening

Nar den forsta kodbatchen for `/hr/leave` och `/hr/time` implementeras bor regressionerna minst tacka:

### `/hr/leave`

- Happy path:
  - giltig `employee_id`, giltiga ISO-datum, tillaten `leave_type`, tillaten `status` och rimlig `reason` ger skapad eller uppdaterad post
- Invalid date relation:
  - `start_date` efter `end_date` ger tydligt validatorfel
- Invalid enum:
  - otillaten `leave_type` eller `status` ger tydligt validatorfel
- Invalid type:
  - icke-numerisk eller negativ `employee_id` ger tydligt validatorfel

### `/hr/time`

- Happy path:
  - giltig `employee_id`, giltigt ISO-datum, tillatet `hours`-spann och rimlig `notes` ger skapad eller uppdaterad post
- Invalid date:
  - ogiltigt `entry_date`-format ger tydligt validatorfel
- Invalid numeric range:
  - negativt eller orimligt stort `hours` ger tydligt validatorfel
- Invalid type:
  - icke-numerisk `employee_id` eller `hours` ger tydligt validatorfel

### Test placement

- Servicenara valideringsfall bor primart landa i en riktad HR- eller input-validation-svit.
- Routenara felrespons kan verifieras med ett mindre antal integrationstester, men service-lagret ska aga huvuddelen av regelfangsten.

## 19. Suggested Test Anchors For First HR Hardening Batch

For att halla implementationen liten men verifierbar bor forsta hardningsbatchen luta sig mot foljande testankare:

- Service-/validatornara regler:
  - lagg nya fall i en riktad HR- eller input-validation-svit snarare an att bara expandera breda route-smoketester
  - malen ar att fanga typfel, enumfel och datumrelationer dar reglerna faktiskt lever
- Route- och baselinekoppling:
  - behall kopplingen till befintlig baseline via `tests/test_input_validation.py` eller narliggande security-svit om route-responsen behover verifieras
  - undvik att lata route-lagret bli primar regelagare i testerna
- Minsta konkreta regressionspaket:
  - `/hr/leave`: happy path, ogiltigt datumspann, ogiltig `leave_type` eller `status`, ogiltig `employee_id`
  - `/hr/time`: happy path, ogiltigt datumformat, ogiltigt `hours`-spann, ogiltig `employee_id` eller icke-numeriskt `hours`

Denna fordelning gor det lattare att senare lyfta samma regler vidare till HR API-vagar utan att duplicera hela testmassan i page-lagret.

## 20. Suggested Concrete Test Names

For att minska startstrackan nar implementationen borjar kan den forsta HR-batchen utga fran foljande namnskiss:

- `test_leave_service_accepts_valid_payload`
- `test_leave_service_rejects_end_date_before_start_date`
- `test_leave_service_rejects_invalid_status_or_leave_type`
- `test_time_service_accepts_valid_payload`
- `test_time_service_rejects_invalid_entry_date`
- `test_time_service_rejects_invalid_hours_range`

Namnen ar avsiktligt servicecentrerade sa att validatorlogiken kan flyttas eller ateranvandas utan att testerna behaver beskriva HTML-route-beteende som primart kontrakt.

## 21. Suggested File Targets For First HR Hardening Batch

Forsta HR-hardningen bor i praktiken borja i dessa filer:

- `app/services/leave_service.py`
  - primar plats for datum-, enum- och boundaryregler i leave-flodet
- `app/services/time_service.py`
  - primar plats for datum-, numerik- och boundaryregler i time-flodet
- `tests/test_input_validation.py` eller nara riktad testsvit
  - naturlig plats for de forsta verifierbara regressionsfallen om en separat HR-svit inte skapas direkt

Målet är att service-lagret äger reglerna först, medan route-lagret bara normaliserar input och återger valideringsfelet.

## 22. Suggested Exit Sequence For First HR Hardening Batch

For att stanga den forsta HR-batchen utan att sprida reglerna for brett bor ordningen vara:

1. `LeaveService`
   - lagg datumrelation, enum- och boundaryregler for leave-flodet
   - verifiera med de tre forsta servicecentrerade leave-fallen
2. `TimeService`
   - lagg datum-, numerik- och boundaryregler for time-flodet
   - verifiera med de tre forsta servicecentrerade time-fallen
3. Route feedback
   - sakerstall att page-lagret visar validatorfel utan att agera egen regelmotor
4. Dokumentationsslutning
   - uppdatera `TO-DO.md` och roadmapstatus nar batchen ar verifierad

Denna sekvens minskar risken att page-lagret far tillfalliga specialregler som senare maste flyttas ned i service-lagret.

## 23. Done Definition For First HR Hardening Batch

Forsta HR-hardningsbatchen kan betraktas som stangd nar foljande ar sant samtidigt:

- `LeaveService` avvisar ogiltig datumrelation, ogiltiga enumvarden och uppenbart felaktig `employee_id`
- `TimeService` avvisar ogiltigt datumformat, ogiltigt `hours`-spann och uppenbart felaktig `employee_id`
- regressionspaketet verifierar happy path plus huvudfelen for bade leave och time
- page-lagret aterger validatorfelet utan att införa separat dold schemalogik
- `TO-DO.md` och roadmapstatus kan flytta batchen fran planerad hardning till verifierad hardning

Detta ar tillrackligt for att stanga den forsta kodbatchen utan att samtidigt behova losa hela resterande HR-ytan.

## 24. First Commit Slice For HR Hardening

For att halla forsta hardningsbatchen liten och verifierbar bor den delas sa har:

- Commit 1: `LeaveService`
  - lagg datumrelation, enum- och boundaryregler
  - verifiera med leave-svitens happy path + huvudfel
- Commit 2: `TimeService`
  - lagg datum-, numerik- och boundaryregler
  - verifiera med time-svitens happy path + huvudfel
- Commit 3: route feedback
  - aterge validatorfel i page-lagret utan att duplicera reglerna

Det som uttryckligen kan skjutas till senare wave ar bredare HR-form-UI, katalogstyrda dropdowns och eventuell harmonisering med framtida HR API-mutationsvagar.

## 25. Explicit Non-Goals For First HR Hardening Batch

Foljdande ligger uttryckligen utanför den forsta HR-batchen:

- storre ombyggnad av HR-page-UI
- katalogtabeller eller centrala enum-register for alla HR-falt
- full samordning mellan page-floden och framtida HR API-mutationsvagar
- bred hardning av `/hr/employees`, `/hr/cases` och `/hr/onboarding` i samma commit-slice

Detta gor att batchen kan stangas pa verklig valideringsnytta i leave/time utan att bli ett generellt HR-refactorprojekt.

## 26. Verification Gate For First HR Hardening Batch

Forsta HR-batchen bor inte markeras som klar forran foljande gate ar passerad:

- leave-sviten passerar for happy path, ogiltig datumrelation och ogiltig enum
- time-sviten passerar for happy path, ogiltigt datumformat och ogiltigt `hours`-spann
- route-lagret visar validatorfelet utan att egna regler laggs ovanpa service-lagret
- `TO-DO.md` och roadmapstatus pekar pa verifierad hardning i stallet for planerad hardning

Gaten ar avsiktligt smal: den fokuserar pa verifierad nytta i leave/time och blockerar inte batchen pa orelaterad HR-polish.

## 27. Assumptions For First HR Hardening Batch

Forsta HR-batchen bygger pa foljande antaganden:

- befintliga `LeaveService`- och `TimeService`-floden kan hardas utan databasmigration
- page-lagret kan fortsatta vara tunt och behover inte ny formulardesign for att visa validatorfel
- verifieringsnyttan sitter framat i service-reglerna, inte i bred HR-UI-ombyggnad

Om nagot av detta visar sig falskt bor batchen brytas om och planeras som egen ny wave i stallet for att pressas in i samma commit-slice.