# Cleanup Plan

## Purpose
This document tracks what should be cleaned up, preserved, or isolated as the app evolves toward a unified Construction ERP without breaking current demo and baseline flows.

## Current Principles
- Preserve working code unless there is a clear refactor reason.
- Prefer extraction and consolidation over deletion.
- If a module is replaced, move risky or legacy behavior to `*_old` rather than silently removing it.
- Keep the app runnable during cleanup.

## Priority Cleanup Areas

### 1. Generated CRUD Layer
- Problem:
  - `app/views/generated/generated_views.py` contains a very large shared CRUD surface with weak domain boundaries.
- Direction:
  - keep it operational
  - treat it as shared platform/legacy layer
  - gradually move user-facing domain behavior into explicit domain blueprints/services
- Preservation rule:
  - do not delete the generated layer until explicit replacements exist

### 2. Project Domain Route Sprawl
- Problem:
  - `app/views/projects/project_views.py` mixes project CRUD, planning, logbook, budget, cost estimate, deviations, and diary logic.
- Direction:
  - split gradually into clearer domain slices such as project_core, planning, logbook, and estimating
  - preserve existing routes during the split
- Preservation rule:
  - route behavior should remain stable while services are extracted

### 3. Client / Company / CRM Split
- Problem:
  - client, company, contract, contact, and pipeline logic is spread across multiple files with mixed page/API concerns.
- Direction:
  - converge toward a clearer CRM/customer domain boundary
  - retain current route prefixes while reorganizing implementation

### 4. Legacy Compatibility Routes
- Problem:
  - legacy wrappers exist and should remain explicit rather than implicit.
- Direction:
  - keep compatibility routes where they reduce breakage
  - move risky or superseded implementations to `_old` once replacements are in place

### 5. Mixed View / Service Responsibilities
- Problem:
  - several routes still do validation, persistence, and orchestration inline.
- Direction:
  - continue extracting business logic into services
  - standardize validation and authorization near the route boundary

## Candidate `_old` Targets
- legacy project UI variants already represented by `project_gantt_old`
- future dashboard or document rewrites if they require side-by-side migration
- risky generated/user-facing CRUD replacements once explicit domain modules exist

## Not Cleanup Targets Yet
- seeded demo flows currently covered by baseline tests
- feature-flagged PPP baseline
- doctor/smokecheck/bootstrap paths
- auth/session/security hardening already in active use
