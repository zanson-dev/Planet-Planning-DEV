# Kalkyl TO-DO

Levande arbetslista ovanpÃ¥ [prototype_roadmap.md](/mnt/c/Users/sebas/Documents/Code/Kalkyl/docs/prototype_roadmap.md).

Syfte:
- visa vad som ska gÃ¶ras stegvis enligt roadmapen
- gÃ¶ra aktuell prioritering tydlig
- ge en enkel plats fÃ¶r omprioriteringar och egna inspel

ArbetssÃ¤tt:
- `[~]` = aktivt fokus just nu
- `[ ]` = nÃ¤sta steg eller planerat
- `[x]` = klart och ska flyttas eller kortas ned lÃ¶pande
- nÃ¤r prioritering Ã¤ndras uppdateras denna fil fÃ¶rst, sedan roadmapstatus vid behov

## Aktuell Prioritetsordning
1. Fas 6: PPP PAL Upgrade
2. Fas 8: Security Baseline
3. Fas 9: Construction ERP Refactor
4. Fas 10-14: Mobile companion, integrationslager, documents/BIM, procurement, analytics
5. Fas 7: Legendary UI polish i kvarvarande stÃ¶dvyer
6. Fas 4-5: CI/testbarhet och operativ demo-polish dÃ¤r luckor Ã¥terstÃ¥r

## Nuvarande Fokus
- [~] Fas 6: Bygga om PPP-upplevelsen till en mer diskret och professionell panel utan att tappa explainability/broker lane
- [~] Fas 8: GenomfÃ¶ra nÃ¤sta hardeningsteg frÃ¥n tenant/scope-, CSRF- och filpolicyinventeringarna
- [~] Fas 9: FortsÃ¤tta gÃ¶ra enterprise-slices mer muterbara och mindre demo-read-only

## Stegvis Plan

### Fas 6: PPP PAL Upgrade
- [x] LÃ¥st PPP till local-only, sandbox och backend-medierad context
- [x] InfÃ¶rt command whitelist, read-only default och confirmation gating
- [x] InfÃ¶rt response contract, status contract och explainable widget
- [x] InfÃ¶rt broker preview, handoff packet och broker result fÃ¶r `archive_project`
- [x] Breddat broker-spÃ¥ret till `submit_change_order`
- [x] Visar nu broker life cycle, queue state och senaste broker tickets i statuspanelen
- [x] Lagt till broker history/auditspÃ¥r: varfÃ¶r tickets hÃ¶lls eller gick vidare
- [x] Lagt till fÃ¶rsta PPP-flÃ¶det fÃ¶r dokumentgranskning i projektets dokumentyta
- [x] Lagt till ett sÃ¤kert PPP-request fÃ¶r att granska pÃ¥gÃ¥ende arbetsflÃ¶de/anbudsliknande lÃ¤ge
- [x] Breddat verifieringen sÃ¥ PPP-flÃ¶dena nu tÃ¤cker verkliga API-scenarier fÃ¶r dokument- och workflow-granskning efter login
- [x] Verifierat PAL degraded mode och approval flow i testsviten (`tests/test_ppp_pal.py`)
- [x] GÃ¶r PPP-panelen mer diskret i shellen: kompakt default, tydligare informationshierarki och lÃ¤gre visuell dominans
- [x] Koppla "hÃ¶ger-klick/context actions" i current view till en tydlig lista av sÃ¤kra PPP-kommandon
- [x] LÃ¤gg regressionsskydd fÃ¶r diskret UI-lÃ¤ge sÃ¥ panelen inte glider tillbaka till pÃ¥trÃ¤ngande beteende

### Fas 7: Legendary UI System
- [x] Gemensamt cinematic shell, toppnav och ops-shell etablerat
- [x] KÃ¤rnvyer fÃ¶r projekt, dashboards, klienter, invoices, settings och admin lyfta
- [x] PPP-panelen lyft till premium copilot-yta
- [ ] Polera kvarvarande stÃ¶dvyer sÃ¥ shell, breadcrumbs och aktiv state kÃ¤nns helt konsekventa
- [ ] GÃ¥ igenom motion/micro-interactions med respekt fÃ¶r `prefers-reduced-motion`
- [ ] StÃ¤da Ã¥terstÃ¥ende visuella specialfall som Ã¤nnu inte fullt fÃ¶ljer design systemet

### Fas 8: Security Baseline
- [x] Session-cookie defaults, security headers och login-throttling
- [x] CSRF-baslinje fÃ¶r auth, fetch-API:er, dashboard, projekt, CRM, admin och specialfall
- [x] Authorization-gates fÃ¶r HR, generated CRUD, CRM, projekt och exports
- [x] Request throttling och audit-loggning fÃ¶r abuse-kÃ¤nsliga vÃ¤gar
- [x] SÃ¤ker felhantering och request-size-baslinje
- [x] Auditability fÃ¶r auth, admin och authorization denials
- [x] Invoice-PDF view/download ligger nu ocksÃ¥ under samma throttle-/auditnivÃ¥ som exportspÃ¥ret
- [x] Projektdagbokens bilddownload ligger nu ocksÃ¥ under samma throttle-/auditnivÃ¥ som Ã¶vriga downloadvÃ¤gar
- [x] Projektdagbokens bilduppladdning har nu server-side validering fÃ¶r typ, storlek, filnamn och antal filer samt throttle/audit
- [x] Samlat slutlig restlista mot `docs/security.md` i `docs/security_gaplist.md`
- [x] LÃ¤gg till magic-byte-signaturkontroll fÃ¶r project diary image upload
- [x] Verifierat att `/logs/export` throttle-/auditloggas med dedikerat regressionstest (`tests/test_logs_security.py`)
- [x] GÃ¥tt igenom download/export/adminvÃ¤gar fÃ¶r samma throttle-/auditnivÃ¥ och markerat `klart`/`out-of-scope` i `docs/security_route_inventory.md`
- [x] Dokumenterat production-hardening fÃ¶r secrets, secure cookies, HTTPS och log retention i `docs/security_production_hardening.md`
- [x] Markerat password reset/email verification som framtida spÃ¥r fÃ¶r demo i `docs/security_gaplist.md` och `docs/security_production_hardening.md`
- [x] Definierat samlad policy fÃ¶r standardbucketar per route-klass i `docs/security_throttle_bucket_policy.md`
- [x] Dokumenterat enkel incident-/review-rutin fÃ¶r auditloggar i `docs/security_incident_review_routine.md`
- [x] GÃ¶r samlad tenant/scope-inventering och markera routes som `klart` eller `out-of-scope`
- [x] SlutfÃ¶r CSRF-restinventering av kvarvarande state-changing routes
- [x] Dokumentera policy fÃ¶r randomiserade lagringsnamn per filtyp och avgrÃ¤nsning fÃ¶r virus scanning-hook
- [x] TÃ¤ck identifierade CSRF-restgap i project finance, HR (pages + API), gantt/clients API och PPP API
- [x] Ta beslut om vilka `delvis` scope-klasser som ska fÃ¥ explicit ownership/resource-scope-gate i nÃ¤sta steg
- [x] Implementera Wave 1 ownership/resource-scope-gate fÃ¶r projektdomÃ¤n + gantt API enligt `docs/security_tenant_scope_inventory.md`
- [x] Implementera Wave 2 ownership/resource-scope-gate fÃ¶r outgoing invoices enligt `docs/security_tenant_scope_inventory.md`
- [x] Implementera Wave 3 ownership/resource-scope-gate fÃ¶r PPP API enligt `docs/security_tenant_scope_inventory.md`
- [x] Implementera fÃ¶rsta virus scanning-hook fÃ¶r incoming invoice (karantÃ¤n + scan + blockeringslogg)

### Fas 9: Construction ERP Refactor
- [x] Services/querylager pÃ¥bÃ¶rjade i projekt, CRM, ekonomi, invoices, admin, auth, HR, settings och system
- [x] Generated CRUD, scaffold och legacylager splittrade i mindre slices
- [x] ProjektdomÃ¤nen fÃ¶ljer nu enterprise-struktur med egna ytor fÃ¶r corporate, contract, WBS, procurement, resources, quality, risks, production, reporting och documents
- [x] Risks, documents, procurement och production Ã¤r nu muterbara i projektspÃ¥ret
- [x] Reporting, economy, quality och schedule konsumerar flera av de nya slicarna
- [x] Quality-slicen Ã¤r nu muterbar via quality-observationer och signalerar Ã¤ven in i reporting
- [x] Resources-slicen Ã¤r nu muterbar via resource requests och signalerar Ã¤ven in i reporting
- [x] Contract-slicen Ã¤r nu muterbar via contract decisions och signalerar Ã¤ven in i reporting
- [x] Corporate-slicen Ã¤r nu muterbar via corporate signals och signalerar Ã¤ven in i reporting
- [x] WBS-slicen Ã¤r nu muterbar via manuella WBS-entries och signalerar Ã¤ven in i reporting
- [x] Structure-slicen Ã¤r nu muterbar via lifecycle-signaler och signalerar Ã¤ven in i reporting
- [x] Structure-slicen Ã¤r nu Ã¤ven muterbar via command-signaler och signalerar Ã¤ven in i reporting
- [x] Structure-slicen Ã¤r nu Ã¤ven muterbar via owner/status-overrides per command-domÃ¤n och signalerar in i reporting
- [x] Structure-slicen Ã¤r nu Ã¤ven muterbar via lifecycle stage status-overrides per lifecycle-steg och signalerar in i reporting
- [x] Reporting-slicen Ã¤r nu Ã¤ven muterbar via manuella reporting-signaler och signalerar tillbaka in i command center
- [x] Schedule-slicen Ã¤r nu Ã¤ven muterbar via manuella planning-signaler och signalerar tillbaka in i reporting
- [x] Enterprise-routes fÃ¶r resources, production, risks, quality och reporting Ã¤r nu flyttade till `app/views/projects/project_enterprise_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Enterprise-routes fÃ¶r structure, corporate, WBS och contract Ã¤r nu flyttade till `app/views/projects/project_structure_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Procurement-routes fÃ¶r view/create/supplier Ã¤r nu flyttade till `app/views/projects/project_procurement_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Schedule-routes fÃ¶r view/create Ã¤r nu flyttade till `app/views/projects/project_schedule_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Documents-routes fÃ¶r view/create Ã¤r nu flyttade till `app/views/projects/project_documents_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Details-routes fÃ¶r project details + invoice approvers Ã¤r nu flyttade till `app/views/projects/project_details_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Economy overview-route Ã¤r nu flyttad till `app/views/projects/project_economy_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Core project-routes fÃ¶r list/create/update/delete Ã¤r nu flyttade till `app/views/projects/project_core_routes.py` fÃ¶r tydligare route-grÃ¤nser
- [x] Time/diary-routes for logbook, time, time-entries, diary och diary-images ar nu flyttade till `app/views/projects/project_time_diary_routes.py` for mindre aggregat i project ops-sparet
- [x] Issues/deviations-routes for issues, deviations, toggle och notes ar nu flyttade till `app/views/projects/project_issue_deviation_routes.py` for mindre aggregat i project ops-sparet
- [x] Schedule task-routes for tasks, task detail, task dates och reorder ar nu flyttade till `app/views/projects/project_schedule_task_routes.py` for mindre aggregat i project ops-sparet
- [x] Time/diary-sparet ar nu vidare konsoliderat till `app/views/projects/project_time_routes.py` och `app/views/projects/project_diary_routes.py`, med `project_time_diary_routes.py` kvar som kompatibilitetswrapper
- [x] Finance-sparet ar nu vidare konsoliderat till `app/views/projects/project_budget_routes.py` och `app/views/projects/project_cost_estimate_routes.py`, med `project_finance_routes.py` kvar som kompatibilitetswrapper
- [x] Admin mutation-sparet ar nu vidare konsoliderat till `app/views/admin/admin_role_permission_mutation_routes.py` och `app/views/admin/admin_user_mutation_routes.py`, med `admin_mutation_routes.py` kvar som kompatibilitetswrapper
- [x] Enterprise-sparet ar nu vidare konsoliderat till `app/views/projects/project_enterprise_read_routes.py` och `app/views/projects/project_enterprise_mutation_routes.py`, med `project_enterprise_routes.py` kvar som kompatibilitetswrapper
- [x] Generated domain-sparet ar nu vidare konsoliderat till `app/views/generated/domain_commercial_views.py` och `app/views/generated/domain_operational_views.py`, med `domain_views.py` kvar som kompatibilitetswrapper
- [x] Generated domain-subsparet ar nu vidare konsoliderat till `app/views/generated/domain_commercial_cost_views.py`, `app/views/generated/domain_commercial_customer_views.py`, `app/views/generated/domain_operational_issue_views.py` och `app/views/generated/domain_operational_site_views.py`, med `domain_commercial_views.py` och `domain_operational_views.py` kvar som kompatibilitetswrappers
- [x] Generated meta-sparet ar nu vidare konsoliderat till `app/views/generated/meta_project_views.py`, `app/views/generated/meta_access_views.py` och `app/views/generated/meta_identity_views.py`, med `meta_views.py` kvar som kompatibilitetswrapper
- [x] Generated meta-project-subsparet ar nu vidare konsoliderat till `app/views/generated/meta_project_entity_views.py` och `app/views/generated/meta_project_catalog_views.py`, med `meta_project_views.py` kvar som kompatibilitetswrapper
- [x] Generated core-sparet ar nu vidare konsoliderat till `app/views/generated/core_area_views.py`, `app/views/generated/core_budget_views.py` och `app/views/generated/core_platform_views.py`, med `core_views.py` kvar som kompatibilitetswrapper
- [x] Project helper-sparet ar nu vidare konsoliderat till `app/views/projects/project_base.py`, med `project_views.py` kvar som kompatibilitetsentrypoint for route-slicarna
- [x] Project helper-subsparet ar nu vidare konsoliderat till `app/views/projects/project_service_helpers.py` och `app/views/projects/project_scope_helpers.py`, med `project_base.py` kvar som kompatibilitetsentrypoint for delade imports till route-slicarna
- [x] Project diary-subsparet ar nu vidare konsoliderat till `app/views/projects/project_diary_entry_routes.py` och `app/views/projects/project_diary_image_routes.py`, med `project_diary_routes.py` kvar som kompatibilitetswrapper
- [x] Project structure-subsparet ar nu vidare konsoliderat till `app/views/projects/project_structure_read_routes.py` och `app/views/projects/project_structure_mutation_routes.py`, med `project_structure_routes.py` kvar som kompatibilitetswrapper
- [x] Project issue/deviation-subsparet ar nu vidare konsoliderat till `app/views/projects/project_issue_deviation_read_routes.py` och `app/views/projects/project_issue_deviation_mutation_routes.py`, med `project_issue_deviation_routes.py` kvar som kompatibilitetswrapper
- [x] Project schedule-task-subsparet ar nu vidare konsoliderat till `app/views/projects/project_schedule_task_read_routes.py` och `app/views/projects/project_schedule_task_mutation_routes.py`, med `project_schedule_task_routes.py` kvar som kompatibilitetswrapper
- [x] Project cost-estimate-subsparet ar nu vidare konsoliderat till `app/views/projects/project_cost_estimate_read_routes.py` och `app/views/projects/project_cost_estimate_mutation_routes.py`, med `project_cost_estimate_routes.py` kvar som kompatibilitetswrapper
- [x] Project budget-subsparet ar nu vidare konsoliderat till `app/views/projects/project_budget_read_routes.py` och `app/views/projects/project_budget_mutation_routes.py`, med `project_budget_routes.py` kvar som kompatibilitetswrapper
- [x] Project time-subsparet ar nu vidare konsoliderat till `app/views/projects/project_time_read_routes.py` och `app/views/projects/project_time_mutation_routes.py`, med `project_time_routes.py` kvar som kompatibilitetswrapper
- [x] Project procurement-subsparet ar nu vidare konsoliderat till `app/views/projects/project_procurement_read_routes.py` och `app/views/projects/project_procurement_mutation_routes.py`, med `project_procurement_routes.py` kvar som kompatibilitetswrapper
- [x] Project schedule-subsparet ar nu vidare konsoliderat till `app/views/projects/project_schedule_read_routes.py` och `app/views/projects/project_schedule_mutation_routes.py`, med `project_schedule_routes.py` kvar som kompatibilitetswrapper
- [x] Project documents-subsparet ar nu vidare konsoliderat till `app/views/projects/project_documents_read_routes.py` och `app/views/projects/project_documents_mutation_routes.py`, med `project_documents_routes.py` kvar som kompatibilitetswrapper
- [x] Project details-subsparet ar nu vidare konsoliderat till `app/views/projects/project_details_read_routes.py` och `app/views/projects/project_details_mutation_routes.py`, med `project_details_routes.py` kvar som kompatibilitetswrapper
- [x] Project core-subsparet ar nu vidare konsoliderat till `app/views/projects/project_core_read_routes.py` och `app/views/projects/project_core_mutation_routes.py`, med `project_core_routes.py` kvar som kompatibilitetswrapper
- [x] `project_views.py` importerar nu aktiva read/mutation-slicor direkt for budget/cost-estimate/diary/structure/time/issue-deviation/schedule-task, med interna dispatch-adaptrar for mixed-method-kontrakt och `*_routes.py` kvar som kompatibilitetswrappers
- [x] Mixed-method-wrappers (`project_issue_deviation_routes.py`, `project_schedule_task_routes.py`, `project_time_routes.py`) ar nu tunnare delegatorer som ateranvander dispatch-kontrakten i `project_views.py`
- [x] Wrapper-kedjor ar nu plattade for finance/time-diary (`project_finance_routes.py`, `project_time_diary_routes.py`) sa de importerar aktiva slicor/dispatch i stallet for andra wrappers
- [x] Dokumenterad wrapper-exit-kandidatmatris finns nu i `docs/legacy_inventory.md` och `docs/legacy_compatibility_strategy.md`, med wave-ordning och guardrails for stegvis borttagning
- [x] Wave 1 wrapper-removal ar nu genomford: `project_finance_routes.py`, `project_time_diary_routes.py` och `project_ops_routes.py` ar borttagna efter dependency-scan och regressionsverifiering
- [x] Wave 2 wrapper-removal ar nu genomford: `project_budget_routes.py`, `project_cost_estimate_routes.py`, `project_diary_routes.py`, `project_issue_deviation_routes.py`, `project_schedule_task_routes.py`, `project_structure_routes.py`, `project_time_routes.py`, `project_enterprise_routes.py`, `project_schedule_routes.py`, `project_documents_routes.py`, `project_core_routes.py`, `project_details_routes.py` och `project_procurement_routes.py` ar borttagna efter dependency-scan och sekventiell regressionsverifiering
- [ ] FortsÃ¤tt gÃ¶ra fler enterprise-slices verkligt arbetbara, inte bara demo-readmodels
- [ ] FortsÃ¤tt konsolidera route-/service-grÃ¤nser dÃ¤r stora aggregatfiler fortfarande finns kvar
- [x] Dokumenterad strategi for legacy-kompatibilitet vs ny huvudstruktur finns nu i `docs/legacy_compatibility_strategy.md` (wrapper-regler, `_old`-kriterier och exit-checklista)

### Fas 10: PP Mobile Companion Integration
- [x] Companion ligger i bootstrap-loop och har egen readiness-check
- [x] Auth-adapter och shared contracts fÃ¶r work orders och time tracking finns
- [x] Companion-handoff syns i integrationslager, reporting, production, time och dashboards
- [ ] Koppla companion tydligare till huvudappens verkliga auth-/projekt-/datakontrakt
- [ ] GÃ¶r companion-delen mer demo-klar som faktisk del av produktberÃ¤ttelsen, inte bara integrationsspÃ¥r

### Fas 11: Integration & Data Platform
- [x] Huvudappens command center bÃ¤r integrationskedjan
- [x] `/settings/integrations` visar source of truth, adapters, eventlogg och mobile contracts
- [ ] LÃ¤gg till fylligare adapter-/gatewaymodell fÃ¶r events, master data och integrationsdiagnostik
- [ ] TydliggÃ¶r vilka integrationsytor som Ã¤r read model, adapter, broker respektive source of truth

### Fas 12: Documents / Drawings / BIM
- [x] Projektdetalj och separat dokumentyta finns
- [x] Documents bÃ¤r revisionslogg, approvals och release-berÃ¤ttelse
- [x] Documents Ã¤r muterbar i projektspÃ¥ret
- [x] Dokumentberedskap syns i tidsplanen
- [ ] LÃ¤gg till tydligare dokumentversioner som egen struktur i stÃ¤llet fÃ¶r bara visningsnivÃ¥
- [ ] Bygg vidare mot en bredare modell-/ritningsresa i standarddemon

### Fas 13: Procurement / Supplier / UE / Ã„TA
- [x] Procurement Ã¤r egen projektslice med purchase orders, UE och change orders
- [x] Change orders Ã¤r muterbara
- [x] Procurement slÃ¥r igenom i reporting och economy overview
- [x] Procurement har nu bredare supplier/UE-styrning via manuella supplier-signaler som Ã¤ven slÃ¥r igenom i reporting
- [x] Procurement Ã¤r nu tydligare knuten till economy overview via supplier-signal-mÃ¥tt per projekt
- [x] Procurement supplier/UE-signaler syns nu Ã¤ven i production som operativ uppfÃ¶ljning
- [x] Procurement supplier/UE-signaler syns nu Ã¤ven i quality/safety som del av kvalitetsuppfÃ¶ljningen
- [x] Procurement supplier/UE-signaler syns nu Ã¤ven i risks som del av riskuppfÃ¶ljningen
- [x] Procurement supplier/UE-signaler syns nu Ã¤ven i schedule som del av planeringsuppfÃ¶ljningen
- [x] Procurement supplier/UE-signaler syns nu Ã¤ven i resources som del av resursuppfÃ¶ljningen

### Fas 14: Analytics / Datalager / Power BI Narrative
- [x] Dashboards bÃ¤r nu enterprise signals frÃ¥n projekt, docs, risk, production, change och mobile companion
- [ ] LÃ¤gg till tydligare lednings-/realtime-berÃ¤ttelse fÃ¶r analytics-lagret
- [ ] FÃ¶rtydliga vilka dashboardvyer som motsvarar BI/datalager i slutdemon

### Fas 4: Testbarhet och CI
- [x] Bootstrap, smokecheck, CI-baslinje och mÃ¥nga integrationstester finns
- [ ] Bredda integrationstester dÃ¤r nya enterprise-slices blir muterbara
- [ ] LÃ¤gg till fler realistiska kedjetester dÃ¤r data rÃ¶r sig mellan moduler

### Fas 5: Prototyp-UX och operativ driftbarhet
- [x] Demo-banner, guidning och tomtillstÃ¥nd finns i mÃ¥nga kÃ¤rnvyer
- [ ] Fyll igen Ã¥terstÃ¥ende tomtillstÃ¥nd och guidance-luckor i perifera specialvyer
- [ ] LÃ¤gg till enkel demo-checklista/release-rutin infÃ¶r stÃ¶rre visningar

## AnvÃ¤ndarens Omprioriteringar
Skriv hÃ¤r nÃ¤r nÃ¥got ska flyttas upp, pausas eller brytas ned annorlunda.

- UI/UX pÃ¥ PPP mÃ¥ste byggas om fÃ¶r att gÃ¶ra den mer diskret och ge ett mer proffsigt intryck.

## Parkerat / Senare
- [ ] Fler externa integrationssimuleringar om de blir nÃ¶dvÃ¤ndiga fÃ¶r demo
- [ ] Djupare CI-utbyggnad utÃ¶ver dagens lokala kvalitetsslinga

## Klart Senast
- [x] Samlad tenant/scope-inventering finns nu i `docs/security_tenant_scope_inventory.md`
- [x] Samlad CSRF-restinventering finns nu i `docs/security_csrf_route_inventory.md`
- [x] Samlad filpolicy fÃ¶r lagringsnamn och virus scanning-hook finns nu i `docs/security_file_storage_policy.md`
- [x] CSRF-restgap Ã¤r nu tÃ¤ckta i project finance, HR (pages + API), gantt/clients API och PPP API
- [x] Beslutad prioriteringsordning finns nu fÃ¶r `delvis` scope-klasser i `docs/security_tenant_scope_inventory.md`
- [x] Wave 1 ownership/resource-scope-gate Ã¤r nu implementerad fÃ¶r projektdomÃ¤n + gantt API med regressionsskydd i `tests/test_security_authorization.py`
- [x] Wave 2 ownership/resource-scope-gate Ã¤r nu implementerad fÃ¶r outgoing invoices (views + file routes) med regressionsskydd i `tests/test_security_authorization.py`
- [x] Wave 3 ownership/resource-scope-gate Ã¤r nu implementerad fÃ¶r PPP API med explicit projektkontext fÃ¶r projektbundna kommandon och regressionsskydd i `tests/test_security_authorization.py`
- [x] FÃ¶rsta virus scanning-hook fÃ¶r incoming invoice (upload + IMAP) med karantÃ¤nflÃ¶de och `security.upload_blocked`/`security.upload_scan_failed` Ã¤r nu implementerad och verifierad i `tests/test_input_validation.py`
- [x] Route-inventering fÃ¶r download/export/adminspecialfall finns nu i `docs/security_route_inventory.md`
- [x] Standardbucket-policy fÃ¶r throttling finns nu i `docs/security_throttle_bucket_policy.md`
- [x] Incident-/review-rutin fÃ¶r auditloggar finns nu i `docs/security_incident_review_routine.md`
- [x] Production-hardening-checklista finns nu i `docs/security_production_hardening.md`
- [x] Password reset/email verification Ã¤r nu explicit scope-markerade som framtida spÃ¥r fÃ¶r demon
- [x] `/logs/export` har nu dedikerad regressionsverifiering fÃ¶r throttle + audit (`tests/test_logs_security.py`)
- [x] PPP PAL degraded mode och approval-flow finns nu explicit verifierat i testsviten
- [x] Projektdagbokens bilduppladdning verifierar nu magic-byte-signatur, inte bara content type
- [x] Security-gaplista mot `docs/security.md` finns nu i `docs/security_gaplist.md`
- [x] Projektdagbokens bilduppladdning valideras nu server-side och throttlas
- [x] Projektdagbokens bilddownload throttlas nu och audit-loggas i security-baslinjen
- [x] Invoice-PDF view/download throttlas nu och audit-loggas i security-baslinjen
- [x] PPP broker result i execution plan
- [x] PPP broker life cycle i statuspanelen
- [x] PPP broker history/audit i statuspanelen
- [x] PPP read-only dokumentgranskning i projektets dokumentyta
- [x] PPP read-only arbetsflÃ¶desgranskning fÃ¶r workflow-/review-lÃ¤gen
- [x] PPP route-regressioner fÃ¶r dokument- och workflow-review via riktiga API-anrop
- [x] Andra brokerade PPP-kommandot: `submit_change_order`
- [x] PPP-panelen har nu kompakt defaultlÃ¤ge med lÃ¤gre visuell dominans samt regressionsskydd i `tests/test_app_integration.py`
- [x] HÃ¶ger-klick/context actions i projektlistan Ã¤r nu kopplade till sÃ¤kra PPP-kommandon (`summarize_project`, `surface_project_risks`, `prepare_project_checklist`) via `ppp:context-action`
- [x] Quality-slicen har nu POST-flÃ¶de fÃ¶r quality-observationer (`/project/<id>/quality`) med visning i quality-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Resources-slicen har nu POST-flÃ¶de fÃ¶r resource requests (`/project/<id>/resources`) med visning i resources-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Contract-slicen har nu POST-flÃ¶de fÃ¶r contract decisions (`/project/<id>/contract`) med visning i contract-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Corporate-slicen har nu POST-flÃ¶de fÃ¶r corporate signals (`/project/<id>/corporate`) med visning i corporate-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] WBS-slicen har nu POST-flÃ¶de fÃ¶r manuella entries (`/project/<id>/wbs`) med visning i WBS-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Structure-slicen har nu POST-flÃ¶de fÃ¶r lifecycle-signaler (`/project/<id>/structure`) med visning i structure-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Structure-slicen har nu POST-flÃ¶de fÃ¶r command-signaler (`/project/<id>/structure/command`) med visning i structure-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Structure-slicen har nu POST-flÃ¶de fÃ¶r owner/status-overrides (`/project/<id>/structure/owner`) med visning i structure-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Structure-slicen har nu POST-flÃ¶de fÃ¶r lifecycle stage status-overrides (`/project/<id>/structure/lifecycle-stage`) med visning i structure-vyn och signal i reporting (`tests/test_project_mutation_routes.py`)
- [x] Reporting-slicen har nu POST-flÃ¶de fÃ¶r manuella reporting-signaler (`/project/<id>/reporting`) med visning i reporting-vyn och signal i KPI/readiness/aktivitet (`tests/test_project_mutation_routes.py`)
- [x] Schedule-slicen har nu POST-flÃ¶de fÃ¶r manuella planning-signaler (`/project/<id>/schedule`) med visning i schedule-vyn och signal i KPI/readiness/aktivitet (`tests/test_project_mutation_routes.py`)
- [x] Procurement-slicen har nu POST-flÃ¶de fÃ¶r supplier/UE-signaler (`/project/<id>/procurement/supplier`) med visning i procurement-vyn och signal i KPI/readiness/aktivitet (`tests/test_project_mutation_routes.py`)
- [x] Economy overview konsumerar nu Ã¤ven supplier/UE-signaler per projekt (inkl. open count) sÃ¥ procurement syns tydligare i ekonomiuppfÃ¶ljningen (`tests/test_project_mutation_routes.py`)
- [x] Production-vyn konsumerar nu supplier/UE-signaler frÃ¥n procurement (inkl. open count) sÃ¥ operativ uppfÃ¶ljning syns utanfÃ¶r procurement-vyn (`tests/test_project_mutation_routes.py`)
- [x] Quality-vyn konsumerar nu supplier/UE-signaler frÃ¥n procurement (inkl. open count) sÃ¥ quality/safety-uppfÃ¶ljningen ser samma operativa signaler (`tests/test_project_mutation_routes.py`)
- [x] Risks-vyn konsumerar nu supplier/UE-signaler frÃ¥n procurement (inkl. open count) sÃ¥ riskuppfÃ¶ljningen ser samma operativa signaler (`tests/test_project_mutation_routes.py`)
- [x] Schedule-vyn konsumerar nu supplier/UE-signaler frÃ¥n procurement (inkl. open count) sÃ¥ planeringsuppfÃ¶ljningen ser samma operativa signaler (`tests/test_project_mutation_routes.py`)
- [x] Resources-vyn konsumerar nu supplier/UE-signaler frÃ¥n procurement (inkl. open count) sÃ¥ resursuppfÃ¶ljningen ser samma operativa signaler (`tests/test_project_mutation_routes.py`)
- [x] Projektroutes fÃ¶r resources, production, risks, quality och reporting ligger nu i separat modul (`app/views/projects/project_enterprise_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Projektroutes fÃ¶r structure, corporate, WBS och contract ligger nu i separat modul (`app/views/projects/project_structure_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Procurement-routes (`/project/<id>/procurement` + `/project/<id>/procurement/supplier`) ligger nu i separat modul (`app/views/projects/project_procurement_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Schedule-routes (`/project/<id>/schedule`) ligger nu i separat modul (`app/views/projects/project_schedule_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Documents-routes (`/project/<id>/documents`) ligger nu i separat modul (`app/views/projects/project_documents_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Details-routes (`/project/<id>/details` + `/project/<id>/invoice-approvers`) ligger nu i separat modul (`app/views/projects/project_details_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Economy overview-route (`/projects/active/economy`) ligger nu i separat modul (`app/views/projects/project_economy_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Core project-routes (`/projects/active`, `create`, `update`, `delete`) ligger nu i separat modul (`app/views/projects/project_core_routes.py`) fÃ¶r mindre aggregat i `project_views.py`
- [x] Time/diary-routes (`/project/<id>/logbook`, `/project/<id>/time`, `time-entries`, `diary`, `diary/image`) ligger nu i separat modul (`app/views/projects/project_time_diary_routes.py`) for mindre aggregat i `project_ops_routes.py`
- [x] Issues/deviations-routes (`/project/<id>/issues`, `/project/<id>/deviations`, `deviation/toggle`, `deviations/*/notes`) ligger nu i separat modul (`app/views/projects/project_issue_deviation_routes.py`) for mindre aggregat i `project_ops_routes.py`
- [x] Schedule task-routes (`/project/<id>/schedule/tasks`, `/schedule/tasks/<id>`, `/schedule/tasks/<id>/dates`, `/project/<id>/schedule/reorder`) ligger nu i separat modul (`app/views/projects/project_schedule_task_routes.py`) med `project_ops_routes.py` som kompatibilitetswrapper
- [x] Time/diary-routes ligger nu i aktiva moduler (`app/views/projects/project_time_routes.py` + `app/views/projects/project_diary_routes.py`) med `project_time_diary_routes.py` som kompatibilitetswrapper
- [x] Finance-routes ligger nu i aktiva moduler (`app/views/projects/project_budget_routes.py` + `app/views/projects/project_cost_estimate_routes.py`) med `project_finance_routes.py` som kompatibilitetswrapper
- [x] Admin mutation-routes ligger nu i aktiva moduler (`app/views/admin/admin_role_permission_mutation_routes.py` + `app/views/admin/admin_user_mutation_routes.py`) med `admin_mutation_routes.py` som kompatibilitetswrapper
- [x] Enterprise-routes ligger nu i aktiva moduler (`app/views/projects/project_enterprise_read_routes.py` + `app/views/projects/project_enterprise_mutation_routes.py`) med `project_enterprise_routes.py` som kompatibilitetswrapper
- [x] Generated domain-routes ligger nu i aktiva moduler (`app/views/generated/domain_commercial_views.py` + `app/views/generated/domain_operational_views.py`) med `domain_views.py` som kompatibilitetswrapper
- [x] Generated domain-subroutes ligger nu i aktiva moduler (`app/views/generated/domain_commercial_cost_views.py` + `app/views/generated/domain_commercial_customer_views.py` + `app/views/generated/domain_operational_issue_views.py` + `app/views/generated/domain_operational_site_views.py`) med `domain_commercial_views.py` och `domain_operational_views.py` som kompatibilitetswrappers
- [x] Generated meta-routes ligger nu i aktiva moduler (`app/views/generated/meta_project_views.py` + `app/views/generated/meta_access_views.py` + `app/views/generated/meta_identity_views.py`) med `meta_views.py` som kompatibilitetswrapper
- [x] Generated meta-project-subroutes ligger nu i aktiva moduler (`app/views/generated/meta_project_entity_views.py` + `app/views/generated/meta_project_catalog_views.py`) med `meta_project_views.py` som kompatibilitetswrapper
- [x] Generated core-routes ligger nu i aktiva moduler (`app/views/generated/core_area_views.py` + `app/views/generated/core_budget_views.py` + `app/views/generated/core_platform_views.py`) med `core_views.py` som kompatibilitetswrapper
- [x] Project helper-lager ligger nu i aktiv modul (`app/views/projects/project_base.py`) med `project_views.py` som kompatibilitetsentrypoint for route-slicarna
- [x] Project helper-subsparet ligger nu i aktiva moduler (`app/views/projects/project_service_helpers.py` + `app/views/projects/project_scope_helpers.py`) med `project_base.py` som kompatibilitetsentrypoint for delade imports till route-slicarna
- [x] Project diary-subsparet ligger nu i aktiva moduler (`app/views/projects/project_diary_entry_routes.py` + `app/views/projects/project_diary_image_routes.py`) med `project_diary_routes.py` som kompatibilitetswrapper
- [x] Project structure-subsparet ligger nu i aktiva moduler (`app/views/projects/project_structure_read_routes.py` + `app/views/projects/project_structure_mutation_routes.py`) med `project_structure_routes.py` som kompatibilitetswrapper
- [x] Project issue/deviation-subsparet ligger nu i aktiva moduler (`app/views/projects/project_issue_deviation_read_routes.py` + `app/views/projects/project_issue_deviation_mutation_routes.py`) med `project_issue_deviation_routes.py` som kompatibilitetswrapper
- [x] Project schedule-task-subsparet ligger nu i aktiva moduler (`app/views/projects/project_schedule_task_read_routes.py` + `app/views/projects/project_schedule_task_mutation_routes.py`) med `project_schedule_task_routes.py` som kompatibilitetswrapper
- [x] Project cost-estimate-subsparet ligger nu i aktiva moduler (`app/views/projects/project_cost_estimate_read_routes.py` + `app/views/projects/project_cost_estimate_mutation_routes.py`) med `project_cost_estimate_routes.py` som kompatibilitetswrapper
- [x] Project budget-subsparet ligger nu i aktiva moduler (`app/views/projects/project_budget_read_routes.py` + `app/views/projects/project_budget_mutation_routes.py`) med `project_budget_routes.py` som kompatibilitetswrapper
- [x] Project time-subsparet ligger nu i aktiva moduler (`app/views/projects/project_time_read_routes.py` + `app/views/projects/project_time_mutation_routes.py`) med `project_time_routes.py` som kompatibilitetswrapper
- [x] Project procurement-subsparet ligger nu i aktiva moduler (`app/views/projects/project_procurement_read_routes.py` + `app/views/projects/project_procurement_mutation_routes.py`) med `project_procurement_routes.py` som kompatibilitetswrapper
- [x] Project schedule-subsparet ligger nu i aktiva moduler (`app/views/projects/project_schedule_read_routes.py` + `app/views/projects/project_schedule_mutation_routes.py`) med `project_schedule_routes.py` som kompatibilitetswrapper
- [x] Project documents-subsparet ligger nu i aktiva moduler (`app/views/projects/project_documents_read_routes.py` + `app/views/projects/project_documents_mutation_routes.py`) med `project_documents_routes.py` som kompatibilitetswrapper
- [x] Project details-subsparet ligger nu i aktiva moduler (`app/views/projects/project_details_read_routes.py` + `app/views/projects/project_details_mutation_routes.py`) med `project_details_routes.py` som kompatibilitetswrapper
- [x] Project core-subsparet ligger nu i aktiva moduler (`app/views/projects/project_core_read_routes.py` + `app/views/projects/project_core_mutation_routes.py`) med `project_core_routes.py` som kompatibilitetswrapper
- [x] `project_views.py` importerar nu aktiva read/mutation-slicor direkt for budget/cost-estimate/diary/structure/time/issue-deviation/schedule-task i stallet for wrapper-moduler, med interna dispatch-adaptrar for mixed-method-kontrakt och wrappers kvar for legacy-kompatibilitet
- [x] Mixed-method-wrappers (`app/views/projects/project_issue_deviation_routes.py`, `app/views/projects/project_schedule_task_routes.py`, `app/views/projects/project_time_routes.py`) ar nu tunnare delegatorer som ateranvander dispatch-kontrakten i `project_views.py`
- [x] Wrapper-kedjor ar nu plattade for finance/time-diary (`app/views/projects/project_finance_routes.py`, `app/views/projects/project_time_diary_routes.py`) sa de importerar aktiva slicor/dispatch i stallet for andra wrappers
- [x] Dokumenterad wrapper-exit-kandidatmatris finns nu i `docs/legacy_inventory.md` och `docs/legacy_compatibility_strategy.md`, med wave-ordning och guardrails for stegvis borttagning
- [x] Wave 1 wrapper-removal ar nu genomford: `app/views/projects/project_finance_routes.py`, `app/views/projects/project_time_diary_routes.py` och `app/views/projects/project_ops_routes.py` ar borttagna efter dependency-scan och regressionsverifiering
- [x] Wave 2 wrapper-removal ar nu genomford: `app/views/projects/project_budget_routes.py`, `app/views/projects/project_cost_estimate_routes.py`, `app/views/projects/project_diary_routes.py`, `app/views/projects/project_issue_deviation_routes.py`, `app/views/projects/project_schedule_task_routes.py`, `app/views/projects/project_structure_routes.py`, `app/views/projects/project_time_routes.py`, `app/views/projects/project_enterprise_routes.py`, `app/views/projects/project_schedule_routes.py`, `app/views/projects/project_documents_routes.py`, `app/views/projects/project_core_routes.py`, `app/views/projects/project_details_routes.py` och `app/views/projects/project_procurement_routes.py` ar borttagna efter dependency-scan och sekventiell regressionsverifiering
- [x] Legacy-kompatibilitetsstrategi (`docs/legacy_compatibility_strategy.md`) definierar nu wrapper-regler, `_old`-kriterier och exit-checklista for avveckling av kompatibilitetslager
