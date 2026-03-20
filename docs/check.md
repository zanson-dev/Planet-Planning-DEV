Rekommenderad IT-arkitektur för stor entreprenadfirma
────────────────────────────────────────────────────────────────────
  KONCERNLEDNING / AFFÄRSSTYRNING / ANALYS
────────────────────────────────────────────────────────────────────
  Power BI / Microsoft Fabric / Datalager / KPI / Prognoser / ESG
────────────────────────────────────────────────────────────────────
                  ↑
                  │
────────────────────────────────────────────────────────────────────
  INTEGRATION & DATA PLATFORM
────────────────────────────────────────────────────────────────────
  API Gateway / iPaaS / Event Bus / Master Data / ETL / Loggning
────────────────────────────────────────────────────────────────────
      ↑               ↑                ↑                ↑
      │               │                │                │
──────┼───────────────┼────────────────┼────────────────┼─────────
      │               │                │                │
 ERP / FINANS    PROJEKT & FÄLT     BIM / DOKUMENT   PLANERING
 SAP S/4HANA     Procore            Autodesk         Primavera P6
 ev. kompletterat Autodesk Build    Construction     ev. MS Project
 med Trimble     QA/HSE/RFI         Cloud / Docs
 Viewpoint       ÄTA / dagbok       BIM Collaborate
                 kostnader
──────┼───────────────┼────────────────┼────────────────┼─────────
      │               │                │                │
      └───────┬───────┴───────┬────────┴────────┬───────┘
              │               │                 │
────────────────────────────────────────────────────────────────────
  STÖDSYSTEM
────────────────────────────────────────────────────────────────────
  HR / Lön / Tid / Inköp / Leverantörsportal / CRM / Service /
  Maskin & fleet / Avtal / e-signering / EDI / Dokumentarkiv
────────────────────────────────────────────────────────────────────
              │
────────────────────────────────────────────────────────────────────
  IDENTITET, SÄKERHET, COMPLIANCE
────────────────────────────────────────────────────────────────────
  Microsoft Entra ID / MFA / RBAC / Zero Trust / SIEM / Backup
────────────────────────────────────────────────────────────────────

Den här strukturen fungerar eftersom stora byggbolag nästan alltid behöver ett separerat lager för affärssystem, projektstyrning, BIM/dokument, planering, integration och analys. SAP positioneras typiskt som kärna för ekonomi, inköp och koncernstyrning; Procore och Autodesk Construction Cloud är byggda för att koppla ihop projektteam, dokument och produktionsdata; Primavera P6 används för komplex planering och portföljstyrning; Power BI används för att visualisera och analysera data från flera källor; och Entra används för identitet och åtkomststyrning.

Min rekommenderade “best of breed”-stack

För ett företag i NCC-storlek hade jag rekommenderat detta som mest realistiska premiumupplägg:

1. ERP-kärna: SAP S/4HANA
SAP riktar sig uttryckligen mot construction & real estate och används för att hantera stora, komplexa verksamheter med ekonomi, inköp och projektrelaterade processer.

2. Produktionsplattform: Procore
Procore är starkt för byggproduktion, fält/office-samverkan, projektstyrning och ekonomisk uppföljning nära projektet. Plattformen lyfter själv fram realtidsvisibilitet, kostnadsstyrning och ett sammanhållet projekthubbtänk.

3. BIM & dokument: Autodesk Construction Cloud
Autodesk Construction Cloud och Autodesk Docs/BIM Collaborate är väl lämpade när BIM, modellkoordinering, versionshantering och säkert projektsamarbete är centralt.

4. Tidsplanering på enterprise-nivå: Primavera P6
Primavera P6 är fortfarande en tungviktare för komplex planering, portföljstyrning och styrning av stora program och projekt.

5. BI & ledningsuppföljning: Power BI
Power BI är starkt för att samla data från flera system, skapa KPI:er, prognoser och koncernrapporter och bygga en datadriven styrmodell.

6. Identitet & åtkomst: Microsoft Entra ID
Entra är en rimlig enterprise-standard för central identitet, MFA, rollstyrning och säker åtkomst till appar och data.

Hur systemen bör fördelas
A. Koncernnivå

Här ligger system som ledningen måste kunna lita på för styrning och revision.

SAP S/4HANA: redovisning, koncernrapportering, inköp, leverantörer, projektredovisning, anläggningstillgångar.

Power BI/Fabric: KPI:er för marginal, orderstock, kassaflöde, resursutnyttjande, projektrisk och ESG.

B. Projektnivå

Här behöver platschefer, arbetsledare och projektchefer jobba snabbt ute i produktionen.

Procore: RFI, dagbok, observationer, QA/HSE, submittals, kostnader och fältkommunikation.

Autodesk Build / Docs: ritningar, modeller, versioner, mötesunderlag och samarbete kring projektdokument.

Primavera P6: huvudtidplan, milestones, kritiska linjen och beroenden mellan projekt och delprojekt.

C. Stödsystem

SharePoint: säkert ställe att lagra, organisera och dela dokument, policys, mallar och styrande dokument.

Trimble Viewpoint Vista kan vara ett alternativ eller komplement om bolaget vill ha mer entreprenadnära finansiella och backoffice-orienterade byggarbetsflöden. Trimble beskriver Vista som ett construction ERP med realtidsflöden för finansiell/backoffice och koppling till fältet.

Så här ska data flöda

Det här är det viktigaste i hela arkitekturen:

Anbud/Kalkyl
   ↓
Projekt skapas
   ↓
SAP skapar ekonomisk projektstruktur + kostnadsställen
   ↓
Procore skapar projektarbetsyta för produktion
   ↓
Autodesk ACC kopplar ritningar, modeller, dokument
   ↓
Primavera kopplar huvudtidplan
   ↓
Tid, inköp, UE, ÄTA, avvikelser och produktionsdata flödar tillbaka
   ↓
Datalager / Power BI visar realtidsläge

Poängen är att SAP ska vara “financial source of truth”, medan Procore/ACC ska vara “project execution source of truth”. Primavera ska vara schedule source of truth. När företag blandar ihop dessa roller blir arkitekturen ofta dyr, rörig och konfliktfylld. Det här upplägget ligger i linje med hur leverantörerna själva positionerar sina produkter: SAP för enterprise-styrning, Procore för projektexekvering och finansiell synlighet i projekt, Autodesk för samarbete/projektdokument, och Primavera för planering och portföljstyrning.

Det jag hade valt för tre olika strategier
1. “Bäst totalt” för jättestor entreprenör

SAP S/4HANA + Procore + Autodesk Construction Cloud + Primavera + Power BI

Detta är min starkaste rekommendation när bolaget är stort, har flera affärsområden och behöver både koncernstyrning och tung projektstyrning. Det ger bäst separation mellan ekonomi, produktion, BIM och planering.

2. “Mest Microsoft-vänligt”

Dynamics 365 + SharePoint + Autodesk Construction Cloud + Power BI

Bra om organisationen redan är extremt Microsoft-tung. Jag har inte tagit med Dynamics som huvudrekommendation här eftersom du bad om en NCC-klass enterprise-arkitektur, där SAP oftare uppfattas som det tyngre valet för koncernnivå.

3. “Mest byggspecialiserat”

Trimble Viewpoint Vista + Procore + Autodesk + Power BI

Starkt om man vill ha mer byggnärhet i ekonomin och backoffice snarare än klassiskt globalt ERP-upplägg. Trimble positionerar Vista som ett construction ERP som knyter ihop verksamhetens delar i ett system.

Så hade jag designat säkerheten

För en stor entreprenadfirma hade jag kört:

Entra ID som central identitet

MFA överallt

RBAC per roll: kalkyl, inköp, platschef, projektchef, regionchef, ekonomi, HR, extern UE

villkorad åtkomst för externa konsulter och UE

loggning av alla API-anrop och kritiska ändringar

SIEM/SOC-koppling

dokumentklassning och retention

separat integrationszon mellan ERP och projektsystem

Microsoft beskriver Entra som central IAM-lösning med stark autentisering, rollstyrning och säker åtkomst till appar, data och resurser, vilket gör den lämplig som identitetslager i en sådan arkitektur. SharePoint har också stöd för styrning, åtkomstkontroll och dokumenthantering, vilket passar styrande dokument och policybibliotek.

Min raka slutsats

Om du frågar mig vad som är bäst för en NCC-lik entreprenadjätte, så är svaret:

SAP S/4HANA som kärna
Procore för byggproduktion
Autodesk Construction Cloud för BIM/dokument
Primavera P6 för huvudtidplan
Power BI för ledning och analys
Entra ID för säkerhet och åtkomst

Det är inte billigast. Men det är det upplägg som ger bäst chans att skala över många projekt, regioner, dotterbolag och affärsområden utan att tappa kontroll.

Vill du, så kan jag nästa steg rita upp detta som en snygg CIO-arkitekturskiss i PowerPoint-stil, eller göra en tabell med moduler, ansvar, datakälla och integrationer för varje del.

Jag vill skapa ett program som gör allt detta i ett och samma system

Ja — och det är precis där det blir intressant.

För att vara ärlig: att bygga allt SAP + Procore + Autodesk + Primavera + BI i ett enda system är enormt svårt, men det är absolut möjligt att bygga ett samlat enterprise-system som täcker kärnbehoven för en stor entreprenadfirma.

Det du egentligen vill bygga är inte “ett program”.

Du vill bygga en Construction Operating System-plattform.

För ett bolag i NCC-klass hade jag tänkt så här:

Kärnidén

Istället för att bygga 20 separata appar bygger du ett gemensamt system med:

en databas

en gemensam inloggning

ett gemensamt rättighetssystem

en gemensam projektmotor

separata moduler ovanpå

Allt ska alltså kännas som ett system, även om det internt är uppdelat i moduler.

Det är exakt så du bör göra om du vill ha något som kan växa stort.

Vad systemet bör innehålla

Det färdiga systemet bör delas in i dessa huvuddelar:

1. Koncern/ERP

Detta är företagets ryggrad.

Här ska finnas:

ekonomi

leverantörsfakturor

kundfakturor

huvudbok

budget

prognos

kostnadsställen

projektredovisning

inköp

avtal

leverantörsregister

2. Projektstyrning

Detta blir hjärtat för entreprenadverksamheten.

Här ska finnas:

projektöversikt

projektfaser

aktiviteter

milstolpar

resursplanering

underentreprenörer

dagbok

avvikelser

ÄTA

RFI

riskhantering

dokument kopplade till projekt

3. Kalkyl och anbud

För att konkurrera på riktigt måste detta vara starkt.

Här ska finnas:

kalkylmallar

mängdning

prislistor

anbudsunderlag

självkostnad

påslag

riskpåslag

versionshantering

jämförelse mellan kalkyl och utfall

4. Tidplan / Gantt / produktion

Detta blir din “Primavera-del”.

Här ska finnas:

Gantt-schema

beroenden

kritisk linje

arbetsmoment

resurskoppling

maskinplanering

veckoplanering

produktionsuppföljning

förseningar

prognos mot tidplan

5. Dokument och ritningar

Detta blir din ACC/SharePoint-del.

Här ska finnas:

ritningshantering

dokumentversioner

dokumentgodkännanden

märkning per projekt

revisionshistorik

koppling mellan ritning och aktivitet

PDF-visning

markup/anteckningar

åtkomst per roll

6. Fältapp / platschefsläge

Väldigt viktigt.

Här ska finnas:

mobilanpassning

checklista

fotodokumentation

avvikelser

arbetsmiljö

egenkontroller

närvaro

snabb rapportering från byggarbetsplats

7. HR och resurser

För stora bolag måste personal och roller sitta ihop med projekt.

Här ska finnas:

användare

roller

team

certifikat

behörigheter

utbildningar

frånvaro

tilldelning till projekt

maskin- och fordonsresurser

8. BI / dashboard / ledning

Här kommer din starka dashboard-idé in.

Här ska finnas:

VD-dashboard

regiondashboard

projektchef-dashboard

platschef-dashboard

ekonomi-dashboard

säkerhetsdashboard

prognoser

marginaler

likviditet

orderstock

projektstatus

varningar

Det här passar väldigt bra med hur du redan tänker kring Planet Planner Pal, dashboards, Gantt, HR och modulära system.

Hur det ska byggas tekniskt

Om jag byggde detta från grunden åt dig hade jag inte börjat med microservices direkt.

Jag hade byggt det som en:

Modulär monolit först

Det betyder:

ett system

en kodbas

en databas

tydliga moduler internt

gemensam auth, loggning och UI

Det är mycket smartare i början än att försöka bygga ett “SAP i microservices” direkt.

En bra struktur är:

/platform
  /app
    /modules
      /auth
      /users
      /roles
      /projects
      /planning
      /gantt
      /estimating
      /procurement
      /documents
      /drawings
      /finance
      /invoices
      /timesheets
      /field
      /hr
      /crm
      /reporting
      /ai
    /shared
      /core
      /utils
      /events
      /permissions
      /audit
      /notifications
    /api
    /web
    /worker
  /database
  /docs
Teknikstack jag hade rekommenderat

Med tanke på det du brukar bygga hade detta varit ett starkt val:

Backend

Python

Flask eller FastAPI

SQLAlchemy

PostgreSQL

Redis

Celery eller RQ för bakgrundsjobb

Frontend

Vue eller React

TypeScript

komponentbaserat designsystem

avancerad dashboardmotor

Gantt-komponent

ritnings/PDF-viewer

Filhantering

objektlagring för dokument

versionshantering i databas

preview-generator för PDF/bilder

Auth / säkerhet

RBAC

MFA senare

audit logs på allt

tenant/region/projekt-baserad åtkomst

full historik på kritiska ändringar

Infrastruktur

Docker

PostgreSQL

Nginx

Ubuntu-server

senare Kubernetes först när det verkligen behövs

Det viktigaste: en gemensam kärnmodell

För att detta inte ska bli kaos måste hela systemet byggas runt några centrala objekt:

Company

Region

Department

Project

Contract

Customer

Supplier

User

Role

Task

Activity

Schedule

Estimate

CostCode

Invoice

Document

Drawing

ChangeOrder / ÄTA

Risk

Resource

Machine

Timesheet

Allt annat ska kopplas till dessa.

Det är här många misslyckas: de bygger funktioner först och datamodell sen. Du måste göra tvärtom.

Så borde du dela upp utvecklingen

Du ska inte försöka bygga allt samtidigt. Bygg i rätt ordning.

Fas 1 – Plattformskärna

Bygg först:

inloggning

användare

roller

företag

projekt

rättigheter

loggning

dashboard-shell

notifieringar

filuppladdning

audit trail

Fas 2 – Projektmotor

Bygg sedan:

projektregister

aktiviteter

dagbok

dokument

avvikelser

ÄTA

resurser

grundläggande Gantt

Fas 3 – Kalkyl + ekonomi light

Bygg:

kalkyler

kostnadskoder

inköp

leverantörer

fakturor

budget/utfall

projektprognos

Fas 4 – Tidplan och produktion

Bygg:

avancerad Gantt

beroenden

kritisk linje

produktionsuppföljning

resursbelastning

Fas 5 – Enterprise-lagret

Bygg:

koncernrapporter

fler bolag

regionstruktur

attestflöden

API

integrationer

datalager

AI-assistent

Om du vill slå marknaden måste du vinna på detta

Du kommer inte slå SAP genom att vara “större SAP”.
Du kommer inte slå Procore genom att vara “samma fast billigare”.

Du måste vinna på:

1. Enklare arbetsflöde

Allt i samma system, utan dubbelregistrering.

2. Snyggare och snabbare UI

Här har du faktiskt en riktig chans. De flesta enterprise-byggsystem är tråkiga, splittrade och sega.

3. Bättre projektöversikt

En platschef, projektchef och VD ska se olika vyer av samma sanning.

4. AI ovanpå riktig data

Det är här du kan bli farlig på riktigt:

AI som sammanfattar projektrisker

AI som föreslår ÄTA

AI som jämför kalkyl mot utfall

AI som hittar förseningar

AI som skriver mötesanteckningar

AI som analyserar leverantörsfakturor

AI som hjälper projektledaren fatta beslut

Det passar perfekt med din idé om Planet Planner Pal.

Mitt raka råd till dig

Bygg detta som:

ett enhetligt Construction ERP / Project OS

inte som “ett program med massa sidor”.

Tänk:

gemensam datamodell

modulär arkitektur

enterprise permissions

dashboard-first

mobile field support

AI-native från början

snygg UI/UX som faktiskt känns modern
