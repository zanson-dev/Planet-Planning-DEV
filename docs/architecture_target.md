# Architecture Target

## Purpose
This document captures the intended medium-term target architecture for evolving the current Flask app into a more unified Construction ERP without abandoning the existing structure.

It should now also be read together with `docs/construction_project_structure.md`, which defines the intended enterprise-level project hierarchy, project command structure, WBS shape, finance/procurement/production/document groupings, and lifecycle stages.

## Target Characteristics
- Flask application factory remains the runtime entrypoint.
- Blueprint-based routing remains the organizing model.
- Business logic should continue moving out of views and into services.
- Shared permissions, audit, diagnostics, and UI primitives should be centralized.
- Legacy paths may remain temporarily, but should be explicit.

## Target Domain Shape

### Core Platform
- auth
- shell/navigation
- permissions
- audit/logging
- diagnostics/health
- shared UI system

### Business Domains
- projects
- planning/gantt
- estimating
- finance/invoices
- HR/resources
- CRM/clients/companies/contracts/contacts/opportunities
- dashboards/reporting
- AI/PPP

### Target Project Shape
- corporate context above project should be representable over time:
  - company
  - business area
  - region
  - department/division
  - portfolio
  - project
- project internals should evolve toward explicit slices rather than one broad project bucket:
  - overview/governance/contract
  - finance
  - planning
  - procurement
  - production
  - quality and safety
  - documents and drawings
  - resources
  - risks
  - reporting
- WBS-oriented structures should be possible without overloading gantt tasks alone:
  - phase
  - sub area
  - work package
  - activity
  - task

### Legacy / Transitional Layer
- generated CRUD APIs
- legacy wrappers and compatibility routes
- future `*_old` modules created during phased replacements

## Desired Structural Direction
- smaller domain blueprints
- thinner routes
- more explicit service ownership
- fewer mixed responsibilities inside a single large view module
- clearer difference between user-facing domain APIs and generic/generated CRUD

## Must Stay Stable During Refactor
- `create_app()`
- smokecheck and doctor flows
- seeded demo routes
- PPP feature-flag behavior
- security baseline and authorization gates

## Refactor Heuristic
- If a module is large but stable, split internally first.
- If a module is risky, preserve old behavior beside a cleaner version.
- If a route is demo-critical, do not break its contract without a migration wrapper.
