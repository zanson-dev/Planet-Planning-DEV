# Dashboard QA Checklist

## Core flows
- Create dashboard, edit name/description, and verify slug uniqueness.
- Add widgets from library, drag, resize, save layout, and reload page.
- Duplicate widget and dashboard.
- Export JSON and import JSON (admin only).

## Data + widgets
- KPI number renders value + delta with formatting options.
- Trend line renders and updates on refresh.
- Table widget respects column allowlist and filters.
- Project status summary and gantt health return data.
- Announcement widget renders text safely.
- Clock/focus shows time and top tasks.

## Permissions
- Non-owner can view only if permission exists.
- Edit/share denied without permission.
- Custom data source (`custom.*`) blocked for non-admin.
- Widget permissions enforced by `permissions_needed`.

## Kiosk
- Display route renders in kiosk mode.
- PIN protection works and persists per session.
- ESC prompt exits kiosk.

## Regression
- Existing routes and navigation still load.
- No console errors in dashboard builder.
