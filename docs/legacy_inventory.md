# Legacy Inventory

## Purpose
This document records legacy or transitional areas that should be preserved, isolated, or treated carefully during ERP refactor work.

## Current Legacy / Transitional Areas

### Legacy Route Wrappers
- `app/views/legacy/legacy_routes.py`
- role:
  - maintains backward-compatible wrappers into current project functionality

### HR Legacy Prefix
- `/hr_management/*`
- role:
  - compatibility surface that still delegates into the modern HR module

### Generated CRUD Layer
- `app/views/generated/generated_views.py`
- role:
  - broad shared CRUD surface, low cohesion, candidate for gradual replacement
- status:
  - keep operational but avoid expanding user-facing dependence on it

### Old Gantt Template
- `app/templates/views/project_gantt_old.html`
- role:
  - preserved prior implementation
- status:
  - keep as explicit old variant until planning refactor settles

## Candidates For Future `_old` Moves
- large project view slices when split into dedicated submodules
- dashboard variants if a new unified dashboard shell replaces current view composition
- document flows if upgraded into a more coherent document-management domain

## Inventory Rules
- Do not silently delete legacy behavior that still protects compatibility.
- If a replacement is built beside a legacy version, update this file immediately.
- Every `_old` move should also be reflected in `migration_plan.md` and `flask_refactor_map.md`.
