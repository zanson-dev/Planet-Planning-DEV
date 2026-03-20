# UI Unification Plan

## Purpose
This document connects the Construction ERP refactor with the Legendary UI work so the app evolves toward one coherent product experience instead of isolated visual upgrades.

## Current UI Reality
- demo guidance and empty states are already stronger across key flows
- navigation and route ownership are partly documented
- visual consistency still varies across modules
- large domain areas still expose different interaction patterns and markup styles

## Unification Goals
- one shared layout language
- one shared component vocabulary
- one shared form and table behavior model
- one clear distinction between primary workflows, support tools, and admin utilities

## Priority Areas

### 1. Shell and Navigation
- unify top-level navigation, page framing, page titles, and action placement

### 2. Project Execution Flows
- align project details, planning, logbook, budget, and cost estimate views

### 3. CRM / Client Domain
- align clients, companies, contracts, contacts, reports, and settings into one coherent experience

### 4. HR / Admin / Finance
- reduce visual drift between forms, lists, and support/admin pages

## Refactor Coordination Rules
- UI refactors should follow domain boundaries, not random page-by-page styling
- when a major module is reworked, update both this file and `docs/legendary_ui.md` alignment notes
- avoid creating a “new UI island” beside untouched modules without documenting the migration path
