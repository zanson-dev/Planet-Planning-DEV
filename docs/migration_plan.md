# Migration Plan

## Purpose
This document describes how the app should migrate from a broad legacy/business-app shape toward a unified Construction ERP / Project OS while preserving running functionality.

## Migration Rules
- Do not rewrite the whole app at once.
- Preserve URLs where practical.
- Keep demo-critical flows green during migration.
- Move risky replaced logic into `*_old` when a side-by-side transition is safer.
- Update this file when a refactor changes route ownership or domain boundaries.

## Phase Order

### Phase 1: Analysis Baseline
- map current route groups
- map owner files
- map which modules are demo-critical
- identify legacy candidates for `_old`

### Phase 2: Shared Foundations
- centralize permissions and security controls
- centralize audit/logging expectations
- align shared layout and design system work with Legendary UI
- keep feature flags intact during restructuring

### Phase 3: Domain Consolidation
- split oversized project module into clearer subdomains
- converge client/company/contracts/contacts/opportunities into a CRM domain
- clarify admin/system/settings responsibilities
- isolate generated CRUD as legacy/shared platform layer

### Phase 4: Legacy Isolation
- move superseded implementations into `_old`
- keep wrappers or legacy routes only where they preserve compatibility
- document what was moved and why

### Phase 5: Final Unification
- align templates, services, and permissions with final domain boundaries
- remove safe dead code only after replacements are verified
- ensure roadmap, tests, and docs reflect the new structure

## Backward Compatibility Strategy
- preserve route contracts where feasible
- preserve template expectations where practical
- prefer wrapper routes over breaking renames
- use smokecheck and baseline tests as migration safety rails

## Immediate Refactor Candidates
- `app/views/projects/project_views.py`
- `app/views/generated/generated_views.py`
- `app/views/clients/*`
- `app/views/companies/*`
- cross-cutting permission and validation behavior around mutating routes
