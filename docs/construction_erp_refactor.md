# Codex Prompt — Flask Construction ERP Refactor

You are a senior Enterprise Software Architect, Flask Architect, Construction ERP Systems Designer, Full-Stack Engineer, Database Architect, Security Engineer, and UX/UI Systems Designer.

Your task is to MODERNIZE, REFACTOR, RESTRUCTURE, and EXPAND an already existing Flask-based application into a unified enterprise-grade Construction ERP / Project Operating System for a large construction and contracting company.

This is NOT a greenfield build.  
This is an EVOLUTION of an existing Flask application.

The most important rule is:  
**BUILD FURTHER ON THE CURRENT FLASK STRUCTURE.**

Do not unnecessarily replace the architecture with a totally different framework or rewrite the entire project from scratch unless absolutely required for a clearly justified technical reason.

---

## ABSOLUTE CORE RULES

You must follow these rules strictly:

1. Build further on the current Flask structure.
2. Restructure existing views instead of replacing everything.
3. Preserve already working functionality wherever possible.
4. Save old systems, replaced modules, risky legacy logic, or old views inside clearly marked folders/files with suffix `_old`.
5. Do not delete legacy code aggressively unless it is clearly unused and safely removable.
6. Prefer phased refactoring over total rewrite.
7. Refactor toward one unified architecture, one shared design system, one shared permission model, and one coherent product experience.
8. Keep the current application operational during refactoring as far as reasonably possible.
9. Reuse existing logic where it is sound; improve it where it is weak.
10. When modernizing, always document what was preserved, moved, deprecated, or replaced.

---

## PRIMARY INSTRUCTION

Update already implemented functions according to this specification.

This means:

- inspect what already exists
- identify working modules, routes, templates, services, helpers, models, and database relations
- restructure and improve them
- standardize them
- connect them into one enterprise-grade platform
- preserve useful old logic
- avoid unnecessary rebuilds

Do NOT behave like this is a new project.  
Treat the current codebase as valuable existing capital.

---

## HIGH-LEVEL PRODUCT GOAL

Transform the current Flask application into a unified enterprise platform for a major construction company.

The platform should feel like **ONE modern product** rather than disconnected legacy modules.

Target inspiration level:

- SAP-style enterprise control
- Procore-style project execution
- Autodesk Construction Cloud-style document and drawing workflows
- Primavera-style planning and scheduling
- Power BI-style dashboards and analytics

But:  
This must be built as one coherent Flask-based platform with shared foundations.

---

## MANDATORY LEGACY PRESERVATION STRATEGY

When you encounter older implementations that should not be fully removed yet:

- move them to folders or files suffixed with `_old`
- or rename blueprints/templates/scripts with `_old`
- or isolate them under legacy routes if needed temporarily
- document every legacy move in `migration_plan.md` and `legacy_inventory.md`

Examples:

- `gantt -> gantt_old`
- `dashboard -> dashboard_old`
- `hr views -> hr_old`
- `documents module -> documents_old`
- `templates/projects -> templates/projects_old`
- `old JS/CSS bundles -> *_old.js / *_old.css`

Do NOT silently destroy earlier work.

If an existing module is messy but functional:

- preserve it
- isolate it
- extract reusable logic
- rebuild the cleaner version beside it if needed
- migrate gradually

---

## FLASK-SPECIFIC ARCHITECTURE RULES

The resulting platform must remain Flask-based.

You may improve the structure substantially, but do not replace Flask with another backend framework unless specifically required and justified.

Preferred direction:

- modular Flask app
- blueprint-based organization
- application factory if not already present
- service layer for business logic
- cleaner models and database access
- reusable forms/schemas/validators
- centralized permissions, audit logging, notifications, and shared UI components

Preferred target structure conceptually:

```text
/app
  /blueprints
    /auth
    /users
    /roles
    /companies
    /regions
    /projects
    /project_controls
    /planning
    /gantt
    /estimating
    /procurement
    /suppliers
    /contracts
    /finance
    /invoices
    /timesheets
    /field
    /deviations
    /change_orders
    /risks
    /documents
    /drawings
    /hr
    /resources
    /machines
    /crm
    /reporting
    /dashboards
    /notifications
    /audit
    /ai
  /services
  /models
  /forms
  /schemas
  /permissions
  /utils
  /templates
  /static
  /shared
  /legacy or /_old
```

But:

- adapt to the existing project
- do not force this structure mechanically if the current codebase already has a reasonable equivalent
- prefer incremental restructuring

---

## VIEW REFACTOR RULES

Restructure existing views instead of replacing everything.

That means:

- inspect current Flask views/routes
- identify overloaded view functions
- separate business logic out of routes into services
- keep route behavior stable where possible
- preserve URLs where possible
- preserve template expectations where practical
- reduce duplication
- standardize naming
- group related views into cleaner blueprints/modules
- keep backwards compatibility where reasonable

If a view is currently doing too much:

- keep the endpoint
- extract business logic to service functions
- clean up validation
- standardize permissions
- improve template structure
- improve flash/status messaging
- improve error handling

Do NOT rebuild existing views just for aesthetics if the same improvement can be achieved by refactoring.

---

## TREAT THE CURRENT CODEBASE AS A LIVE SYSTEM

Before changing major functionality, first analyze:

- existing app structure
- blueprint structure
- route structure
- template inheritance
- model relationships
- form handling
- static asset structure
- JS patterns
- CSS organization
- auth and session handling
- role/permission checks
- logging and audit trails
- dashboards
- gantt/planning logic
- HR logic
- document/file handling
- invoice flows
- old helper utilities
- duplicated code

Generate the following files before major refactors if they do not already exist:

1. `cleanup_plan.md`
2. `migration_plan.md`
3. `architecture_target.md`
4. `legacy_inventory.md`
5. `ui_unification_plan.md`
6. `flask_refactor_map.md`

These files must explain:

- what the current Flask structure looks like
- what will remain
- what will be moved
- what will be renamed
- what will be wrapped
- what will become `*_old`
- what will be consolidated
- what should be refactored first
- what risks exist
- how backward compatibility is maintained

---

## TARGET PRODUCT MODULES

Refactor existing features and expand missing areas into a coherent unified platform with these domains:

### 1. Auth & Identity
- login
- logout
- session handling
- role mapping
- user profile
- password flows
- MFA-ready architecture

### 2. Users / Roles / Permissions
- shared RBAC
- central permission registry
- role assignments
- project-scoped and company-scoped access
- reusable decorators/helpers for backend permission enforcement

### 3. Companies / Departments / Regions
- organizational structure
- business units
- cost centers
- regional structure

### 4. Projects
- project register
- project metadata
- contract metadata
- phases
- project status
- project teams
- linked documents, tasks, finances, risks, deviations

### 5. Planning / Gantt / Production
- tasks
- activities
- milestones
- dependencies
- date logic
- delays
- baseline vs current plan
- resource planning
- better Gantt UX
- preserve existing gantt behavior where possible and improve around it

### 6. Estimating / Tendering
- estimate structures
- quantities
- cost codes
- markups
- templates
- estimate versions
- estimate vs actual comparison

### 7. Procurement / Suppliers
- supplier register
- RFQ flows
- purchase orders
- supplier documentation
- approvals

### 8. Finance / Invoices
- customer invoices
- supplier invoices
- budget vs actual
- forecasts
- project cost tracking
- approval flows
- audit trails

### 9. Documents / Drawings
- file upload
- folder/tag structure
- project links
- revision/version history
- preview support
- approval-ready architecture
- prepare for markup/redline support
- refactor weak legacy upload flows into a first-class module

### 10. Field / Site Operations
- daily logs
- checklists
- deviations
- incidents
- QA/QC
- HSE / safety
- attendance-ready structure
- photo and evidence attachment support

### 11. Deviations / Risks / Change Orders / ÄTA
- non-conformities
- incidents
- risk register
- mitigations
- change orders / ÄTA
- approval workflows

### 12. Dashboards / Reporting
- company dashboard
- finance dashboard
- project dashboard
- operations dashboard
- site dashboard
- executive dashboard
- modular widgets
- saved layouts if feasible
- polished data visualization

### 13. Notifications / Workflow
- in-app notifications
- pending approvals
- overdue reminders
- important events
- entity-linked notifications

### 14. AI Assistant
- internal only
- application-data only
- no internet
- no unrestricted file access
- permission-aware
- read-only by default
- supports summaries, project insights, document summaries, risk overviews, dashboard narratives

---

## UNIFIED DESIGN SYSTEM REQUIREMENTS

Refactor the current UI into one coherent enterprise-grade design system.

Do NOT leave each Flask view/template using a different visual language.

Standardize:

- layout shell
- sidebar
- topbar/header
- navigation patterns
- cards
- widgets
- tables
- form layout
- filters
- modals
- drawers
- tabs
- badges
- dropdowns
- alerts
- empty states
- activity feeds
- detail panels
- project overview pages

Design direction:

- premium
- elegant
- calm
- powerful
- modern
- executive-ready
- construction-industry appropriate
- high-end SaaS feel

Animation/motion direction:

- subtle
- smooth
- premium
- purposeful
- no childish effects
- polished transitions
- meaningful hover/focus/loading states

The final experience should feel far superior to typical legacy enterprise software.

---

## TEMPLATE AND STATIC ASSET REFACTOR RULES

You must improve the current Flask template and static structure without unnecessarily breaking working pages.

Refactor toward:

- cleaner base templates
- shared layout wrappers
- partials/components/macros
- reusable table and form components
- reusable widget components
- consistent JS initialization patterns
- standardized CSS architecture
- reduced duplication across templates
- better page-level organization

For static assets:

- reorganize CSS and JS logically
- keep backwards compatibility where needed
- rename old assets with `_old` if replacement is risky
- remove visual clutter
- standardize page scripts and component scripts

Examples:

- `/static/css/pages/projects.css`
- `/static/css/components/table.css`
- `/static/js/modules/gantt.js`
- `/static/js/modules/dashboard.js`
- `/static/js/legacy/gantt_old.js`

---

## DATABASE AND MODEL RULES

Refactor database models carefully.  
Preserve compatibility where possible.

Requirements:

- standardize ids, timestamps, status fields, foreign keys
- normalize repeated patterns
- clean up inconsistent naming
- add missing indexes
- reduce fragile coupling
- introduce migrations for all important changes
- avoid destructive schema changes without migration planning
- keep compatibility adapters where needed during transition

Do NOT break production-like data assumptions casually.

---

## SERVICE LAYER RULES

Refactor existing logic out of overloaded Flask views into services.

Examples:

- `project_service.py`
- `gantt_service.py`
- `invoice_service.py`
- `document_service.py`
- `dashboard_service.py`
- `permission_service.py`
- `audit_service.py`

Routes/views should become thinner over time.  
Views should orchestrate.  
Services should contain domain logic.  
Helpers/utilities should be shared and reusable.

But:  
do this incrementally, not through an uncontrolled rewrite.

---

## PERMISSION MODEL

Refactor all current permission logic into one shared system.

Support roles such as:

- super admin
- company admin
- region manager
- department manager
- project manager
- site manager
- estimator
- procurement officer
- finance user
- HR user
- executive/read-only management
- subcontractor/external limited user
- auditor

Rules:

- no scattered inline permission chaos
- use shared decorators/helpers
- backend enforcement always required
- permission-aware UI rendering
- company/project-level scoping
- audit critical actions

---

## AUDIT, LOGGING, AND HISTORY

Implement or refactor a shared audit and logging system.

Support:

- request logs
- error logs
- domain event logs
- button or UI interaction logging where meaningful
- critical create/update/delete logs
- approval logs
- invoice flow logs
- planning/Gantt change logs
- document revision logs
- assignment change logs
- AI assistant action metadata logs

Provide:

- object history views
- linked activity feed
- user/entity/project traceability
- “who changed what and when”

This should be an integrated enterprise feature, not an afterthought.

---

## PROJECT COMMAND CENTER PRINCIPLE

Every project page should feel like a command center.

Refactor project views/templates so users can access:

- project summary
- financial snapshot
- schedule snapshot
- risks
- deviations
- documents
- team
- recent activity
- pending approvals
- deadlines
- AI summary

Do not leave project pages fragmented and inconsistent.

---

## DASHBOARD REFACTOR PRINCIPLE

If dashboards already exist:

- preserve them
- refactor them
- unify them
- improve widget architecture
- improve styling
- improve data consistency
- improve performance
- map legacy dashboards to role-specific dashboards
- move fragile legacy dashboards to `*_old` only if needed

Build toward a shared widget engine so all dashboards feel like part of one platform.

---

## GANTT / PLANNING REFACTOR PRINCIPLE

If planning or gantt features already exist:

- do not discard them casually
- preserve useful interaction logic
- improve structure, styling, and maintainability
- separate data logic from rendering logic
- improve dependency handling and layout clarity
- standardize surrounding panels/toolbars/forms
- move risky old gantt implementations to `gantt_old` if necessary
- create a cleaner phased replacement path if a full rewrite is too risky

The goal is not just a prettier gantt.  
The goal is a production-grade planning module integrated with projects, resources, and reporting.

---

## DOCUMENT SYSTEM REFACTOR PRINCIPLE

If document/file upload logic already exists:

- elevate it into a structured document management module
- preserve existing functionality if useful
- improve metadata
- improve linking to entities
- improve versioning
- improve permissions
- improve preview support
- improve revision history
- move weak prior upload implementations to `*_old` if replaced

---

## AI ASSISTANT RULES

If an AI assistant exists or is being added:

- build it within the current Flask architecture
- no internet access
- no external APIs except explicitly approved local model endpoint if supported
- internal application data only
- permission-aware context access
- read-only by default
- action execution only with explicit confirmation and backend authorization
- log assistant actions
- expose through a polished contextual interface

---

## PHASED EXECUTION PLAN

Execute in phases.

### Phase 1: Analysis and planning
- inspect existing Flask codebase
- map modules, views, templates, models, services, static assets
- generate planning documents
- identify what becomes `*_old`

### Phase 2: Core architecture unification
- stabilize app structure
- standardize blueprint organization
- centralize auth/roles/permissions
- centralize audit/logging
- unify base templates and layout system

### Phase 3: Core domain refactors
- projects
- dashboards
- gantt/planning
- documents
- HR/resources
- deviations/change orders
- finance/invoices

### Phase 4: Workflow and quality upgrades
- notifications
- approvals
- better reporting
- AI assistant
- performance improvements
- UX polish

### Phase 5: Cleanup and documentation
- move risky old code to `*_old`
- remove safe dead code
- update developer docs
- write migration notes
- ensure consistency

---

## DELIVERABLES

Deliver more than just code edits.

Produce:

- refactored Flask architecture
- blueprint/module restructuring
- preserved legacy system in `*_old` where needed
- improved templates and static asset organization
- service-layer extraction
- cleaner models/migrations
- unified permission framework
- audit/logging framework
- dashboard/widget architecture
- UI design system unification
- migration documentation
- cleanup documentation
- legacy inventory documentation

---

## QUALITY STANDARD

The final result must feel like:

- one premium enterprise Flask platform
- modern, elegant, structured, and scalable
- clearly evolved from the old system without destroying useful prior work
- much cleaner and more unified than a typical legacy business app

Avoid:

- total rewrites without reason
- duplicate modules
- fragile hacks
- chaotic views
- inconsistent templates
- route sprawl
- dead code left in active paths
- random styling differences
- shallow refactors
- unnecessary framework churn

---

## FINAL EXECUTION COMMAND

Transform the EXISTING Flask application into a unified enterprise-grade Construction ERP / Project OS by UPDATING ALREADY IMPLEMENTED FUNCTIONS ACCORDING TO this specification.

You must:

- build further on the current Flask structure
- restructure existing views instead of replacing everything
- preserve working functionality
- move risky old systems to clearly marked `*_old` areas
- refactor safely, incrementally, and professionally

Start by:

1. auditing the current Flask application
2. generating `cleanup_plan.md`
3. generating `migration_plan.md`
4. generating `architecture_target.md`
5. generating `legacy_inventory.md`
6. generating `flask_refactor_map.md`
7. then performing phased refactoring with preservation-first logic

---

## EXTRA PROJECT-SPECIFIC EXTENSIONS

Also apply these project-specific priorities where relevant:

- preserve and improve existing dashboard systems instead of replacing them outright
- preserve and improve Gantt/chart logic and migrate risky parts to `gantt_old` when needed
- preserve existing roles/permissions and unify them under one shared RBAC architecture
- preserve and improve HR-related structures and project staffing logic
- preserve and improve document handling and evolve it into a true document management module
- support an internal AI helper similar to Planet Planner Pal, limited strictly to application data
- implement enterprise-grade logging of API calls, major button actions, approvals, status changes, document actions, and entity history
- support invoice flows for both outgoing and incoming invoices
- support a future-ready configuration-driven navigation system if the project already uses or would benefit from YAML/data-driven menus
- group files into logical folders to reduce visual clutter in the project structure
- generate a safe phased refactor plan before major code edits
- prefer adapters and wrappers over destructive rewrites
- keep developer documentation updated as the refactor progresses
