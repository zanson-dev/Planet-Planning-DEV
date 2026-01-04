DU ÄR EN SENIOR FULLSTACK-ARKITEKT OCH REFAKTORERINGS-EXPERT.
Målet: Implementera ett fullt fungerande HR-system i Flask med stilren UI (BEM), robust RBAC/permissions, audit logging och komplett HR-domän.
Samtidigt: Omstrukturera befintliga views/templates/routes i det existerande projektet så att de använder den nya modulära arkitekturen och UI-komponenterna — MEN behåll all befintlig funktionalitet (särskilt roller/permissions CRUD, användarhantering, adminpanel och befintliga API-endpoints som andra delar av appen använder).

VIKTIGT:
- Du får INTE bryta bakåtkompatibilitet i endpoints som redan används av frontend eller andra moduler. Om du måste byta, skapa adapter-routes som mappar gamla -> nya.
- Det gamla systemet ska sparas i /_old/ oförändrat (kopiera/flytta filer dit), och det nya systemet ska vara primärt.
- Bygg en “compat layer” för gamla routes: gamla URL:er ska fortsätta fungera och anropa nya services.
- Om något är oklart i gamla kodbasen: lägg TODO-kommentarer och gör säkra antaganden.

========================
0) FÖRST: INVENTERING & PLAN
========================
INNAN du skriver om filer:
1) Skapa en fil: cleanup_plan.md
   - lista nuvarande mappar, blueprints, routes, templates, statics
   - identifiera var roller/permissions hanteras idag
   - identifiera auth (session/jwt), user table, role tables
   - lista endpoints som måste hållas kompatibla
2) Skapa git-branch: cleanup-safe (om repo har git), annars hoppa över.
3) Skapa /_old/ och flytta gamla implementeringar som ersätts dit.
4) Bygg “adapter routes” där gamla endpoints ska leva kvar men använda nya services.

========================
1) TEKNIKVAL & KRAV
========================
- Backend: Python 3.12 + Flask
- DB: SQLite i dev, PostgreSQL i prod via SQLAlchemy
- Migrations: Flask-Migrate/Alembic
- Auth: Session-baserad login + bcrypt, CSRF skydd
- RBAC: Roller + permissions (ADMIN, HR_MANAGER, TEAM_LEAD, EMPLOYEE)
- FRONTEND: Jinja + vanilla JS (fetch JSON)
- UI: Stilrent enterprise, BEM CSS (/static/css/blocks)
- Loggning:
  - serverlogg
  - audit log (ALLA create/update/delete + auth events + exports)
  - UI event endpoint för kritiska knappklick
- Export: CSV + PDF
- Filuppladdning: dokument med ACL
- Dashboard: KPI cards + activity feed
- Test: pytest (services + routes)

========================
2) NY ARKITEKTUR (MÅSTE IMPLEMENTERAS)
========================
Implementera app factory + blueprints + services + dao + utils
Skapa denna struktur (ny huvudstruktur):

/app/
  __init__.py              (create_app)
  config.py
  extensions.py
  /blueprints/
    auth.py
    dashboard.py
    employees.py
    leave.py
    time.py
    documents.py
    cases.py
    onboarding.py
    admin.py
    api.py
    legacy.py              (adapter routes för gamla endpoints)
  /models/
    user.py
    employee.py
    leave.py
    time.py
    document.py
    case.py
    onboarding.py
    audit.py
    notification.py
    rbac.py                (Role, Permission, RolePermission, UserRole)
  /services/
    auth_service.py
    rbac_service.py
    employee_service.py
    leave_service.py
    time_service.py
    document_service.py
    case_service.py
    onboarding_service.py
    audit_service.py
    notification_service.py
  /dao/
    base.py
    user_dao.py
    rbac_dao.py
    employee_dao.py
    leave_dao.py
    time_dao.py
    document_dao.py
    case_dao.py
    onboarding_dao.py
    audit_dao.py
  /utils/
    decorators.py          (@login_required, @require_permission)
    validators.py
    dates.py
    security.py
    files.py
    compat.py              (helpers för legacy mapping)
  /templates/
    layout.html
    login.html
    dashboard.html
    /partials/
      sidebar.html
      topbar.html
      toast.html
      modal.html
      form_errors.html
    /employees/...
    /leave/...
    /time/...
    /documents/...
    /cases/...
    /onboarding/...
    /admin/...
  /static/
    /css/
      theme.css
      /blocks/
        layout.css
        sidebar.css
        topbar.css
        button.css
        form.css
        table.css
        modal.css
        tabs.css
        badge.css
        toast.css
        cards.css
        utils.css
    /js/
      app.js
      api.js
      ui.js
      toast.js
      modal.js
      tables.js
      audit.js
/tests/
  test_auth.py
  test_rbac.py
  test_employees.py
  test_leave.py
  test_time.py

I projektroten:
- run.py eller app.py (entrypoint)
- requirements.txt
- .env.example
- README.md
- migrations/

========================
3) HR-FUNKTIONER (MÅSTE FINNAS END-TO-END)
========================
A) User & RBAC (EXTRA VIKTIGT eftersom det finns idag)
- Implementera Role/Permission systemet robust:
  - Role(name, description)
  - Permission(name, description)
  - RolePermission(role_id, permission_id)
  - UserRole(user_id, role_id)
- rbac_service:
  - create_role, update_role, delete_role (soft delete om tidigare kopplingar finns)
  - create_permission, update_permission
  - assign_role_to_user, revoke_role_from_user
  - role_has_permission, user_has_permission
- Decorators:
  - @require_permission("HR_EMPLOYEE_EDIT") etc.
- Admin UI:
  - /admin/roles: lista, skapa, edit, delete
  - /admin/permissions: lista, skapa, edit
  - /admin/users: tilldela roller till användare
- Behåll befintliga endpoints för roles/permissions (legacy), genom adapter blueprint:
  - gamla routes ska finnas kvar men anropa rbac_service
  - payload shape ska hållas kompatibel (nycklar/format)
  - om gamla och nya format skiljer sig: mappa i compat.py

B) Employee Management
- CRUD + filter + detail tabs + audit

C) Leave / Frånvaro workflow
- pending/approved/rejected/cancelled
- approval routes + audit + notifications

D) Time Tracking
- weekly timesheet + entries + submit/lock/unlock

E) Documents
- upload + category + visibility + access control

F) HR Cases
- cases + comments + assignment

G) Onboarding
- template + plan + items + reminders

H) Audit & Activity
- auditlogg + adminvy med filter
- activity feed dashboard

========================
4) OMSTRUKTURERA BEFINTLIGA VIEWS / ROUTES
========================
Du ska refaktorera den befintliga appen till denna nya struktur:
- Identifiera befintliga views/routes/templates/static som rör:
  - auth
  - users
  - roles/permissions
  - eventuella “employee”/team-moduler
- Flytta gamla filer till /_old/ men behåll dem intakta.
- Skapa nya blueprints enligt /app/blueprints/*.
- Skapa legacy blueprint (/app/blueprints/legacy.py) som:
  - innehåller routes med gamla URL:er
  - kallar motsvarande nya services
  - returnerar samma JSON/HTML format som tidigare så att frontend inte bryts
- Om gamla templates används mycket:
  - skapa adapter-templates som extends nya layout.html men behåller gammal markup där nödvändigt
  - stegvis migrera markup till nya BEM blocks
- Behåll “skapa och ändra roller” fullt fungerande i både:
  - nya admin-sidor
  - gamla admin-sidor via legacy routes (eller redirect som bevarar funktion)

========================
5) BAKÅTKOMPATIBILITET: REGLER
========================
- Alla tidigare publika endpoints ska fortsätta fungera.
- Om du byter intern struktur: skapa wrapper/adapter istället för att radera.
- Om tidigare DB-tabeller för roles/permissions redan finns:
  - migrera INTE bort dem direkt
  - mappa nya modeller till befintliga tabeller om möjligt
  - annars skapa migrations som:
    - kopierar data
    - skapar views eller mapping
    - och lämnar gamla tabeller kvar tills allt är verifierat
- Lägg in en “compat test suite”:
  - tester som anropar gamla endpoints och säkerställer OK svar.

========================
6) UI/UX (STILRENT + EFFEKTIVT)
========================
- Topbar + sidebar + content
- BEM CSS blocks i /static/css/blocks
- Tables: sticky header, search, sort
- Modals: create/edit
- Toasts: success/error
- Empty states
- Mobile: sidebar drawer
- Dark theme default + light optional via data-theme

========================
7) SEED + DEMODATA
========================
- seed admin: admin@local / Admin123!
- seed roles + permissions (HR_*, EMPLOYEE_*, ADMIN_*)
- seed 5 employees, 3 leave requests, 2 cases, 1 onboarding template

========================
8) README + KÖRNING
========================
README.md ska beskriva:
- installation
- migrations
- starta app
- byta DB till postgres
- hur legacy endpoints funkar
- hur man lägger till permissions

========================
9) LEVERANS
========================
- Skriv all kod för alla filer (ingen pseudo-kod)
- Hela systemet ska vara körbart direkt
- Inga brutna imports
- Lägg TODO där du gjort antaganden om gamla systemet
- Om du stöter på konflikt mellan gammal och ny struktur: prioritera stabilitet + compat layer

BÖRJA DIREKT:
1) Skapa cleanup_plan.md
2) Skapa ny struktur
3) Implementera RBAC/auth + legacy adapter för roles/permissions
4) Implementera resten modul för modul
5) Skriv tests + README
