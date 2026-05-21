# Kalkyl Prototype Roadmap

## Syfte
Målet är att göra projektet maximalt prototypvänligt: snabbt att starta, lätt att demonstrera, säkert att ändra i och enkelt att verifiera efter varje ändring.
Målet är samtidigt att den slutliga demon ska vara slutproduktsnära: den ska kännas som en trovärdig färdig produkt, inte som en intern teknikdemo eller lös prototyp.
Löpande exekveringsordning och aktuella delsteg hålls även i `TO-DO.md` i repo-roten.

Viktigt tillagg 2026-03-20:
- Den slutgiltiga demoversionen ska inte bara ha en existerande PPP-modul bakom feature-flagga, utan en uppdaterad Planet Planner Pal enligt `docs/ppp_update.md`.
- Det betyder att PPP i slutdemon ska vara lokal-only, sandboxad till `app/ai/ppp/`, backend-medierad, read-only by default, whitelist-styrd och tydligt explainable i UI och arkitektur.
- Den slutgiltiga demoversionen ska dessutom bära ett frontendlyft enligt `docs/legendary_ui.md`, där design system, motion och premium-komponenter behandlas som ett eget leveransspår.
- Den slutgiltiga demoversionen får inte betraktas som "klar" förrän säkerhetsspåret enligt `docs/security.md` också är genomfört, verifierat och dokumenterat.
- Den slutgiltiga demoversionen ska bedömas som slutproduktsnära i helhet: stabil drift, sammanhållet UI, trovärdiga flöden, säkerhetsbaslinje och minimalt behov av muntliga förklaringar eller manuella workarounds under demo.
- Den slutgiltiga demoversionen ska dessutom röra sig mot den bevarandeförst-struktur som beskrivs i `docs/construction_erp_refactor.md`, så att appen utvecklas mot ett sammanhållet Construction ERP i stället för fortsatt modulspret.
- Den slutgiltiga demoversionen ska också ta med den nya ytan i `pp_mobile_companion/` i leveransloopen, så att mobilkompanjonen inte driver som separat experiment utan får planerat stöd, verifiering och integrationsväg.

## Nulägesbild 2026-03-20
- Appen går att bygga via `app.app:create_app()` i repoets `.venv`, och databasen migreras upp till version 32.
- Route-ytan är redan stor och täcker projekt, HR, fakturor, dashboard, klienter, företag och PPP/AI.
- Smokecheck finns nu i `scripts/smokecheck.py` och passerar `8/8` checks i aktuell miljö.
- `pytest` är installerat i repoets `.venv`, och baslinjetesterna i `tests/test_employees.py`, `tests/test_leave.py` och `tests/test_rbac.py` passerar.
- Healthchecken `GET /__health.json` är grön lokalt efter fix i `app/scaffold/health.py`.
- CI-workflows i `.github/workflows/` är fortfarande i praktiken placeholders och kör inte en riktig appvalidering.
- Drift- och utvecklingsläge är fortfarande blandade: hårdkodad `SECRET_KEY`, `debug=True`, `allow_unsafe_werkzeug=True` och flera `except Exception: pass`.

## Status 2026-03-20

### Genomfört
- Fas 0 har påbörjats: `.venv` används nu som verifierad runtime för smokecheck och tester.
- Fas 1 har påbörjats: healthcheck är fixad och ingår i smokecheckens kvalitetsgräns.
- Testbootstrap finns nu via `pytest.ini` och `tests/conftest.py`, så tester kan köras direkt från repo-roten.
- Ett standardiserat bootstrap-kommando finns nu via `bash scripts/bootstrap.sh`.
- En riktig CI-baslinje finns nu i `.github/workflows/ci.yml` och kör bootstrap, smokecheck och baslinjetester.
- Första integrationstestet finns nu i `tests/test_app_integration.py` och verifierar `create_app()` samt kritiska routes.
- Baslinjetesterna är nu rena utan warnings i aktuell testkörning.
- Fas 2 är påbörjad via `scripts/demo_data.py`, som nu hanterar `status`, `seed` och `reset` för prototypdata.
- Demo-seed verifieras nu även via `tests/test_demo_auth_flow.py`, som loggar in som demoanvändare och når en skyddad projektvy.
- Demo-seed verifieras nu även via `tests/test_demo_hr_flow.py`, som verifierar HR-översikt och medarbetarlista efter login.
- Demo-seed verifieras nu även via `tests/test_demo_dashboard_flow.py`, som verifierar dashboard-lista och dashboard-detalj efter login.
- Demo-seed verifieras nu även via `tests/test_demo_client_flow.py`, som verifierar klient- och bolagsvyer efter login.
- Demo-seed verifieras nu även via `tests/test_demo_invoice_flow.py`, som verifierar fakturalista och fakturadetalj efter login.
- Demo-seed verifieras nu även via `tests/test_demo_support_views.py`, som verifierar kontakter, kontrakt, klientekonomi, systemtimers, team och användaradmin efter login.
- Ett rekommenderat demo-scenario finns nu i `docs/demo_scenario.md`.
- Första feature-togglarna finns nu för dashboards, invoices, PPP, logging och clients-modulerna.
- PPP finns redan som existerande modul, men är ännu inte roadmap-definierad som slutdemo-klar enligt PAL-specen i `docs/ppp_update.md`.
- En definierad `FEATURE_PROFILE=slim` finns nu som lättviktsprofil ovanpå feature-togglarna.
- Modul- och route-ägarskap finns nu dokumenterat i `docs/module_ownership.md` för scaffold, projekt, HR, klienter/bolag, dashboards, invoices, logging och PPP.
- Workerstart och logging-init går nu att stänga av via env-flaggor i appstarten, vilket används av smokecheck och testfixturer.
- Databasinit och migrationskörning går nu att styra separat via env-flaggor i appstarten.
- Socket-init går nu att stänga av via env-flagga utan att healthcheck eller appstart går sönder.
- Launcher-scripten kan nu bättre upptäcka/stänga kvarvarande Windows-`python.exe` som kör `run.py`, vilket minskar risken för dolda SQLite-lås.
- `SECRET_KEY`, debug-läge och `allow_unsafe_werkzeug` är nu tydligare env-styrda i appstart och `run.py`.
- En dokumenterad `.env.example` finns nu som standardmall för lokal app-, feature- och LLM-konfiguration.
- `APP_DEBUG` är nu tydligt rekommenderad debug-nyckel, medan äldre `DEBUG` fortsatt accepteras som kompatibilitetsalias.
- Kritiska startupfel i logging-init och workerstart loggas nu och exponeras i healthrapporten i stället för att sväljas helt tyst.
- Launcher-status visar nu healthsammanfattning och warning-count när appen körs, så diagnosytan syns direkt i `App.sh --list`.
- Runtime-fallbackar i scaffold badge-beräkning och context-processor syns nu också i den gemensamma warning-ytan i health.
- Smokecheck sammanfattar nu health-warnings separat, grupperat per komponent och prioriterat efter demokritikalitet i sin slututskrift, så degraderingar syns snabbare utan att standardprofilen blir röd.
- Smokecheckens SQLite-probe gör nu begränsade retries vid transienta `disk I/O error`/`OperationalError`, så lokal verifiering blir mindre flakig när SQLite tillfälligt är låst.
- Smokecheck ger nu även en konkret åtgärdshint vid SQLite `disk I/O error`, och launcher-status markerar kvarvarande Windows-`run.py`-processer som faktiskt running state i stället för falskt grönt.
- Ett explicit lokalt DB-repair-flöde finns nu via `scripts/db_repair.py`, som kan diagnostisera och återskapa SQLite-basen från migrationer efter backup.
- Launcher-status visar nu även lokal DB-läsbarhet via repair-verktyget, så SQLite-problem syns direkt i `App.sh --list`.
- En samlad launcher-diagnos finns nu via `App.sh --doctor`, som kör status, DB-kontroll och smokecheck i en sammanhållen väg.
- `App.sh --doctor` har nu tydliga exit-koder per feltyp, så diagnosvägen går att använda i automation och scripts utan att tolka fri text.
- `App.sh --doctor` har nu även verifierad separat exit-kod för smokecheck-fel, så DB- och smokecheck-problem går att skilja åt i automation.
- Seedade demokonton får nu en global demo-banner i UI:t med snabbvägar till kärnflödena, så demonstrationen blir mindre beroende av muntlig guidning.
- Demo-UX är nu påbörjad i kärnflödena med inbyggd guidning i projektlista, projektdetalj, HR-översikt, dashboards, klienter, företag och utgående fakturor.
- Nyckelvyerna börjar nu även få tydligare tomtillstånd, nu i projektlista, projektdetaljens delsektioner, projekttid, projektdagbok, tidöversikt, global tidregistrering, dashboard-lista, klientlista, bolagsvy, HR-översikt, inkommande fakturor, projektets ekonomiöversikt, economy settings-flikar och fakturalista.
- Baslinjeverifiering fungerar med:
  - `./.venv/bin/python scripts/smokecheck.py`
  - `./.venv/bin/python scripts/mobile_companion_check.py`
  - `./.venv/bin/python -m pytest tests/test_feature_flags.py tests/test_app_integration.py tests/test_demo_auth_flow.py tests/test_demo_client_flow.py tests/test_demo_dashboard_flow.py tests/test_demo_hr_flow.py tests/test_demo_invoice_flow.py tests/test_employees.py tests/test_leave.py tests/test_rbac.py`
  - `bash scripts/bootstrap.sh`

### Pågående
- Slutföra Fas 0 genom att standardisera bootstrap/install-flödet så att samma setup fungerar på en ren maskin utan manuell felsökning.
- Hantera kvarvarande lokal SQLite-instabilitet där `planet_planner.sqlite` ibland fastnar i `disk I/O error` även efter att stale `run.py`-processer stoppats.
- Minska drift/dev-blandningen i konfigurationen, främst kring `SECRET_KEY`, debug-läge och launcher-logik.
- Hålla launcher- och stop/list-script synkade mellan WSL och Windows så att driftstatus inte visar falskt grönt.
- Fortsätta flytta kvarvarande driftvärden ur kod och in i dokumenterade env-variabler.
- Hålla `.env.example` synkad med de env-variabler som launchers och appstart faktiskt använder.
- Fortsätta minska antalet parallella env-namn genom att hålla kvar kompatibilitetsalias men dokumentera en rekommenderad standardyta.
- Fortsätta ersätta tysta `except Exception: pass` på kritiska vägar med loggade, observerbara fel.
- Hålla launcher-status, smokecheck och healthrapport synkade så att samma warnings syns i alla tre verktyg.
- Fortsätta förfina smokecheckens warning-sammanfattning så att den pekar ännu tydligare på första åtgärd, nu när komponentprioritering finns på plats.
- Bredda den gemensamma diagnostics-ytan till fler scaffoldnära fallbackar innan arbetet sprids till mer perifera moduler.
- Slutföra Fas 5 genom att fortsätta lägga demo-guidning och tydliga nästa steg i återstående tomtillstånd och sekundära detaljerutor.
- Slutföra Fas 4 genom att bredda CI från baslinje till fler integrations- och flödestester.
- Slutföra Fas 2 genom att bredda seedad demo-data ytterligare vid behov och hålla demo-scenariot synkat med verkliga flöden.
- Slutföra Fas 3 genom att hålla modulägarskap, feature-profiler och route-gränser synkade när nya delar läggs till.
- Starta ett separat PPP-spår för att uppgradera befintlig Planet Planner Pal till PAL-specen i `docs/ppp_update.md` innan slutlig demo-frysning.
- Minska startup-sid-effekter ytterligare, främst kring migrationskörning och andra init-hooks i `create_app()`.
- Minska startup-sid-effekter ytterligare efter socketstyrningen, främst kring övriga init-hooks i `create_app()`.

### Nästa steg
- Reparera eller återskapa den lokala SQLite-basen på ett kontrollerat sätt och verifiera därefter att bootstrap åter går grönt utan manuell processstädning.
- Verifiera att `bash scripts/bootstrap.sh` fungerar på helt ren miljö utan `VENV_SKIP_INSTALL`.
- Hålla demo-scenariot uppdaterat när seedad data eller prioriterade vyer ändras.
- Bredda fas 5-guidningen vidare till fler tomtillstånd och återstående sekundära nyckelvyer.
- Utöka feature-togglarna till fler instabila eller tunga delsystem där det ger tydlig prototypnytta.
- Ta nästa kandidat efter sockets: övriga init-hooks och hårdare konfigurationsseparation i appstarten.

### Nästa steg 2026-05-20 (prioriterad)
- Fas 6: PPP-panelen har nu kompakt defaultläge med lägre visuell dominans och context actions i projektlistan; nästa wave är låst till `project details`, `project documents` och `project reporting`.
- Fas 8: CSRF-restgapen och Wave 1-3 scope-gates är stängda; nästa tydliga closer är schema-/allowlist-översynen för äldre formulär- och queryvägar i `docs/security_gaplist.md`, med HR page CRUD som första auditbatch.
- Fas 8: security-spåret behöver nu en konkret exit-bild där kvarvarande `delvis klar`-vägar antingen får faktisk kodhärdning eller dokumenterad demoavgränsning.
- Fas 9: enterprise-spåret har nu en första vald nästa wave: `documents` ska få tydligare versioner/approvals/release-steg och `production` ska få mer verkligt utförandespår.
- Fas 9: nästa mutationsbatch bör kopplas tydligare till regressions-/kedjetester och referensflödet från kalkyl till produktion och analys.

## Målbild för "prototypvänligt"
- En ny utvecklare ska kunna gå från klonad repo till fungerande demo på under 10 minuter.
- Det ska finnas ett definierat demo-flöde med seedad data för de viktigaste vyerna.
- En smokecheck ska kunna köras lokalt och i CI och tydligt säga vad som är trasigt.
- Appen ska ha förutsägbara feature-flaggor så att AI, workers, seed-data och externa integrationer kan slås av/på utan kodändringar.
- Kritiska fel ska synas direkt i loggning och health endpoints i stället för att tyst sväljas.
- Den slutliga demoversionen ska innehålla en uppdaterad PPP som beter sig som en styrd applikationsintelligens, inte som en fri chatbot.
- Den slutliga demoversionen ska också följa riktningen i `docs/legendary_ui.md`, så att UI:t känns som ett sammanhållet premium-system och inte bara en serie punktvisa förbättringar.
- Den slutliga demoversionen ska också uppfylla säkerhetskraven i `docs/security.md`, så att demon är försvarbar ur access-, sessions-, validerings-, loggnings- och auditperspektiv.
- Den slutliga demoversionen ska vara slutproduktsnära i upplevelse och kvalitet: konsekvent UI, realistiska dataflöden, robusta standardlägen, tydliga tomtillstånd, minimal demo-friktion och inga uppenbara "prototype-only" genvägar i kärnresan.
- Den slutliga demoversionen ska ha en tydlig och dokumenterad väg mot ett enhetligt Construction ERP enligt `docs/construction_erp_refactor.md`, med bevarad legacy där det behövs och utan okontrollerad framework- eller modulspret.

## Referensflöde för slutdemo
Slutdemon ska i sin produktberättelse och roadmapprioritering följa den här kedjan:

1. Anbud/Kalkyl
2. Projekt skapas
3. SAP skapar ekonomisk projektstruktur och kostnadsställen
4. Procore skapar projektarbetsyta för produktion
5. Autodesk ACC kopplar ritningar, modeller och dokument
6. Primavera kopplar huvudtidplan
7. Tid, inköp, UE, ÄTA, avvikelser och produktionsdata flödar tillbaka
8. Datalager / Power BI visar realtidsläge

### Flödeskontroll 2026-03-20
- `Anbud/Kalkyl`: `Delvis klart`
  - Interna motsvarigheter finns redan via `/kalkyl`, budget, cost estimate och economy-spåret.
  - Kvar: tydligare verifierad resa från anbud/kalkyl till faktiskt projektupplägg i demo och roadmap.
- `Projekt skapas`: `Klart internt`
  - Projektskapande finns och är verifierat i app- och säkerhetstester.
- `SAP-ekonomistruktur + kostnadsställen`: `Delvis klart`
  - Intern motsvarighet finns via project economy, project mapping, kontoplan och cost-category mapping.
  - Kvar: uttrycklig SAP-berättelse/integrationsyta för ekonomisk projektstruktur och kostnadsställen.
- `Procore-projektarbetsyta`: `Delvis klart`
  - Intern projektarbetsyta finns redan via projektdetalj, issue/deviation, diary, time och operationsflöden.
  - Kvar: tydlig produktberättelse och eventuell integrationsyta som speglar ett Procore-liknande produktionsworkspace.
- `Autodesk ACC-dokument/ritningar/modeller`: `Delvis klart`
  - En första ACC-liknande dokumentyta finns nu i projektdetaljen och en separat dokumentvy för demo-projekt, med ritning, modell och arbetsdokument kopplade till produktion och tidplan.
  - Kvar: riktiga versioner, approval-flöden, bredare projektkoppling och eventuell extern integrationsyta.
- `Primavera-huvudtidplan`: `Delvis klart`
  - Intern motsvarighet finns via gantt/schema och seedad schedule-baseline.
  - Kvar: tydlig berättelse om huvudtidplan och eventuell integrationsyta mot extern planmotor.
- `Operativ återflödesdata`: `Delvis klart`
  - Tid, avvikelser och delar av ekonomi/invoice-flödet är redan seedade och verifierade.
  - Kvar: inköp, UE, ÄTA och bredare produktionsdata som ett sammanhållet återflöde.
- `Datalager / Power BI`: `Delvis klart`
  - Intern motsvarighet finns via dashboards och ledningsvyer.
  - Kvar: uttrycklig data warehouse/Power BI-berättelse eller integrationsyta i slutdemon.

### Styrning framåt
- Alla nya demo- och roadmapprioriteringar ska kunna placeras in i referensflödet ovan.
- Slutdemon ska inte bara visa isolerade moduler, utan en trovärdig kedja från kalkyl till produktion, återflöde och analys.
- När interna moduler används som ersättning för SAP, Procore, Autodesk ACC, Primavera eller Power BI ska det vara tydligt om de är:
  - intern motsvarighet för demon
  - framtida integrationspunkt
  - redan avsedd extern koppling

## Strukturkomplettering mot `docs/check.md`
För att hålla samma enterprise-struktur som i `docs/check.md` ska roadmapen nu också uttryckligen täcka dessa lager som egna leveransspår, inte bara som indirekta följder av projekt-, ERP- eller UI-arbetet:

- `Integration & Data Platform`
  - API Gateway, iPaaS-/adapterlager, event bus, master data, ETL och integrationsloggning.
- `Documents / Drawings / BIM`
  - Autodesk ACC-liknande dokument-, ritnings- och modellflöde med versioner, godkännanden och projektkoppling.
- `Procurement / Supplier / UE / ÄTA`
  - inköp, leverantörer, underentreprenörer, change orders / ÄTA och relaterat återflöde till projekt och ekonomi.
- `Analytics / Datalager / Power BI`
  - tydlig warehouse-/analytics-berättelse ovanpå dashboards, KPI:er, prognoser och ledningsuppföljning.
- `Identity / Security / Compliance`
  - security-spåret finns redan, men ska också kunna förklaras som enterprise-identitet, åtkomst, loggning, retention och integrationszon enligt målbilden i `docs/check.md`.
- `Field / Mobile / Site mode`
  - `pp_mobile_companion/` ska utvecklas mot en verklig fältyta för platschef, snabb rapportering, foto/checklistor och mobilt arbetsläge i samma struktur som `docs/check.md`.

## Prioriterad roadmap

### Fas 0: Stabil bootstrap
Syfte: få en reproducerbar startmiljö.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: `.venv` är verifierad standardruntime.
- Klar: dokumenterat bootstrap-kommando via `bash scripts/bootstrap.sh`.
- Kvar: ren-maskin-verifiering och hårdare konfigurationsseparation.

- Standardisera en enda rekommenderad interpreter: repoets `.venv`.
- Lägg till ett bootstrap-steg som installerar exakt de Python-paket som krävs för appstart, tester och smokecheck.
- Separera dev/prod/test-konfiguration från kod via `.env` eller `settings.local.json`.
- Flytta hemligheter och driftvärden ur koden, framför allt `SECRET_KEY`.
- Gör worker-start och externa tjänster explicit styrbara via env-variabler.

Klart när:
- `./.venv/bin/python scripts/smokecheck.py` fungerar på ren setup.
- `python -m pytest` fungerar i samma miljö.
- Appstart inte kräver manuella specialfall för interpreter eller lokala maskinspecifika paths.

### Fas 1: Frisk app som standard
Syfte: appen ska vara "grön" utan handpåläggning.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: `GET /__health.json` är grön lokalt.
- Klar: smokecheck verifierar auth, navigation, databas, app factory och health.
- Klar: baslinjeverifieringen är ren från aktuella `datetime.utcnow()`-warnings.
- Kvar: minska tysta felvägar i applikationskoden.

- Fixa `app/scaffold/health.py` eller template-strukturen så att `GET /__health.json` returnerar 200 i standardläge.
- Definiera vilka routes som alltid måste fungera i en demo: `/auth/login`, `/config/navigation`, `/`, `/dashboard`, `/__health.json`.
- Gör navigation, template-fragment och databaschecks till hårda kvalitetsgränser.
- Minska tysta felvägar genom att ersätta kritiska `except Exception: pass` med loggade fel.

Klart när:
- Healthcheck är grön lokalt.
- Smokecheck fångar regressionsfel i navigation, databas och auth-flöde.

### Fas 2: Demo- och seedbarhet
Syfte: projektet ska vara lätt att visa upp.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: `scripts/demo_data.py` ger en samlad entrypoint for `status`, `seed` och `reset`.
- Klar: demo-flodet seedar användare, bolag, klienter, projekt, HR-data, dashboard och en utgaende faktura.
- Klar: demo-flodet seedar nu också kontakter, kontrakt och pipelineposter för klientekonomi/stödvyerna.
- Klar: demo-flodet seedar nu också operativ projektdata för första demoprojektet: issue, avvikelse, avvikelsenotering, tidrad och dagboksanteckning.
- Klar: demo-flodet seedar nu också tidsplansdata för första demoprojektet med tre gantt-aktiviteter och sammanfattning för klart/pagaende/ej startat.
- Klar: demo-flodet seedar nu också budgetdata för andra demoprojektet med totalbudget, budgetposter och koppling till project economy overview.
- Klar: demo-flodet seedar nu också kostnadskalkyl för andra demoprojektet med kostnadsposter kopplade till budget- och project economy-sparet.
- Klar: demo-flodet seedar nu också inkommande fakturaflode för andra demoprojektet med en pending workflow-faktura och en approved/allokerad faktura.
- Klar: demo-seed/reset hanterar nu demoanvandaren robustare via bade username och demo-email, vilket minskar lokala integritetsproblem vid upprepade seed/reset-korningar.
- Klar: reset tar bara bort scriptets egna `DEMO`-markerade poster.
- Klar: demo-användaren verifieras via integrationstestad login till skyddad projektvy.
- Klar: seedad HR-data verifieras via HR-översikt och medarbetarlista efter login.
- Klar: seedad dashboard verifieras via dashboard-lista och detaljvy efter login.
- Klar: seedade klienter och bolag verifieras via respektive listvyer efter login.
- Klar: seedad faktura verifieras via fakturalista och fakturadetalj efter login.
- Klar: seedade kontakter, kontrakt och pipelineposter verifieras nu via sekundära supportvyer efter login.
- Klar: seedade projektoperationer verifieras nu via projektdetalj, issues, avvikelser, avvikelsedetalj, projekttid och projektdagbok efter login.
- Klar: seedad tidsplan verifieras nu via projektschema och task-API efter login.
- Klar: seedad budget verifieras nu via budgetvy och project economy overview efter login.
- Klar: seedad kostnadskalkyl verifieras nu via cost estimate-vy och project economy overview efter login.
- Klar: seedade incoming invoices verifieras nu via inkommande fakturalista och project economy overview efter login.
- Klar: seedad incoming approval verifieras nu via ett verkligt tvastegs-godkannande som flyttar pending workflow till approved i detaljvyn och economy overview.
- Klar: economy project mapping och workflow-installningar verifieras nu via ett verkligt flode dar en detected pending incoming workflow kopplas till ratt demoprojekt och far korrekta approvers.
- Klar: cost category account mapping verifieras nu via ett verkligt incoming approval-flode dar en seedad kostnadskategori styr vilket konto som anvands i den aktiva allokeringen.
- Klar: economy pricing verifieras nu via ett verkligt outgoing invoice-flode dar seedad projekttid far timpris fran economy settings och blir en skapad fakturarad med korrekt total.
- Klar: rekommenderat demo-scenario finns dokumenterat i `docs/demo_scenario.md`.
- Kvar: bredda seedningen till fler centrala vyer vid behov.

- Definiera ett seed-paket för demo: admin-användare, exempelprojekt, gantt-data, HR-data, klienter och minst en faktura in/ut.
- Samla seed-script under en dokumenterad entrypoint, i stället för flera fristående script utan gemensamt flöde.
- Lägg till reset-läge för lokal prototypdatabas.
- Dokumentera ett rekommenderat demo-scenario steg för steg.

Klart när:
- En kommandoväg skapar en demo-databas med realistisk data.
- Alla huvudsakliga moduler går att klicka igenom utan tomma sidor eller manuella SQL-ingrepp.

### Fas 3: Modulgränser och feature toggles
Syfte: göra stora ändringar billigare och säkrare.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: feature-togglar finns för dashboards, invoices, PPP, logging och clients.
- Klar: `FEATURE_PROFILE=slim` stänger av dashboards, invoices och PPP som en definierad prototypprofil.
- Klar: navigation och UI följer nu modulflaggorna i slim profil.
- Klar: `tests/test_feature_flags.py` verifierar att optional modules kan stängas av utan att kärnappen går sönder.
- Klar: modul- och route-ägarskap finns dokumenterat i `docs/module_ownership.md`.
- Klar: workers och logging-init kan nu stängas av via env-flaggor utan att kärnappen går sönder.
- Klar: DB-init och migrationskörning kan nu styras separat via env-flaggor.
- Klar: socket-init kan nu stängas av via env-flagga och healthchecken hanterar det som avsiktligt läge.
- Klar: `run.py` följer nu appens env-styrda debug-, host/port- och Werkzeug-inställningar i stället för hårdkodade värden.
- Klar: launchers läser nu app- och LLM-relaterade nycklar från `.env` via en tydligare standardväg, och `.env.example` dokumenterar baslinjen.
- Klar: gamla `DEBUG`-värden kan fortsatt läsas, men `APP_DEBUG` är nu den dokumenterade standardnyckeln i launchers och appstart.
- Klar: logging-init- och workerstart-fel syns nu i loggning och healthrapport i stället för att tyst sväljas.
- Klar: `App.sh --list` visar nu healthsammanfattning och warnings när servern svarar, och detta verifieras i baslinjetesterna.
- Klar: gemensam runtime-warning-yta täcker nu startup, user settings, navigation-cache, badge-beräkning och scaffold-context.
- Klar: smokecheck skriver nu en separat warnings-sammanfattning när health är grön men degraderad, grupperad per komponent och prioriterad efter demokritiska områden som navigation och databasnära fallbackar.
- Klar: smokecheckens databascheck återförsöker nu kort vid transienta SQLite-lås i stället för att falla direkt på första `OperationalError`.
- Klar: `App.sh --list` markerar nu kvarvarande Windows-`run.py`-processer som running state, vilket gör SQLite-lås tydligare i launcher-statusen.
- Klar: `scripts/db_repair.py` kan nu visa DB-status och göra kontrollerad rebuild av `planet_planner.sqlite` via befintliga migrationer.
- Klar: `App.sh --list` visar nu även DB-status från repair-flödet och kan därmed peka snabbare mot SQLite-rebuild vid lokala miljöfel.
- Klar: `App.sh --doctor` ger nu en enkel entrypoint för launcher-status, DB-status och smokecheck i samma kommandoväg.
- Klar: `App.sh --doctor` returnerar nu strukturerade exit-koder för DB-fel, smokecheck-fel och saknad Python-runtime.
- Klar: smokecheck-fel i `App.sh --doctor` är nu explicit testade, inte bara implementerade.
- Klar: demokonton får nu en global snabbstart i UI:t för Projekt, HR, Dashboards, Klienter/Företag och Fakturor.
- Kvar: PPP-modulen behöver fortfarande uppgraderas från dagens feature-flaggade läge till PAL-specen i `docs/ppp_update.md`, med tydligare sandbox, context contracts, command whitelist och lokal LLM-integration.
- Kvar: utöka togglar till fler delsystem vid behov, främst övriga init-hooks och hårdare konfigurationsseparation.

- Kartlägg vilka moduler som är kärnflöden för prototypen och vilka som är tillägg.
- Sätt feature-flaggor runt PPP/AI, invoices, workers och eventuellt mindre stabila moduler.
- Dokumentera route-ägarskap per modul: projekt, HR, clients/companies, invoices, dashboards, scaffold.
- Isolera appstart från sid-effekter som migrationskörning, workerstart och socket-emits där det går.
- Uppgradera befintlig PPP till PAL-specen: lokal-only drift, sandboxad filåtkomst till `app/ai/ppp/`, backend-medierad safe context, read-only standardläge och explicit command whitelist.
- Håll PPP bakom feature-flagga under implementationen, men behandla den som ett krav för slutlig demo snarare än ett permanent sidospår.

Klart när:
- En minimal demo-profil kan startas utan AI eller bakgrundsjobb.
- Det går att slå av delsystem utan att appen kraschar.
- PPP kan slås av i slim profil, men den fulla demoprofilen innehåller en PAL-uppgraderad PPP enligt `docs/ppp_update.md`.

### Fas 6: PPP PAL Upgrade
Syfte: göra den befintliga PPP-modulen demo-klar enligt PAL-specen.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: PPP finns redan som existerande modul och kan hållas bakom `FEATURE_PPP_ENABLED`.
- Klar: roadmapen kräver nu uttryckligen att slutdemon ska använda en uppdaterad PPP enligt `docs/ppp_update.md`.
- Klar: första PAL-härdningen är nu gjord i kod med PPP-specifik filsandbox, lokal-only LLM-policy och verifiering i `tests/test_ppp_pal.py`.
- Klar: PPP har nu ett explicit command registry med read-only-standard och verifierade PAL-svar för otillåtna eller bekräftelsekrävande kommandon.
- Klar: PPP-contexten har nu ett explicit backend-medierat kontrakt med schema-version, tillåtna top-level keys och read-only/local-only-policy i payloaden.
- Klar: PPP-svar har nu också ett explicit backend-styrt response contract, och LLM-reply/suggestions saneras till whitelistade fält och kommandon innan de lämnar backend.
- Klar: PPP exponerar nu också ett backend-kontrollerat statuskontrakt till widgeten, så panelen kan visa live status för PAL-policy, local-only LLM, MCP och Context7 i stället för att vara en svart låda.
- Klar: PPP-widgeten visar nu också ett operativt PAL-läge med `Operational safeguards`, `Next safe steps` och `Approval lane`, drivet direkt från backend-statusen i stället för bara statisk policytext.
- Klar: PPP-interaktionen visar nu också en riktig approval-lane för bekräftelsekrävande kommandon, med kommando-beskrivning, stopporsak och nästa säkra steg i själva panelen.
- Klar: bekräftade muterande kommandon går nu till ett backend-styrt `execution plan` i stället för att falla vidare till fri LLM-respons, så PPP visar broker mode, authorization och säkra nästa steg innan någon faktisk körning sker.
- Klar: PPP:s bekräftade execution plan bär nu också ett backend-beräknat preview-resultat för säkra muterande kommandon, så panelen visar konkret brokerad påverkan utan att faktiskt ändra data.
- Klar: PPP:s broker-läge visar nu också ett konkret handoff-paket för backendworkflow, så execution plan inte bara beskriver påverkan utan även vad som faktiskt skulle lämnas vidare till operatör eller brokerkö.
- Klar: broker-/handoffspåret i PPP bär nu också ett explicit backend-kontrakt, så kö, target scope, readiness och operatörssammanfattning inte bara är UI-data utan en verifierad brokerstruktur.
- Klar: broker-handoffet i PPP bär nu också approvals, blockeringsorsak och ticket preview, så panelen visar ett verkligt brokerärende i preview-form och inte bara en lös payload.
- Klar: PPP-statusen visar nu också broker lane som en förstklassig del av PAL-läget, så kö, preview-only-läge och broker-sammanfattning syns redan innan ett kommando bekräftas.
- Klar: broker lane i PPP-statusen visar nu också vilka muterande kommandon som faktiskt stöds och vilken approval-kedja de följer, så PAL-läget känns som en riktig operativ kö och inte bara en statustext.
- Klar: PPP:s brokerlager täcker nu mer än ett enda exempelkommando, med separat broker preview för `submit_change_order`, så PAL-spåret börjar spegla verkliga projekt- och ekonomiåtgärder i stället för bara arkivering.
- Klar: execution plan i PPP visar nu också ett backend-styrt broker-resultat med `queued_for_review` eller `held_by_blockers`, så panelen skiljer på preview, handoff och faktiskt brokerutfall utan att köra någon riktig mutation.
- Klar: PPP-statusen visar nu också broker life cycle med köläge och senaste brokerärenden, så PAL-panelen fungerar mer som en operativ review-lane än bara ett policykort.
- Klar: PPP-statusen visar nu också ett enkelt broker history-/auditspår med orsaker till varför tickets hölls eller gick vidare, så review-lanen blir förklarbar även utanför själva execution plan.
- Klar: PPP har nu också ett första verkligt read-only granskningsflöde för projektets dokumentyta, så panelen kan granska ritningar, modeller, approvals och release-beredskap utan att gå via fri LLM eller mutera data.
- Klar: PPP har nu också ett read-only arbetsflödesgranskningsflöde för workflow- och anbudsliknande lägen, så panelen kan flagga blockerare, friktion och nästa säkra steg i pågående review-flöden utan fri LLM eller mutationer.
- Klar: PPP:s read-only dokument- och workflow-granskning verifieras nu också via riktiga `/api/ppp/suggestions`- och `/api/ppp/message`-anrop efter login, så PAL-spåret täcks av mer verkliga användarscenarier än rena agentenhetstester.
- Kvar: faktisk implementation av resten av PAL-specen i backend, UI, policy-lager och bredare verifiering.

Statusnotering 2026-03-23:
- Klar: PAL-spåret har nu också explicit regressionsverifiering för degraded mode vid lokal LLM-otillgänglighet, så fallback-läget blir testbart (`tests/test_ppp_pal.py`).
- Klar: approval flow och broker-resultat är fortsatt verifierade i samma svit, inklusive `awaiting_confirmation`, `held_by_blockers` och `queued_for_review` (`tests/test_ppp_pal.py`).
- Kvar: UI/UX för PPP behöver göras mer diskret och professionell i shellen för att minska visuell dominans utan att förlora explainability.
- Kvar: command-discovery från current view är nu påbörjad via höger-klick/context actions i projektlistan, men behöver breddas till fler prioriterade vyer.

Statusnotering 2026-05-20:
- Klar: PPP-panelens diskreta shell-läge och regressionsskydd finns på plats, så PAL-ytan har lämnat den mest påträngande copilot-känslan.
- Klar: current-view/context actions finns etablerat i projektlistan som första styrda discovery-mönster för säkra PPP-kommandon.
- Klar: nästa wave är nu utpekad till `project details`, `project documents` och `project reporting`, så PPP-spåret har en konkret UI-prioritering i stället för bara generell breddning.
- Klar: action-profilen är nu nedbruten per vy i planeringen: `project details` för review/triage, `project documents` för review/compliance och `project reporting` för review plus broker lane.
- Klar: de första konkreta kommandovalet är nu låst per vy i planeringen: `project details` -> `summarize_project` / `surface_project_risks` / `recommend_next_step`, `project documents` -> `review_project_documents` / `highlight_missing_data` / `recommend_next_step`, `project reporting` -> `review_current_workflow` / `summarize_recent_activity` / broker-discovery för `submit_change_order`.
- Klar: PPP-discovery är nu också grovt klassad per vy som `review` eller `broker`, så PAL-spåret har en tydligare UI-gräns redan i planeringen.
- Klar: första `blocked`-mappningen är nu också definierad i planeringen, där `project details` och `project documents` uttryckligen blockerar `submit_change_order` och `archive_project`, medan `project reporting` bara öppnar broker-lane för `submit_change_order` och visar `archive_project` som blockerad policyyta.
- Klar: första renderingsregeln är nu också låst i planeringen: `review` ska visas som direkt säkra current-view actions, `broker` som separat approval/broker-lane och `blocked` som förklarad men ej körbar policyyta.
- Klar: vy-för-vy-renderingen är nu också konkretiserad i planeringen: `project details` visar bara review/triage-actions, `project documents` visar review/compliance plus blockerad policyyta och `project reporting` visar review plus separat broker-lane för `submit_change_order`.
- Klar: första testankarna för samma PPP-wave är nu utpekade i planeringen: `tests/test_ppp_routes.py` för suggestions/message-flöden och `tests/test_ppp_pal.py` för PAL-policy och broker/renderingnära kontrakt.
- Klar: nästa testnamn är nu också skissade i planeringen: separata fall för `project details`, blockerad policyyta i `project documents` och broker-lane i `project reporting`.
- Klar: första filspåret är nu också låst i planeringen: `tests/test_ppp_routes.py` bär page/API-discovery medan `tests/test_ppp_pal.py` bär policy- och brokerkontrakt för samma wave.
- Klar: den första testnamnstrion är nu också skissad i planeringen: `project details` review-actions, blockerad change-order-yta i `project documents` och broker-lane i `project reporting`.
- Klar: de första assertionsnivåerna är nu också låsta i planeringen: details utan broker, documents med blockerad policyyta och reporting med broker-lane men utan körbar `archive_project`-action.
- Klar: första commit-slicen är nu också låst i planeringen: börja med suggestions/API-discovery i de tre vyerna och håll PAL-policy, brokerkontrakt och större UI-finpolish stabila till nästa wave.
- Klar: PPP wave 1 är nu också explicit avgränsad i planeringen: ingen ny brokerlogik, ingen ny muterande policy och ingen större widget-omlayout i första implementationen.
- Klar: verifieringspunkten är nu också låst i planeringen: wave 1 räknas inte som klar förrän de tre nya discovery-fallen passerar utan att regressa befintliga document/workflow-fall.
- Klar: grundantagandet är nu också låst i planeringen: befintlig PAL-policy och command registry ska räcka utan nya command-identiteter i första implementationen.
- Kvar: bredda samma mönster till de utpekade arbetsytorna och omsätt kommandovalet i faktisk UI-discovery.
- Kvar: omsätt den planerade `review` / `broker` / `blocked`-mappningen i faktisk UI-discovery och regressionsskydd utanför projektlistan.

- Etablera PPP som strikt lokal-only assistent utan internet, externa API:er eller fri filaccess.
- Lås PPP:s filåtkomst till `app/ai/ppp/` och gör all kontext backend-medierad via sanerade payloads.
- Inför tydliga typkontrakt för context building, retrieval, prompt construction, response parsing och command brokering.
- Gör PPP read-only by default och inför explicit command whitelist med nekande standardsvar för otillåtna operationer.
- Uppdatera UI/UX så att PPP upplevs diskret, explainable och icke-påträngande i själva Planet Planner-appens arbetsflöden.
- Lägg till verifiering för PAL-reglerna: feature-flag, local-only-konfiguration, sandboxbegränsning, whitelist-policy och säkra fallback-svar.
- PPP skall vara en assistent som kan läsa igenom dokument och/eller arbetsflöden för att fånga upp eventuella missar eller fel av användaren.
- Användaren skall kunna skicka ett request till PPP att kontrollera t.ex. anbud som arbetas med just nu.

Första leverans 2026-03-20:
- PPP använder nu PPP-specifika LLM-env-vars med lokal-only enforcement.
- MCP- och Context7-konfiguration läses nu bara från PPP-sandboxen i `app/ai/ppp/`.
- PPP-testsviten verifierar blockerad filaccess utanför sandboxen samt blockerade remote-endpoints.
- PPP-testsviten verifierar nu också explicit whitelist-policy, read-only defaults och confirmation-gating för muterande kommandon.
- PPP-testsviten verifierar nu också explicit backend-medierad context contract för vilken sanerad payload agenten får se.
- PPP-testsviten verifierar nu också explicit response contract och sanering av reply-, `data_used`-, `why`- och suggestion-payloads.
- PPP-testsviten verifierar nu också explicit status contract och policy-/statussammanfattning för widgetens PAL-yta.

Klart när:
- Den existerande PPP:n är uppgraderad enligt `docs/ppp_update.md`.
- Slutlig demoprofil visar en PAL-styrd PPP inne i appen utan att bryta slim-profilen eller övriga prototypflöden.
- PPP:s säkerhetsmodell och användningsgränser är dokumenterade och verifierade i baseline eller separat PPP-testsvit.

### Fas 7: Legendary UI System
Syfte: lyfta Planet Planner till ett sammanhållet premium-UI enligt `docs/legendary_ui.md`.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: roadmapen kräver nu uttryckligen att frontendlyftet enligt `docs/legendary_ui.md` ingår i slutdemon.
- Klar: fas 5 har redan etablerat guidning, tomtillstånd och demoorienterad UX i många nyckelvyer.
- Klar: Legendary UI-spåret är nu faktiskt påbörjat i kod via ett gemensamt cinematic shell med nya design tokens, ambient bakgrundslager, premium header/footer och en första sammanhållen hero/panel/KPI-behandling i projekt-, dashboard- och klientvyerna.
- Klar: Legendary UI-spåret täcker nu också projektdetaljen, dashboard-detaljvyn och PPP-panelen, så demon har ett tydligare premiumlager även innanför listvyerna.
- Klar: Legendary UI-spåret täcker nu också incoming/outgoing invoice-detaljerna och projektets ekonomiöversikt, så finansflödet i standarddemon följer samma shell och premiumhierarki.
- Klar: toppnavigationen är nu navigation-driven med premium-flyouts, utility-lager och bättre mobilhierarki i stället för hårdkodad menystruktur.
- Klar: scaffold-shellen har nu tydligare command-center-känsla med uppgraderad sidebar, workspace-topbar och bättre orientering mellan shell, paneler och aktuell sektion.
- Klar: startsidorna för `/dashboard` och `/homepage` fungerar nu som guided-start-ytor med hero, snabbvägar, rekommenderad riktning och bättre introduktion till arbetsytan.
- Klar: settings-, admin- och economy-ytorna använder nu samma `ops-shell`-mönster som kärnflödena, inklusive users-, roles- och permissions-vyerna.
- Kvar: bredare design-systemarbete, motion-system, komponenthärdning och visuell konsistens i fler vyer än dagens första kärnuppsättning.

- Etablera ett riktigt design system med tokens, BEM-namn, modulär CSS och återanvändbara premium-komponenter.
- Lyft navigation, paneler, tabeller, formulär och dashboards till en konsekvent cinematic/premium-nivå.
- Inför mer avsiktlig motion, hover-djup, reveal-sekvenser och responsiva mikrointeraktioner med respekt för `prefers-reduced-motion`.
- Prioritera de vyer som ingår i standarddemon och PPP-flödet, så att UI-lyftet bär både produktdemo och assistentupplevelse.
- Dokumentera UI-principer och komponentstandard så att Legendary UI-spåret inte regressar tillbaka till ad hoc-styling.
- Användare skall kunna använda "Höger-Klick" på datormusen för att visa en lista på möjliga kommandon enligt de som existerar i current view.

Klart när:
- Slutdemon följer riktningen i `docs/legendary_ui.md` i navigation, kärnkomponenter och huvudsakliga demo-vyer.
- UI:t känns sammanhållet som ett design system, inte som punktvisa enskilda förbättringar.

### Fas 8: Security Baseline
Syfte: göra säkerhet till ett slutkrav för prototypen enligt `docs/security.md`.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: roadmapen kräver nu uttryckligen att säkerhetsspåret i `docs/security.md` måste vara slutfört innan prototypen kan räknas som klar.
- Klar: flera grundstenar finns redan delvis på plats via env-styrd appstart, bättre diagnostics, health, doctor, feature flags och PPP:s PAL-härdning.
- Klar: appen har nu en första verifierad security-baseline med explicita session-cookie-defaults, grundläggande security headers på auth-routes, säkrare login-session-init och borttagna debug-utskrifter av lösenordsnära auth-data.
- Klar: login-flödet har nu också verifierad throttling/temporär lockout efter upprepade felaktiga inloggningsförsök, styrt via env-konfigurerade gränsvärden.
- Klar: HR-mutationer, exports och audit-vyer kräver nu inte längre bara inloggning, utan explicit admin- eller permission-gate på serversidan, verifierat i säkerhetstester.
- Klar: de autogenererade `/api/*`-CRUD-blueprints som tidigare var öppet registrerade är nu admin-gatade by default med verifierade `401`/`403`/admin-access-scenarier.
- Klar: klient-, bolags-, kontrakts-, kontakt-, pipeline- och klientinställningsmutationer kräver nu explicita manage-permissions eller admin-roll, och klientrapport-exporten är inte längre bara login-skyddad.
- Klar: projektets kärnmutationer för create, update och delete kräver nu manager/admin-roll i stället för enbart autentisering, verifierat i säkerhetstester.
- Klar: projektets schema-, budget- och cost-estimate-mutationer kräver nu också manager/admin-roll i stället för enbart autentisering, verifierat i säkerhetstester.
- Klar: login- och registerformulären har nu server-side CSRF-tokenvalidering, dolda tokenfält i templaten och regressionsskydd i säkerhetstesterna.
- Klar: första fetch-/JSON-steget för CSRF är nu på plats på `/api/settings`, med server-side tokenvalidering, token i layouten och klientkod som skickar `X-CSRF-Token`.
- Klar: admin-fetch-mutationerna under `/admin/*` kräver nu också giltig CSRF-token på `X-Requested-With: fetch`-vägen, och admin-JS skickar `X-CSRF-Token` från layoutens meta-token.
- Klar: projektets centrala JS-drivna fetch-mutationer för create/update/delete och deviation-toggle kräver nu också giltig CSRF-token, och projektets klientkod skickar `X-CSRF-Token` från layoutens meta-token.
- Klar: projektets operations-API för issues, deviations, deviation notes, tidregistrering, dagbok och dagboksbilder kräver nu också giltig CSRF-token på muterande JSON-/fetch-vägar, och klientkoden för dessa flöden skickar `X-CSRF-Token`.
- Klar: schema/gantt-mutationerna för task create/update/delete och reorder kräver nu också giltig CSRF-token på muterande fetch-/JSON-vägar, och gantt-klientkoden skickar `X-CSRF-Token`.
- Klar: dashboard-buildern och dashboard-API:t kräver nu också giltig CSRF-token på muterande dashboard-, widget-, display-route- och permission-vägar, och dashboardklienten skickar `X-CSRF-Token`.
- Klar: CRM inline-update för klienter/bolag och systemtimer-API:t kräver nu också giltig CSRF-token på muterande fetch-/JSON-vägar, och klientkoden för klienter, bolag, systemtimers och global tidregistrering skickar `X-CSRF-Token`.
- Klar: legacy `/task`-API:t kräver nu också login på läsvägar, manager/admin på mutationer och giltig CSRF-token på state-changing requests, med regressionsskydd i route-testerna.
- Klar: klassiska HTML-formulär i team-, klient-, bolags-, CRM manage-, economy- och adminflödena ligger nu också under samma CSRF-baslinje, och layouten injicerar dold `csrf_token` i POST-former som saknar fältet.
- Klar: specialfallen utanför de vanligaste CRUD-vyerna ligger nu också under samma CSRF-baslinje, inklusive display-PIN, incoming/outgoing invoice-formulär och HR-dokumentflödet, verifierat i säkerhets- och route-tester.
- Klar: nästa inputvalideringssteg är nu på plats för fil- och formulärflöden, där incoming invoice-upload verifierar PDF content type, filnamn, supplier email, amount, currency och due date server-side, och HR-dokument verifierar employee_id, file_name/path, visibility och datum innan skrivning.
- Klar: security headers gäller nu också som verifierad global web-baslinje, inklusive `Content-Security-Policy`, `Cross-Origin-Resource-Policy` och `Origin-Agent-Cluster` på vanliga appytor och inte bara auth-flödet.
- Klar: appen har nu också en första verifierad request-throttle-baslinje för abuse-känsliga mutationer, där dashboard-create/import/duplicate/widget-create och incoming invoice upload/simulate/approve kan rate-limitas per användare/IP med `429` och `Retry-After`.
- Klar: throttlade dashboard- och incoming invoice-försök audit-loggas nu också som `security.request_throttled`, så blockerade abuseförsök blir synliga i efterhand och inte bara returnerar `429`.
- Klar: exportspåret ligger nu också under samma abuse-/audit-baslinje, där `/logs/export`, HR-exporten och klientrapport-exporten kan throttlas per användare/IP med `429`, `Retry-After` och säkerhetsloggning av blockerade försök.
- Klar: invoice-filvägarna för view/download av incoming- och outgoing-PDF:er ligger nu också under samma abuse-/audit-baslinje, med `429`, `Retry-After` och `security.request_throttled` på blockerade försök.
- Klar: projektdagbokens bildstream ligger nu också under samma abuse-/audit-baslinje, med `429`, `Retry-After` och `security.request_throttled` på blockerade försök.
- Klar: projektdagbokens bilduppladdning valideras nu också server-side för tillåten bildtyp, filstorlek, filnamn och max antal filer, och upload-vägen ligger under samma throttle-/audit-baslinje som övriga abuse-känsliga uploadflöden.
- Klar: projektdagbokens bilduppladdning verifierar nu också filsignatur (magic bytes) för tillåtna bildtyper, så uploaden inte längre enbart litar på browserns `content_type`.
- Klar: appen har nu också central säker felhantering för både HTML- och API-ytor, med gemensam safe error rendering för `400/403/404/413/429/500`, JSON-svar på API-vägar och en verifierad request-size-baslinje via `MAX_CONTENT_LENGTH`.
- Klar: adminmutationer för roller, permissions och användare audit-loggas nu också som egna säkerhetshändelser, och blockerade CSRF-försök i adminflödet loggas explicit i stället för att bara returnera fel.
- Klar: adminmutationerna ligger nu också under samma abuse-baslinje som övriga känsliga write-vägar, med rate limiting, `429`/`Retry-After` på fetch-spåret och säkerhetsloggning av blockerade försök.
- Klar: deny-by-default-spåret är nu också bättre auditerbart, där blockerade permission-gates och generated API-gates loggas som `security.authorization_denied` i stället för att bara returnera `401`/`403`.
- Klar: även de explicita rollgaterna i admin-, system-, economy- och projektmodulen audit-loggar nu blockerade försök som `security.authorization_denied`, så både permission- och role-based deny-flöden lämnar samma typ av säkerhetsspår.
- Klar: även autentiseringskrav på skyddade sidor lämnar nu egna säkerhetsspår, där `login_required`-redirects loggas som `security.authentication_required` i stället för att bara skicka användaren till login utan audit trail.
- Klar: auth- och sessionflödet lämnar nu också tydligare säkerhetsspår vid registerfel, lyckad registrering, lyckad sessionsstart efter login och logout, så authkedjan inte bara är skyddad utan också spårbar.
- Klar: även tidigt avvisade authförsök med ogiltig CSRF på login och register loggas nu som säkerhetshändelser, så authkedjan lämnar audit trail även när den stoppas före inloggning eller registrering.
- Klar: en explicit security-gaplista finns nu i `docs/security_gaplist.md`, som bryter ned kvarvarande restpunkter mot `docs/security.md` i verifierbara delsteg i stället för en enda grov slutrad.
- Kvar: stäng de sista konkreta restpunkterna i gaplistan, främst tenant/scope-inventering, CSRF-restinventering och filpolicy för lagringsnamn.

Statusnotering 2026-03-23:
- Klar: `/logs/export` ligger nu också under explicit regressionsverifiering för throttle + audit, inklusive `security.request_throttled` och bucket `logs.export` (`tests/test_logs_security.py`).
- Klar: samlad route-inventering av download/export/adminspecialfall finns nu i `docs/security_route_inventory.md`, inklusive markerade `klart`/`out-of-scope`.
- Klar: samlad bucket-policy för throttling finns nu i `docs/security_throttle_bucket_policy.md`.
- Klar: enkel incident-/review-rutin för auditloggar finns nu i `docs/security_incident_review_routine.md`.
- Klar: dokumenterad production-hardening-checklista finns nu i `docs/security_production_hardening.md` för secrets, secure cookies, HTTPS och log retention.
- Klar: password reset/email verification är nu explicit markerade som framtida demo-spår i säkerhetsdokumentationen.

Statusnotering 2026-05-20:
- Klar: security-spåret är nu nedbrutet i en tydligare restlista via `docs/security_gaplist.md` i stället för en enda diffus slutpunkt.
- Klar: de stora stängarna i Fas 8 är på plats: CSRF-restgap, Wave 1-3 scope-gates, throttle-/auditpolicy, incident-rutin, production-hardening och första virus scanning-hooken.
- Klar: första auditbatchen för den sista closern är nu utpekad i gaplistan, med HR page CRUD-formulär som huvudmål och några redan boundade queryvägar dokumenterade som `klart`.
- Kvar: den sista tydligt dokumenterade closern är schema-/allowlist-översynen för äldre formulär- och queryvägar som fortfarande bara är `delvis klar`.
- Klar: gaplistan har nu också en enkel beslutsmall för hur varje `delvis klar`-route ska bedömas: datatyp, allowlist, boundaries och closure.
- Klar: HR-dokumentflödet är nu tydligare avgränsat utanför sista batchen eftersom metadata-valideringen redan finns verifierad; kvarvarande fokus ligger på HR page CRUD-formulären.
- Klar: gaplistan bär nu också en första triage-hypotes om vilka HR-routes som sannolikt kräver kodhärdning först kontra dokumentationsväg först.
- Klar: första faktiska routebedömning är nu gjord för `/hr/leave` och `/hr/time`, och båda pekar mot kodhärdning före ren dokumentationsstängning.
- Kvar: stängningen av Fas 8 kräver nu att dessa vägar antingen härdas i kod eller markeras med explicit demoavgränsning och exit-kriterier i dokumentationen.

- Kartlägg nuvarande attackyta per modul: auth, admin, HR, projekt, ekonomi, invoices, PPP, file- eller exportflöden och launcher/runtime.
- Etablera en explicit security baseline för server-side validering, deny-by-default authorization, tenant-/scope-kontroller och säkra fallbackar.
- Härda autentisering och sessioner: lösenordshantering, login-throttling, session rotation, logout-invalidation, cookie policy och säkra reset-/återställningsflöden där de finns.
- Säkerställ att alla känsliga mutationer, adminflöden, exports och economy-/approval-vägar har tydliga server-side behörighetskontroller och audit-loggning.
- Inför eller verifiera säker hantering av secrets, CSRF, security headers, felmeddelanden, filuppladdningar, rate limiting och dataskydd där modulerna kräver det.
- Lägg till en verifierbar security-testyta för de viktigaste reglerna, så att säkerhetskraven inte bara dokumenteras utan också fångas i baseline eller separat säkerhetssvit.
- Dokumentera security posture, kända avgränsningar och rekommenderade driftinställningar så att demon går att försvara i en faktisk säkerhetsgranskning.

Klart när:
- Prototypen uppfyller riktningen i `docs/security.md` för auth, authorization, sessioner, input validation, logging/audit och secure defaults.
- Kritiska säkerhetskontroller är verifierade i test, smokecheck, doctor eller separat security-svit där det är rimligt.
- Roadmapen kan inte markera prototypen som slutligt klar förrän Fas 8 är genomförd.

### Fas 9: Construction ERP Refactor
Syfte: styra den befintliga appen mot ett sammanhållet Construction ERP enligt `docs/construction_erp_refactor.md` och `docs/construction_project_structure.md` utan total rewrite.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: roadmapen kräver nu uttryckligen att refactor-spåret i `docs/construction_erp_refactor.md` ingår i slutproduksnära målbilden.
- Klar: `docs/construction_project_structure.md` ingår nu också i refactor-spåret som styrande målbild för hur projekt ska organiseras i enterprise-led.
- Klar: de planeringsdokument som refactor-specen kräver före större omstrukturering finns nu etablerade: `docs/cleanup_plan.md`, `docs/migration_plan.md`, `docs/architecture_target.md`, `docs/legacy_inventory.md`, `docs/ui_unification_plan.md` och `docs/flask_refactor_map.md`.
- Klar: nuvarande app har redan viktiga grundstenar för ett bevarandeförst-spår: application factory, blueprints, feature flags, demo-baslinje, security-baslinje och modulkarta.
- Klar: första faktiska kodrefaktorn enligt spåret är påbörjad genom att centrala projektmutationer och delar av planeringsmutationerna nu är extraherade från `app/views/projects/project_views.py` till en separat serviceyta, medan befintliga routes och legacy-wrapprar fortsatt fungerar.
- Klar: samma serviceyta bär nu också budget- och cost-estimate-mutationerna, så projektdomänens create/update/delete-, schema-, budget- och kalkyl-POST:ar inte längre behöver ligga direkt i den stora route-filen.
- Klar: samma serviceyta bär nu också tidrapportering, dagbok, issues och avvikelser/noteringar, verifierat via en separat route-regressionsyta för de refaktorerade projektoperationerna.
- Klar: projektdomänens query-lager är nu också påbörjat via en separat `project_query_service`, som bär detalj-, schema-, issue-, avvikelse-, tid- och dagboksläsning utan att ändra befintliga routes.
- Klar: samma query-lager bär nu också projektekonomins översikt samt budget- och cost-estimate-vyerna, så större delar av projektdomänens läslogik har lämnat `project_views.py`.
- Klar: CRM-spåret är nu också påbörjat via separata `crm_query_service` och `crm_mutation_service`, som bär klient- och företagslistor, API-läsning, create/update/delete och inline-uppdateringar utan att route-kontrakten ändrats.
- Klar: CRM-spåret omfattar nu också `manage_clients`-delarna via separata query-/mutation-services för kontrakt, kontakter, klientekonomi, rapporter, CSV-export och klientinställningar.
- Klar: economy settings-spåret är nu också påbörjat via separata `economy_query_service` och `economy_mutation_service`, som bär account settings, project mapping, cost-category mapping, pricing och incoming-workflow-inställningar utan att ändra route-ytan.
- Klar: invoice-spåret är nu också påbörjat via separata `incoming_invoice_query_service` och `incoming_invoice_mutation_service`, som bär inkommande fakturalista, detaljvy, upload/simulate, workflow-refresh/override och approval/reject/archive utan att route-kontrakten ändrats.
- Klar: invoice-spåret omfattar nu också utgående fakturor via separata `outgoing_invoice_query_service` och `outgoing_invoice_mutation_service`, som bär lista, create-from-project, detaljvy, uppdatering, PDF/statusflöden och send/simulate/paid/cancel utan att ändra befintliga `/invoices/outgoing/*`-routes.
- Klar: admin-spåret är nu också påbörjat via separata `admin_query_service` och `admin_mutation_service`, som bär roller, permissions, user-admin och fetch-baserade adminmutationer utan att ändra befintliga `/admin/*`-routes.
- Klar: system- och settings-spåren är nu också påbörjade via `system_query_service`, `system_mutation_service`, `user_settings_query_service` och `user_settings_mutation_service`, så timers och `/api/settings` följer samma service-/querymönster som övriga refaktorerade domäner.
- Klar: HR-API-spåret är nu också påbörjat via `hr_api_query_service` och `hr_api_mutation_service`, så `/api/hr/*` för employees, leave, time, documents, cases, onboarding och audit följer samma service-/querymönster utan att route- eller permission-kontrakt ändrats.
- Klar: auth-spåret är nu också påbörjat via `auth_query_service` och `auth_mutation_service`, så login/register/logout, throttling, sessionflöde och auth-logging inte längre behöver ligga direkt i `auth_views.py`.
- Klar: de mindre operativa modulerna för team och legacy task-API är nu också påbörjade via `team_query_service`, `team_mutation_service`, `task_api_query_service` och `task_api_mutation_service`, och har egna route-regressionstester i baslinjen.
- Klar: generated CRUD-spåret är nu uppdelat internt i `app/views/generated/common.py`, core-slices (`core_area_views.py`, `core_budget_views.py`, `core_platform_views.py`), meta-slices (`meta_project_entity_views.py`, `meta_project_catalog_views.py`, `meta_access_views.py`, `meta_identity_views.py`) och domain-slices (`domain_commercial_cost_views.py`, `domain_commercial_customer_views.py`, `domain_operational_issue_views.py`, `domain_operational_site_views.py`), medan `core_views.py`/`meta_project_views.py`/`meta_views.py`/`domain_commercial_views.py`/`domain_operational_views.py`/`domain_views.py` fungerar som kompatibilitetswrappers och `generated_views.py` i huvudsak bara aggregerar blueprints och authz-skydd. Baslinjen verifierar fortsatt admin-CRUD på `/api/cache/*` utöver authz-testen.
- Klar: scaffold-appstarten är nu också delad i registry- och shelllager via `app/scaffold/blueprint_registry.py` och `app/scaffold/shell_routes.py`, så `app/scaffold/blueprints.py` inte längre behöver bära både all blueprint-registrering och shell/root-routes direkt.
- Klar: legacy-kompatibilitetslagret för gamla projektvägar är nu datadrivet i `app/views/legacy/legacy_routes.py` i stället för handskrivet route-för-route, och har egen regressionsyta i baseline.
- Klar: projektdomänens route-lager är nu även splittrat i `app/views/projects/project_ops_routes.py` och `app/views/projects/project_finance_routes.py`, så `app/views/projects/project_views.py` inte längre behöver bära operations-, tid-, diary-, issue-, deviation-, budget- och cost-estimate-routes direkt.
- Klar: projektdomänen har nu också en första explicit `project structure`-yta som samlar corporate context, command structure, lifecycle, WBS-preview och relaterade avtal enligt riktningen i `docs/construction_project_structure.md`.
- Klar: projektdomänen har nu en separat `WBS`-yta som fördjupar previewn till en egen vy för phase, sub area, work package, activity och execution window.
- Klar: projektdomänen har nu en separat `corporate context`-yta som fördjupar bolag, business area, region, department, portfolio, kundram och portföljkoppling till andra projektytor.
- Klar: projektdomänen har nu också en explicit `contract / governance`-yta som lyfter ansvarskedja, kontraktsram och relaterade avtal som egen del av projektstrukturen.
- Klar: projektdomänen har nu också explicita ytor för `procurement`, `production`, `reporting` och `risks`, så leverantörsflöde, genomförande, command center och riskregister är egna delar av projektstrukturen.
- Klar: `risks` är nu också första nya projektslicen med enkel mutation, så riskregistret kan utökas i projektet och inte bara läsas som demo-data.
- Klar: `reporting` börjar nu också konsumera de nya projektslicarna, så nya risker, dokument, change orders och produktionschecklistor kan slå igenom i project command center.
- Klar: `reporting` bär nu också en separat readiness-/release-yta för dokument, produktion och risktryck, så project command center speglar faktisk genomförandeberedskap och inte bara KPI:er och historik.
- Klar: `reporting` bär nu också mobile companion-handoff som del av command center, så fältflödet kan visas i samma ledningsbild som risk, docs, produktion och ÄTA.
- Klar: `production` bär nu också mobile companion-handoff som del av utförandeytan, så arbetsorder- och tidflödet syns i produktionskontext och inte bara i integrations-/reportinglagret.
- Klar: change orders från `procurement` slår nu även igenom i project economy overview, så procurement påverkar inte bara command center utan också den ekonomiska projektberättelsen.
- Klar: riskregistret slår nu också igenom i project economy overview, så ekonomivyn visar både change-bild och aktuell riskbelastning per projekt.
- Klar: produktionschecklistor slår nu också igenom i `quality & safety`, så utförandekontrollerna blir en del av kvalitetsuppföljningen och inte bara av produktionsytan.
- Klar: `WBS` slår nu också igenom i planeringsytan, så tidsplanen visar samma work package-struktur som project structure och WBS-vyn.
- Klar: projektdomänen har nu också en explicit `resources`-yta som lyfter bemanning, maskiner och material som egen del av projektstrukturen.
- Klar: projektdomänen har nu också en explicit `quality & safety`-yta som samlar issues, avvikelser och safety-noteringar som egen del av projektstrukturen.
- Klar: `quality & safety` är nu också muterbar via quality-observationer, och nya observationer slår igenom i reporting som en egen aktivitetssignal.
- Klar: `resources` är nu också muterbar via resource requests, och nya requests slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `contract` är nu också muterbar via contract decisions, och nya beslut slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `corporate` är nu också muterbar via corporate signals, och nya signaler slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `wbs` är nu också muterbar via manuella entries, och nya WBS-entries slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `project structure` är nu också muterbar via lifecycle-signaler, och nya signaler slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `project structure` är nu också muterbar via command-signaler, och nya signaler slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `project structure` är nu också muterbar via owner/status-overrides per command-domän, och nya overrides slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `project structure` är nu också muterbar via lifecycle stage status-overrides per steg, och nya overrides slår igenom i reporting som KPI/readiness/aktivitetssignal.
- Klar: `reporting` är nu också muterbar via manuella reporting-signaler, och nya signaler slår igenom i KPI/readiness/recent activity i samma command center.
- Klar: `schedule` är nu också muterbar via manuella planning-signaler, och nya signaler slår igenom i reporting som KPI/readiness/recent activity.
- Klar: `procurement` är nu också breddad med manuella supplier/UE-signaler, och nya signaler slår igenom i reporting som KPI/readiness/recent activity.
- Klar: `project economy overview` bär nu även supplier/UE-signal-mått per projekt (inkl. open count), så procurement syns tydligare i ekonomiuppföljningen.
- Klar: `production` bär nu även supplier/UE-signaler från procurement (inkl. open count), så operativ uppföljning syns i genomförandeytan och inte bara i procurement.
- Klar: `quality` bär nu även supplier/UE-signaler från procurement (inkl. open count), så kvalitetsuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `risks` bär nu även supplier/UE-signaler från procurement (inkl. open count), så riskuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `schedule` bär nu även supplier/UE-signaler från procurement (inkl. open count), så planeringsuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `resources` bär nu även supplier/UE-signaler från procurement (inkl. open count), så resursuppföljningen speglar samma operativa leverantörssignaler.
- Klar: adminspåret är nu även splittrat i `app/views/admin/admin_read_routes.py` och `app/views/admin/admin_mutation_routes.py`, så `app/views/admin/admin_views.py` inte längre behöver bära både läs- och muteringsroutes direkt.
- Klar: CRM-manage-spåret är nu även splittrat i `app/views/clients/manage_clients_read_routes.py` och `app/views/clients/manage_clients_mutation_routes.py`, så `app/views/clients/manage_clients_views.py` inte längre behöver bära både läs-, export- och muteringsroutes direkt.
- Klar: HR-API-spåret är nu även splittrat i `app/blueprints/hr_api_read_routes.py` och `app/blueprints/hr_api_mutation_routes.py`, så `app/blueprints/api.py` inte längre behöver bära alla `/api/hr/*`-handlers direkt.
- Klar: projektdomänens enterprise-routes för `resources`, `production`, `risks`, `quality` och `reporting` är nu även splittrade till `app/views/projects/project_enterprise_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens enterprise-routes för `structure`, `corporate`, `wbs` och `contract` är nu även splittrade till `app/views/projects/project_structure_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens procurement-routes för `view/create/supplier` är nu även splittrade till `app/views/projects/project_procurement_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens schedule-routes för `view/create` är nu även splittrade till `app/views/projects/project_schedule_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens documents-routes för `view/create` är nu även splittrade till `app/views/projects/project_documents_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens details-routes för `project details` och `invoice approvers` är nu även splittrade till `app/views/projects/project_details_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens economy overview-route är nu även splittrad till `app/views/projects/project_economy_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomänens core-routes för `list/create/update/delete` är nu även splittrade till `app/views/projects/project_core_routes.py`, så `app/views/projects/project_views.py` bär färre ansvar i samma aggregatfil.
- Klar: projektdomanens time/diary-routes for `logbook`, `time`, `time-entries`, `diary` och `diary/image` ar nu aven splittrade till `app/views/projects/project_time_diary_routes.py`, sa `app/views/projects/project_ops_routes.py` bar farre ansvar i samma aggregatfil.
- Klar: projektdomanens issues/deviations-routes for `issues`, `deviations`, `deviation/toggle` och `deviations/*/notes` ar nu aven splittrade till `app/views/projects/project_issue_deviation_routes.py`, sa `app/views/projects/project_ops_routes.py` bar farre ansvar i samma aggregatfil.
- Klar: projektdomanens schedule task-routes for `schedule/tasks`, `schedule/tasks/<id>`, `schedule/tasks/<id>/dates` och `schedule/reorder` ar nu aven splittrade till `app/views/projects/project_schedule_task_routes.py`, medan `app/views/projects/project_ops_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens time/diary-routes ar nu vidare splittrade till `app/views/projects/project_time_routes.py` och `app/views/projects/project_diary_routes.py`, medan `app/views/projects/project_time_diary_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens finance-routes ar nu vidare splittrade till `app/views/projects/project_budget_routes.py` och `app/views/projects/project_cost_estimate_routes.py`, medan `app/views/projects/project_finance_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: adminsparets mutationsroutes ar nu vidare splittrade till `app/views/admin/admin_role_permission_mutation_routes.py` och `app/views/admin/admin_user_mutation_routes.py`, medan `app/views/admin/admin_mutation_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens enterprise-routes ar nu vidare splittrade till `app/views/projects/project_enterprise_read_routes.py` och `app/views/projects/project_enterprise_mutation_routes.py`, medan `app/views/projects/project_enterprise_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: generated domain-routes ar nu vidare splittrade till `app/views/generated/domain_commercial_views.py` och `app/views/generated/domain_operational_views.py`, medan `app/views/generated/domain_views.py` ar kvar som kompatibilitetswrapper.
- Klar: generated domain-subroutes ar nu vidare splittrade till `app/views/generated/domain_commercial_cost_views.py`, `app/views/generated/domain_commercial_customer_views.py`, `app/views/generated/domain_operational_issue_views.py` och `app/views/generated/domain_operational_site_views.py`, medan `app/views/generated/domain_commercial_views.py` och `app/views/generated/domain_operational_views.py` ar kvar som kompatibilitetswrappers.
- Klar: generated meta-routes ar nu vidare splittrade till `app/views/generated/meta_project_views.py`, `app/views/generated/meta_access_views.py` och `app/views/generated/meta_identity_views.py`, medan `app/views/generated/meta_views.py` ar kvar som kompatibilitetswrapper.
- Klar: generated meta-project-subroutes ar nu vidare splittrade till `app/views/generated/meta_project_entity_views.py` och `app/views/generated/meta_project_catalog_views.py`, medan `app/views/generated/meta_project_views.py` ar kvar som kompatibilitetswrapper.
- Klar: generated core-routes ar nu vidare splittrade till `app/views/generated/core_area_views.py`, `app/views/generated/core_budget_views.py` och `app/views/generated/core_platform_views.py`, medan `app/views/generated/core_views.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens helper-lager ar nu vidare splittrat till `app/views/projects/project_base.py`, medan `app/views/projects/project_views.py` ar kvar som kompatibilitetsentrypoint for route-slicarna.
- Klar: projektdomanens helper-subspaar ar nu vidare splittrade till `app/views/projects/project_service_helpers.py` och `app/views/projects/project_scope_helpers.py`, medan `app/views/projects/project_base.py` ar kvar som kompatibilitetsentrypoint for delade imports till route-slicarna.
- Klar: projektdomanens diary-subspaar ar nu vidare splittrade till `app/views/projects/project_diary_entry_routes.py` och `app/views/projects/project_diary_image_routes.py`, medan `app/views/projects/project_diary_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens structure-subspaar ar nu vidare splittrade till `app/views/projects/project_structure_read_routes.py` och `app/views/projects/project_structure_mutation_routes.py`, medan `app/views/projects/project_structure_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens issue/deviation-subspaar ar nu vidare splittrade till `app/views/projects/project_issue_deviation_read_routes.py` och `app/views/projects/project_issue_deviation_mutation_routes.py`, medan `app/views/projects/project_issue_deviation_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens schedule-task-subspaar ar nu vidare splittrade till `app/views/projects/project_schedule_task_read_routes.py` och `app/views/projects/project_schedule_task_mutation_routes.py`, medan `app/views/projects/project_schedule_task_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens cost-estimate-subspaar ar nu vidare splittrade till `app/views/projects/project_cost_estimate_read_routes.py` och `app/views/projects/project_cost_estimate_mutation_routes.py`, medan `app/views/projects/project_cost_estimate_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens budget-subspaar ar nu vidare splittrade till `app/views/projects/project_budget_read_routes.py` och `app/views/projects/project_budget_mutation_routes.py`, medan `app/views/projects/project_budget_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens time-subspaar ar nu vidare splittrade till `app/views/projects/project_time_read_routes.py` och `app/views/projects/project_time_mutation_routes.py`, medan `app/views/projects/project_time_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens procurement-subspaar ar nu vidare splittrade till `app/views/projects/project_procurement_read_routes.py` och `app/views/projects/project_procurement_mutation_routes.py`, medan `app/views/projects/project_procurement_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens schedule-subspaar ar nu vidare splittrade till `app/views/projects/project_schedule_read_routes.py` och `app/views/projects/project_schedule_mutation_routes.py`, medan `app/views/projects/project_schedule_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens documents-subspaar ar nu vidare splittrade till `app/views/projects/project_documents_read_routes.py` och `app/views/projects/project_documents_mutation_routes.py`, medan `app/views/projects/project_documents_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens details-subspaar ar nu vidare splittrade till `app/views/projects/project_details_read_routes.py` och `app/views/projects/project_details_mutation_routes.py`, medan `app/views/projects/project_details_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: projektdomanens core-subspaar ar nu vidare splittrade till `app/views/projects/project_core_read_routes.py` och `app/views/projects/project_core_mutation_routes.py`, medan `app/views/projects/project_core_routes.py` ar kvar som kompatibilitetswrapper.
- Klar: `app/views/projects/project_views.py` importerar nu aktiva read/mutation-slicor direkt for budget/cost-estimate/diary/structure/time/issue-deviation/schedule-task, med interna dispatch-adaptrar for mixed-method-kontrakt, medan `*_routes.py`-modulerna ar kvar som kompatibilitetswrappers.
- Klar: mixed-method-wrappers for issue/deviation, schedule-task och time ar nu tunnare delegatorer som ateranvander dispatch-kontrakten i `project_views.py` i stallet for att dubblera samma GET/POST-dispatchlogik.
- Klar: wrapper-kedjorna for finance/time-diary ar nu plattade sa `project_finance_routes.py` och `project_time_diary_routes.py` importerar aktiva slicor/dispatch direkt i stallet for att kedja via andra wrappers.
- Klar: wrapper-exit-kandidatmatris med wave-ordning och guardrails ar nu dokumenterad i `docs/legacy_inventory.md` och `docs/legacy_compatibility_strategy.md`.
- Klar: Wave 1 wrapper-removal ar nu genomford for `project_finance_routes.py`, `project_time_diary_routes.py` och `project_ops_routes.py` efter dependency-scan och regressionsverifiering.
- Klar: Wave 2 wrapper-removal ar nu genomford for `project_budget_routes.py`, `project_cost_estimate_routes.py`, `project_diary_routes.py`, `project_issue_deviation_routes.py`, `project_schedule_task_routes.py`, `project_structure_routes.py`, `project_time_routes.py`, `project_enterprise_routes.py`, `project_schedule_routes.py`, `project_documents_routes.py`, `project_core_routes.py`, `project_details_routes.py` och `project_procurement_routes.py` efter dependency-scan och sekventiell regressionsverifiering.
- Klar: legacy-kompatibilitet kontra ny huvudstruktur ar nu tydligare dokumenterad i `docs/legacy_compatibility_strategy.md`, inklusive wrapper-regler, `_old`-kriterier och exit-checklista for avveckling av kompatibilitetslager.
Statusnotering 2026-05-20:
- Klar: wrapper-reduceringen och route-splitten har flyttat projektdomänen från grova aggregat till tydligare read/mutation-slices utan att tappa kompatibilitetsstyrning.
- Klar: flera enterprise-delar är nu inte bara separata vyer utan också muterbara med signaler som slår igenom i reporting och andra operativa ytor.
- Klar: nästa read-mostly wave är nu utpekad till `documents` och `production`, så refactor-spåret har en mer konkret riktning mot verkligt arbetbara enterprise-ytor.
- Klar: nästa wave är nu också nedbruten på mutationsnivå i planeringen: `documents` mot version/approval/release och `production` mot site report/workfront/blockers.
- Klar: första testankarna för wave 2 är nu utpekade i planeringen, så nästa ERP-steg kan kopplas till befintliga dokument-, production- och reportingtester i stället för att börja från tom yta.
- Klar: `documents`-wave 2 har nu också en första fältmodell i planeringen: versionsetikett/revision, approval-gate med status/owner och release-händelse med mål, notering och datum.
- Klar: `production`-wave 2 har nu också en första fältmodell i planeringen: site report med `report_date` / `shift` / `area` / `summary`, workfront-status med `workfront` / `status` / `owner` / `eta` och blocker capture med `blocker_type` / `impact` / `action_owner` / `resolved_at`.
- Klar: wave 2 har nu också en första testprofil i planeringen: slice-test för de nya production-mutationerna, propagation-test för reporting och minst ett kedjetest mot dashboards eller command center.
- Klar: referensflödet för `production`-wave 2 är nu också låst i planeringen: site report, workfront-status eller blocker capture ska först skapa projektsignal, sedan slå igenom i reporting och därefter synas i dashboard eller command center som operativ återkoppling.
- Klar: den första propagationstestkedjan är nu också definierad i planeringen: production-mutation -> reporting-vy -> command center eller dashboard-sammanfattning.
- Klar: `site report` är nu utpekad som första konkreta end-to-end-kandidat i planeringen, eftersom samma signal rimligt kan bära både lokal produktionsstatus och operativ uppföljning i reporting/command center.
- Klar: den första payloadskissen är nu också låst i planeringen: `report_date`, `shift`, `area`, `summary`, `workfront`, `status`, `owner` och `impact` räcker som minsta signal för mutation -> reporting -> command center.
- Klar: första filspåret och ordningen är nu också låsta i planeringen: mutation route/service/template/test först i `project_enterprise_mutation_routes.py`, `project_mutation_service.py`, `project_query_service.py`, `project_production.html` och `tests/test_project_mutation_routes.py`, med reporting före command center/dashboard i propagationskedjan.
- Klar: den första testtrion är nu också skissad i planeringen: create site report, site report -> reporting och site report -> command center som minsta sammanhängande end-to-end-kedja.
- Klar: assertionsnivån är nu också låst i planeringen: production skapar signalen, reporting speglar summary/workfront/status och command center eller dashboard visar samma signal som operativ uppföljning.
- Klar: första commit-slicen är nu också låst i planeringen: börja med `site report` i production + reporting och lämna command center/dashboard-spegling samt workfront/blocker-fördjupning till nästa wave om genomförandet behöver delas upp.
- Klar: production wave 1 är nu också explicit avgränsad i planeringen: full workfront-statusmodell, blocker capture-fördjupning och bred dashboard-expansion väntar tills `site report` fungerar genom production -> reporting.
- Klar: verifieringspunkten är nu också låst i planeringen: samma `site report` måste kunna skapas i production och återfinnas i reporting med samma kärnfält innan nästa wave öppnas.
- Klar: grundantagandet är nu också låst i planeringen: första production-wave ska återanvända befintlig production/readmodel-struktur och behöver inte egen dashboardmodell i samma commit.
- Kvar: gör `documents` djupare än enkel create/list via versioner, approvals och release-steg, och gör `production` mer vardagsoperativ än dagens checklist-signal.
- Kvar: nästa wave bör kopplas hårdare till kedjetester och slutdemons referensflöde så att ERP-strukturen känns som en sammanhängande produktresa, inte bara en intern omstrukturering.
- Kvar: faktisk blueprint-/domankonsolidering, service-layer-extraktion i fler moduler och gradvis omstrukturering mot en enhetlig ERP-arkitektur.
- Kvar: projektdomänen följer ännu inte fullt ut enterprise-strukturen i `docs/construction_project_structure.md` främst för mer muterbara enterpriseslices.

- Kartlägg nuvarande Flask-struktur per domän: auth, admin, projekt, planering, HR, klient/CRM, ekonomi, fakturor, dashboards, dokument och AI.
- Definiera vad som ska bevaras, flyttas, konsolideras eller märkas `_old` innan större refactors i produktionsnära vägar.
- För in en gemensam målarkitektur för blueprints, services, permissions, audit, templates och shared UI utan att bryta fungerande rutter i onödan.
- Låt projektspåret uttryckligen följa enterprise-projektstrukturen i `docs/construction_project_structure.md`:
  - corporate hierarchy: business area, region, department, portfolio, project
  - project command structure: governance, contract, finance, planning, procurement, production, quality & safety, documents & drawings, resources, risks, reporting
  - WBS-hierarki: phase, sub area, work package, activity, task
  - livscykel: market/opportunity, tender, contract, project start, planning, procurement, production, reporting, completion, warranty
- Prioritera refactors som minskar route-sprawl, duplicerad CRUD-logik, splittrad modulstruktur och blandad domänlogik i views.
- Dokumentera varje större bevarande-/migreringsbeslut så att legacy inte försvinner tyst och så att slutdemon kan försvaras som en evolution av befintlig produkt.

Klart när:
- Refactor-spåret enligt `docs/construction_erp_refactor.md` är dokumenterat, aktivt styrt och påbörjat i faktisk struktur, inte bara i visionstext.
- Projektdomänen har en tydlig migrationsväg från dagens platta projektuppbyggnad till strukturen i `docs/construction_project_structure.md`.
- Legacy-bevarande, målarkitektur och migrationsväg är tydligt dokumenterade innan större modulomstruktureringar fortsätter.
- Slutdemon kan beskrivas som ett steg mot en enhetlig Construction ERP / Project OS, inte bara en samling förbättrade delmoduler.

### Rekommenderad implementationsordning 2026-05-21
- 1. Stäng första HR-hardningen i service-lagret (`LeaveService`, sedan `TimeService`) innan bredare UI- eller API-harmonisering tas.
- 2. Bygg första production-kedjan runt `site report` från mutation till reporting innan command center/dashboard breddas.
- 3. Lägg därefter PPP-regressionerna för de tre utpekade vyerna ovanpå stabil page/API-discovery i stället för parallellt med policyändringar.
- 4. Ta först därefter nästa wave med command center-spegling, workfront/blockers och större PPP/UI-finpolish.

### Första arbetschecklista (ready-to-code)
- HR wave 1: börja i `LeaveService`, säkra leave-reglerna och lås service-testerna innan `TimeService` eller route-feedback tas vidare.
- Production wave 1: börja i `project_mutation_service.py` och `project_production.html`, få `site report` att existera stabilt innan reporting-propagation och command center-spegling byggs ut.
- PPP wave 1: börja i `tests/test_ppp_routes.py`, lås de tre nya discovery-fallen innan template/JS-ytan justeras för samma vyer.
- Verifieringsordning: service/regression -> readmodel/reporting -> shell/dashboard.

### Go / no-go innan kodstart
- `Go`: HR wave 1 har tydlig service-target, testnamn och verification gate.
- `Go`: Production wave 1 har tydlig payload, file targets och assertion-kedja production -> reporting.
- `Go`: PPP wave 1 har tydlig discovery-trio och policygräns utan ny brokerlogik.
- `No-go`: om något av spåren börjar kräva ny brokerpolicy, bred HR-UI-ombyggnad eller full dashboard-expansion i samma första steg ska arbetet delas i ny wave i stället.

### Planeringsfreeze 2026-05-21
- Planeringsnivån för Fas 6, 8 och 9 är nu avsiktligt låst på implementationströskeln.
- Nästa meningsfulla framsteg ska komma från kod, tester och verifierad propagation snarare än fler dokumentdetaljer.
- Roadmapen bör uppdateras nästa gång först när ett av de tre spåren har passerat sin första verification gate.
- Nästa dokumenttouch är alltså uttryckligen kopplad till verifierad kod i `LeaveService`, `site report`-kedjan eller PPP wave 1 discovery-testen.

### Fas 10: PP Mobile Companion Integration
Syfte: få `pp_mobile_companion/` in i samma leveransloop som huvudappen, med tydlig integrationsväg och verifierbar baseline.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: roadmapen kräver nu uttryckligen att `pp_mobile_companion/` tas med i den slutproduktsnära demon och inte lämnas som separat experimentspår.
- Klar: companion-strukturen är nu upptagen i repoets baseline via `scripts/mobile_companion_check.py`, som verifierar backend-skelett, mobilapp-skelett, app factory/health-kontrakt, centrala mobilrutter och Flutter-router-kontrakt.
- Klar: bootstrap kör nu companion-checken och baseline har regressionsskydd i `tests/test_mobile_companion_support.py`.
- Klar: modulägarskap och README dokumenterar nu companionen som parallell leverabel med planerad integrationsväg.
- Klar: en separat integrationsplan finns nu i `docs/mobile_companion_integration.md`, som definierar auth-adapter, shared contracts, demo-seed och rekommenderad implementationstrappa.
- Klar: companion-backenden har nu en första explicit auth-adapteryta och env-styrt auth-läge, så nästa steg mot huvudappens användar- och authmodell kan byggas på en definierad brygga.
- Klar: companion-backenden har nu också ett första explicit shared domain contract för arbetsorder, inklusive kontraktsversion och mock-gateway mot huvudappens framtida datayta.
- Klar: companion-backenden har nu också ett explicit shared domain contract för tidrapportering, så mobilens tidsflöde följer samma adapter- och kontraktsmönster som arbetsorder.
- Klar: companion-checken verifierar nu inte bara struktur utan också de viktigaste kontraktsytorna för auth, work orders och time tracking innan spåret räknas som grönt i baseline.
- Klar: integrationsregistret i huvudappen visar nu också mobile companion som egen integrationsyta med delade auth-, work order- och time-tracking-kontrakt.
- Klar: integrationsytan visar nu också ett konkret `work order -> time -> web`-handoff med companionens delade kontrakt som källa, så mobilspåret syns i huvudappens produktberättelse och inte bara i roadmaptexten.
- Klar: project reporting visar nu också mobile companion-handoff som del av command center, så fältflödet syns i operativ webbuppföljning och inte bara i integrationslagret.
- Klar: project production visar nu också mobile companion-handoff som del av utförandeytan, så fältflödet syns där produktionen faktiskt arbetar och inte bara i reporting.
- Klar: project time visar nu också mobile companion-handoff som del av tidflödet, så kedjan från arbetsorder till tiduppföljning syns i en faktisk arbetsyta.
- Kvar: koppla companion-backend mot huvudappens auth-, projekt- och datakontrakt, och göra mobilkompanjonen demo-klar som faktisk del av produktberättelsen.

- Kartlägg hur companion-backend ska återanvända eller adaptera huvudappens auth, användare, projekt, arbetsordrar, tid, dagbok och körjournal.
- Definiera en tydlig integrationsmodell mellan huvudrepo och companion-repoyta: shared contracts, API ownership, seed/demo-data och lokal startordning.
- Ge companionen en verifierbar lokal baseline för backend health, centrala API-routes och Flutter-skelett utan att den blir ett handhållet sidospår.
- Planera hur companionen ska ingå i slutdemon: vilka arbetsflöden som visas i mobil yta, hur de speglar webbappen och hur data rör sig mellan dem.
- Håll companionen i samma quality loop som huvudappen via bootstrap, dokumentation och framtida CI-steg.

Klart när:
- `pp_mobile_companion/` ingår i repoets normala loop för bootstrap, readiness och roadmap-status.
- Companion-backendens auth- och datakontrakt är planerade eller integrerade mot huvudappen i stället för att leva som frikopplat mock-spår.
- Slutdemon kan beskrivas som webbapp plus mobilkompanjon, inte bara som en webbprototyp med en separat mapp bredvid.

### Fas 11: Integration & Data Platform
Syfte: ge systemet ett tydligt integrationslager enligt strukturen i `docs/check.md`.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: delar av grunden finns indirekt via app factory, feature flags, diagnostics, launcher-status, health, companion-adapters och PPP:s kontraktsmodell.
- Klar: huvudytan `/dashboard` bär nu en explicit integrationskedja för SAP-/Procore-/ACC-/Primavera-/Power BI-motsvarighet, så integrationslagret syns i själva demon och inte bara i roadmaptexten.
- Klar: `/settings/integrations` bär nu en explicit integrationsregistry-yta med source of truth, adapterroller och enkel integrationsdiagnostik för ERP, produktion, dokument, planering, analytics och mobile companion.
- Klar: integrationsytan bär nu också adapterstatus och en enkel integrationshändelselogg, så flödet kan förklaras som något som rör sig mellan domäner och inte bara som statisk struktur.
- Klar: integrationsytan visar nu också vilka delade mobile companion-kontrakt som faktiskt finns, så fältläget är en konkret del av integrationslagret.
- Klar: integrationsytan visar nu också ett konkret field handoff från mobile companion till webbuppföljning, så integrationslagret bär ett verkligt tväryteflöde.
- Kvar: ett fullare adapter-/gatewaylager för events, master data och integrationsloggning saknas fortfarande som egen produktdel.

- Definiera en integrationsmodell för externa eller framtida system: SAP, Procore, Autodesk ACC, Primavera, BI/datalager och mobil companion.
- Etablera tydligare adapter-/gatewayyta för master data, events, ETL och integrationsloggning.
- Dokumentera vilka data som är source of truth per domän och hur de rör sig mellan moduler.
- Lägg in verifierbar integrationsdiagnostik där det är rimligt, utan att kräva skarpa externa system i lokal baseline.

Klart när:
- Roadmap, demo och arkitektur kan beskriva ett explicit integrationslager i stället för bara punktvisa kopplingar.
- Externa system och interna motsvarigheter har tydligt definierade kontrakt och source-of-truth-roller.

### Fas 12: Documents / Drawings / BIM
Syfte: stänga ACC-/dokumentgapet i referensflödet.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: dokumentstöd finns i delar av appen, och HR-dokumentflödet är redan säkrat och verifierat.
- Klar: projektdetaljen bär nu en första ACC-liknande demo-yta för ritningar, modeller och arbetsdokument med tydlig koppling till tidsplan och produktion.
- Klar: en separat projektvy för dokument, ritningar och approvals finns nu i standarddemon, så dokumentspåret är ett eget steg i projektresan.
- Klar: dokumentvyn visar nu även revisionslogg och koppling till genomförandeflöden, så dokumentkedjan kan förklaras från samgranskning till produktion.
- Klar: dokumentvyn bär nu också egna delsektioner för drawings, models, workdocs och approval gates, så ACC-strukturen är tydligare i själva projektresan.
- Klar: `documents` kan nu också ta emot nya projektposter via dokumentytan, så spåret är inte längre helt read-only i standarddemon.
- Klar: dokumentberedskap slår nu också igenom i planeringsytan, så tidsplanen visar release gates och dokument som är redo för genomförande.
- Kvar: riktiga dokumentversioner, projektövergripande dokumentyta och en bredare modell-/ritningsresa i standarddemon.

- Etablera en tydlig dokumentmodul för projektkopplade filer, ritningar och dokumentversioner.
- Lägg till revisionshistorik, enkel approval/status och rollstyrd åtkomst till projektets dokumentyta.
- Skapa en demo- och roadmapberättelse där dokument/ritningar kopplas till projekt, aktivitet och produktionsflöde.
- Definiera hur modellen på sikt ska kunna motsvara eller integrera mot Autodesk ACC-liknande arbetsyta.

Klart när:
- Slutdemon kan visa ett trovärdigt dokument-/ritningsflöde som egen del av projektresan.
- Dokument-/ritningsspåret är inte längre markerat som tydligt gap i referensflödet.

### Fas 13: Procurement / Supplier / UE / ÄTA
Syfte: täcka det operativa återflödet som idag bara är delvis representerat.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: delar finns redan via incoming invoices, cost mapping, budget/cost estimate, avvikelser och projektoperationer.
- Klar: projektdomänen har nu en första explicit `procurement`-yta som lyfter leverantörer, underentreprenörer och inköps-/approval-status som egen projektslice.
- Klar: procurement-ytan bär nu också egna delsektioner för purchase orders, UE och ÄTA/change orders, så återflödet går att visa mer sammanhållet i projektdomänen.
- Klar: `procurement` kan nu också ta emot nya ÄTA/change orders via projektets egen yta, så spåret är inte längre helt read-only i standarddemon.
- Klar: projektdomänen har nu en separat `production`-yta som samlar dagliga rapporter, checklistor och operativa arbetsströmmar från tid, dagbok, planering och dokument.
- Klar: `production` kan nu också ta emot nya checklistor via projektets egen yta, så genomförandespåret är inte längre helt read-only i standarddemon.
- Klar: projektdomänen har nu även en separat `reporting`-yta som fungerar som Project Command Center med KPI:er, senaste aktivitet, väntande godkännanden och historik.
- Klar: projektdomänen har nu en separat `risks`-yta som binder ihop riskregister, triggers, mitigering och signaler från procurement, documents, quality och reporting.
- Klar: `risks` kan nu även ta emot nya riskposter via projektets egen yta, så spåret är inte längre helt read-only.
- Klar: `production` konsumerar nu också supplier/UE-signaler från procurement (inkl. open count), så operativ uppföljning syns i genomförandeytan och inte bara i procurement/economy.
- Klar: `quality` konsumerar nu också supplier/UE-signaler från procurement (inkl. open count), så kvalitetsuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `risks` konsumerar nu också supplier/UE-signaler från procurement (inkl. open count), så riskuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `schedule` konsumerar nu också supplier/UE-signaler från procurement (inkl. open count), så planeringsuppföljningen speglar samma operativa leverantörssignaler.
- Klar: `resources` konsumerar nu också supplier/UE-signaler från procurement (inkl. open count), så resursuppföljningen speglar samma operativa leverantörssignaler.
- Kvar: inköp, leverantörer, UE och ÄTA är ännu inte ett helt sammanhållet demonstrerbart spår från mutation till full ekonomi-/produktionsstyrning i hela kedjan.

- Etablera inköps- och leverantörsflöde med tydlig koppling till projekt och ekonomi.
- Lägg till ett tydligare UE-spår för underentreprenörer och deras projektkoppling.
- Gör ÄTA/change orders till ett explicit och demonstrerbart flöde ovanpå projekt, ekonomi och avvikelsehantering.
- Visa hur dessa flöden matar tillbaka till budget, cost estimate, project economy och ledningsvy.

Klart när:
- Slutdemon kan visa mer än tid och avvikelser i återflödet; den visar också inköp, UE eller ÄTA som del av projektets verkliga styrning.
- Referensflödets återflödessteg är inte längre tydligt ofullständigt.

### Fas 14: Analytics / Datalager / Power BI Narrative
Syfte: göra dashboard-spåret till tydlig intern motsvarighet till datalager/Power BI-lagret i `docs/check.md`.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: dashboards, KPI-vyer och ledningsliknande presentationer finns redan i appen.
- Klar: dashboarddetaljen bär nu en explicit analytics-/ledningstavla från den nya projektstrukturen, så dashboards kan förklaras tydligare som intern motsvarighet till datalager/Power BI-lager.
- Klar: dashboarddetaljen bär nu också mobile companion-handoff som del av analytics-signalen, så BI-lagret speglar kedjan från fält till ledning.
- Kvar: analytics-spåret är fortfarande mest en produktberättelse ovanpå dashboards, inte ännu ett fullt utbyggt warehouse-/fabric-lager.

- Definiera vilka KPI:er, prognoser och ledningsmått som ska representera data warehouse/Power BI-lagret i demon.
- Koppla tydligare ihop projekt, ekonomi, HR, fakturor och produktion till ett gemensamt analytics narrative.
- Dokumentera vilka dashboardvyer som fungerar som intern motsvarighet till Power BI/Fabric-lagret.
- Vid behov skapa en särskild lednings- eller realtime-vy som tydligare uttrycker datalager/BI-lagret.

Klart när:
- Dashboards kan förklaras som ett tydligt analytics-lager i slutdemon, inte bara som fristående visualiseringar.
- Referensflödets sista steg har en tydlig och trovärdig produktmotsvarighet.

### Fas 4: Testbarhet och CI
Syfte: regressioner ska upptäckas direkt.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: smokecheck och baslinjetester går att köra i samma `.venv`.
- Klar: `.github/workflows/ci.yml` kör bootstrap, smokecheck och baslinjetester.
- Klar: baslinjen innehåller nu ett integrationstest runt `create_app()` och kritiska routes.
- Klar: baslinjen verifierar nu även demo-loginflöde med seedad data.
- Klar: baslinjen verifierar nu även seedad HR-vy.
- Klar: baslinjen verifierar nu även seedad dashboard-vy.
- Klar: baslinjen verifierar nu även seedade klient- och bolagsvyer.
- Klar: baslinjen verifierar nu även seedat fakturaflöde.
- Klar: baslinjen verifierar nu även sekundära admin/support-vyer efter demo-login, inklusive seedade kontakter, kontrakt, klientekonomi, klientrapporter med filtrering/CSV-export samt systemtimers, team och användaradmin.
- Klar: baslinjen verifierar nu även seedat projektoperationsflöde med issue, avvikelse, avvikelsenotering, tidrad och dagboksanteckning i första demoprojektet.
- Klar: baslinjen verifierar nu även seedad tidsplan med gantt-summering och tasklista i första demoprojektet.
- Klar: baslinjen verifierar nu även seedad budget och project economy overview i andra demoprojektet.
- Klar: baslinjen verifierar nu även seedad cost estimate och project economy overview i andra demoprojektet.
- Klar: baslinjen verifierar nu även seedade incoming invoices, pending workflow och approved allocation i andra demoprojektet.
- Klar: baslinjen verifierar nu även ett verkligt incoming approval-flode pa den seedade pending-fakturan.
- Klar: baslinjen verifierar nu aven economy project mapping och workflow-installningar genom att koppla en detected pending incoming workflow till ratt demoprojekt och ratt approvers.
- Klar: baslinjen verifierar nu aven cost category mapping i economy settings genom att en seedad incoming approval anvander konto fran den mappade kostnadskategorin.
- Klar: baslinjen verifierar nu aven economy pricing genom att seedad projekttid far sitt timpris fran pricing-fliken nar en outgoing invoice skapas fran projekt.
- Klar: baslinjen verifierar nu även slim profil via feature flags.
- Klar: baslinjen verifierar nu även att refaktorerade projektmutationer för issue, avvikelsenotering, tidrapportering och dagbok fortfarande fungerar via riktiga POST/DELETE-anrop.
- Kvar: utöka CI med fler integrationstester och mer realistiska användarflöden.

- Lägg smokecheck i CI som första grind.
- Få befintliga `tests/test_*.py` att köras i samma miljö som appen.
- Lägg till minst ett integrationstest för app factory + utvalda routes.
- Bygg om nuvarande GitHub workflows så att de faktiskt installerar miljö, kör smokecheck och rapporterar fel.

Klart när:
- Pull requests får automatisk signal på appstart, health, route-baslinje och kärnservice-tester.
- Placeholder-workflows är ersatta med faktiska kvalitetsteg.

### Fas 5: Prototyp-UX och operativ driftbarhet
Syfte: förbättra upplevelsen för demo och snabb iteration.

Status: `Pågående`

Statusnotering 2026-03-20:
- Klar: demokonton får nu en global demo-banner med snabbvägar till kärnflödena.
- Klar: projektlistan har nu demo-guidning för första steget i demon.
- Klar: projektdetaljen har nu demo-guidning för nästa steg efter projektlistan.
- Klar: HR-översikten har nu demo-guidning för personalsteget i demon.
- Klar: dashboard-listan har nu demo-guidning för översiktssteget i demon.
- Klar: klientlistan har nu demo-guidning för relations- och kundsteget i demon.
- Klar: bolagsvyn har nu demo-guidning för bolags- och struktursteget i demon.
- Klar: utgående fakturor har nu demo-guidning för fakturasteget i demon.
- Klar: projektlista, projektdetaljens tomma delsektioner, projekttid, projektdagbok, issues, avvikelser, avvikelsedetalj, tidöversikt, global tidregistrering, dashboard-lista, klientlista, bolagsvy, kontakter, kontrakt, team, användaradmin, HR-översikt, inkommande fakturor, projektets ekonomiöversikt, klientekonomi, systemtimers, economy settings-flikarna för accounts/project mapping/pricing/workflow och utgående fakturor har nu tydligare tomtillstånd med nästa steg.
- Kvar: bredda samma mönster till återstående nyckelvyer och fler tomtillstånd där det behövs, främst andra detaljvyer och eventuella perifera specialvyer som ännu inte används i standarddemon.

- Prioritera vyer som ger mest värde i demo: dashboard, projektlista, projektdetalj, gantt, HR dashboard, klient/bolagsöversikt.
- Lägg in tydliga tomtillstånd, exempeldata och snabbnavigering i nyckelvyer.
- Förbättra loggning med korrelations-ID eller request-ID på fel som påverkar demo.
- Lägg till enkel release-notes/checklista för demo inför varje större visning.

Klart när:
- Appen känns sammanhängande i de viktigaste flödena även om alla edge cases inte är färdiga.
- Demo kan genomföras utan live-felsökning i terminalen.

## Rekommenderad genomförandeordning
1. Få healthcheck grön.
2. Standardisera `.venv` + test/install-flöde.
3. Inför smokecheck i lokal rutin och CI.
4. Bygg seedad demo-databas och reset-flöde.
5. Lägg feature-flaggor runt instabila eller tunga delsystem.
6. Först därefter: bredda funktionalitet och UI-polish.

## Konkreta tekniska fokusområden

### Runtime och konfiguration
- Flytta `SECRET_KEY` och debug-inställningar till miljövariabler.
- Gör `ENABLE_WORKERS`, LLM-kopplingar och andra sidoprocesser helt styrbara via env.
- Minska beroendet av WSL/Windows-specifika launcher-vägar i standardflödet.

### Databas och dataflöden
- Verifiera att kärntabellerna alltid finns efter migration: `user`, `project`, `projects`, `hr_employee`, `dashboards`, `outgoing_invoice`.
- Definiera vilka tabeller som är obligatoriska för demo och vilka som är valfria.,
- Lägg till säkert reset- och seed-flöde för lokal databas.

### Kvalitet och observability
- Ersätt tysta fel med loggade varningar/fel där funktionalitet påverkas.
- Låt smokecheck sammanfatta fel i samma ordning som en utvecklare behöver agera.
- Gör `/__health.json` användbar även i icke-inloggat lokalt dev-läge.

## Definition of Done för prototypläge
- Ny maskin kan starta projektet med dokumenterade kommandon utan manuell felsökning.
- Smokecheck passerar.
- Healthcheck passerar.
- Demo-data finns.
- Kärnflödena går att visa utan blockerande fel.
- CI validerar minst bootstrap, smokecheck och testbaslinje.
