You are an expert full-stack refactoring assistant working inside an existing Python/Flask + HTML/CSS/JavaScript project that already contains a custom Gantt chart implementation.

Your task: COMPLETELY RESTRUCTURE AND REBUILD the Gantt chart system so that it behaves conceptually like Microsoft's own Gantt creator (Microsoft Project-style) while preserving the old implementation as a backup.

======================================================================
0. GENERAL RULES
======================================================================
- DO NOT access the internet. Use ONLY the code in this repository.
- READ and UNDERSTAND all existing Gantt-related code before you change anything.
- Preserve all existing functionality unless explicitly replaced by the new system.
- Use clear, consistent naming and comments in ENGLISH.
- Keep all UI labels and visible text in SWEDISH (reusing existing texts where possible).
- Follow the existing dark-blue app theme and CSS variable system if present.

Before modifying code:
1. SEARCH the project for all Gantt-related files and code:
   - JS files: e.g. `gantt.js`, `gantt_board.js`, `gantt-canvas.js`, etc.
   - HTML / Jinja templates: e.g. `gantt.html`, `project_detail.html`, sections with class names like `gantt-chart`, `gantt-canvas`, `gantt-toolbar`, etc.
   - CSS files: e.g. `gantt-board.css`, `gantt.css`, theme files with Gantt styles.
   - Flask routes / views / controllers that expose Gantt data and endpoints.
   - Database models and DAOs related to projects, tasks, Gantt ordering, etc.

2. CREATE A SHORT DESIGN PLAN FILE:
   - Add a file at project root named: `gantt_refactor_plan.md`
   - In this file, summarize:
     - Which files currently implement the Gantt system.
     - What data structures (DB tables, JS objects) are used.
     - Which endpoints/API routes exist for Gantt.
     - Your high-level plan for creating the new, Microsoft-style Gantt system.
   - Update this file at the end of your refactor to reflect the final structure.

======================================================================
1. PRESERVE OLD SYSTEM AS "_old"
======================================================================
For EVERY existing Gantt-related file you touch, PRESERVE the old version by renaming/duplicating it with a `_old` suffix.

Examples (adapt to actual filenames in the repo):

- `static/js/gantt.js`          → keep old as `static/js/gantt_old.js`
- `templates/gantt.html`        → keep old as `templates/gantt_old.html`
- `static/css/gantt-board.css`  → keep old as `static/css/gantt-board_old.css`

Rules:
- Do NOT delete or overwrite the old files.
- If you refactor a class or function heavily, you may:
  - Create a new module with `_new` or a better name, AND
  - Keep the old implementation in a file ending with `_old`.
- The "old" system should remain runnable in theory, but the main UI will use the NEW system.
- In places where the old code is still referenced, update references to the NEW system, but keep `_old` files in case they’re needed later.

======================================================================
2. HIGH-LEVEL GOAL FOR THE NEW GANTT SYSTEM
======================================================================
Implement a NEW Gantt system that:
- Conceptually mimics Microsoft Project-style Gantt:
  - A TASK GRID on the left (table view).
  - A TIMELINE CHART on the right.
  - Horizontal scrolling over time; vertical scrolling over tasks.
- Uses a clean, modular structure (separate JS modules, templates, and CSS).
- Has robust backend APIs for loading/saving tasks.
- Integrates with existing project and task data models.
- Uses drag-and-drop and resize interactions for bars on the timeline.
- Supports multiple zoom levels (Dag/Vecka/Månad).
- Looks and feels modern, responsive, and consistent with the current dark-blue theme.

======================================================================
3. DATA MODEL & DATABASE LAYER
======================================================================
Analyze the existing database tables for projects and tasks, e.g.:
- Project table (project, project_id, create_date, etc.)
- Task / activity table linked to project
- Any existing columns representing start/end dates, ordering, etc.

Then:
1. DEFINE a canonical "Gantt task" data structure used by the NEW system:

   Required fields (in DB and API responses where possible):
   - `id`                : unique task ID
   - `project_id`        : the parent project
   - `name`              : task name (Swedish label: "Aktivitet")
   - `description`       : optional description
   - `start_date`        : date (ISO 8601 string or equivalent)
   - `end_date`          : date
   - `duration_days`     : integer (computed or stored)
   - `percent_complete`  : integer 0–100 (% klart)
   - `assigned_to`       : optional string or user reference
   - `predecessors`      : list of task IDs (dependencies)
   - `sort_order`        : integer for vertical ordering in the Gantt view
   - `color`             : optional color or status indicator
   - `status`            : planned / påbörjad / klar (if existing in the app)

2. IF NECESSARY, ADD/MODIFY DATABASE COLUMNS:
   - Migrations must be backward compatible with existing data.
   - If this project uses raw SQL + DAO, extend existing CREATE TABLE statements and DAO methods.
   - If using an ORM, add fields to the models and migrations.
   - Where needed, create safe default values for existing rows.

3. IMPLEMENT DATA ACCESS FUNCTIONS:
   - For each project:
     - `get_gantt_tasks(project_id)` → returns all tasks with all required fields.
   - For saving and updating:
     - `update_gantt_task(task_id, payload)` for editing.
     - `create_gantt_task(project_id, payload)` for adding new tasks.
     - `delete_gantt_task(task_id)` for removing.
     - `reorder_gantt_tasks(project_id, order_list)` to update sort_order.

   - These functions must:
     - Validate inputs.
     - Ensure consistent date ranges (end_date >= start_date).
     - Handle concurrency gracefully if multiple updates occur.

======================================================================
4. BACKEND API (FLASK ENDPOINTS)
======================================================================
Build a clean set of JSON endpoints for the NEW Gantt system.

All endpoints should:
- Live under a consistent prefix, e.g. `/api/gantt/…`
- Return JSON with clear `{ "success": true/false, "data": …, "errors": … }`
- Use existing authentication/authorization patterns in the app.

Required endpoints (adapt to project conventions, but keep semantics):

1. `GET /api/gantt/project/<project_id>/tasks`
   - Returns all tasks for the project in the NEW Gantt format.

2. `POST /api/gantt/project/<project_id>/tasks`
   - Create a new task.
   - Request body: JSON with name, dates, etc.
   - Response: full created task with `id`.

3. `PUT /api/gantt/task/<task_id>`
   - Update task fields:
     - name, description
     - start_date, end_date
     - percent_complete
     - assigned_to
     - status, color, etc.
   - Also used for updates from drag/resize operations on the timeline.

4. `DELETE /api/gantt/task/<task_id>`
   - Soft delete or hard delete (follow existing conventions in the repo).

5. `POST /api/gantt/project/<project_id>/reorder`
   - Request body: ordered list of task IDs.
   - Updates `sort_order` for vertical ordering.

6. `PUT /api/gantt/task/<task_id>/predecessors`
   - Update dependency list for a task.

7. Optionally: endpoints for bulk update / save all.

Ensure:
- Existing project detail routes can easily embed the NEW Gantt view using these APIs.
- Any legacy endpoints still used by other parts of the app remain functional, or are clearly phased out while preserving `_old` versions.

======================================================================
5. FRONTEND ARCHITECTURE (NEW GANTT)
======================================================================
Create a NEW, modular frontend Gantt implementation that does NOT depend on large external JS frameworks (use vanilla JS and modern ES6 patterns unless the project already uses a specific framework).

Directory structure example (adapt to existing structure):

- `static/js/gantt/`
    - `gantt_new.js`             → main entry for the new system
    - `gantt_model.js`           → data fetching, state management
    - `gantt_grid.js`            → left grid (task list)
    - `gantt_timeline.js`        → right timeline (bars, scales, dependencies)
    - `gantt_interactions.js`    → drag, resize, zoom
- `static/css/gantt_new.css`     → main stylesheet for new Gantt
- `templates/gantt_new.html` or Gantt section inside project detail template.

Rules:
- Keep code modular and readable with clear responsibilities.
- Use class-based or function-module patterns with isolated concerns.
- Avoid inline JS in templates; initialize from a single script entrypoint.

======================================================================
6. UI LAYOUT & BEHAVIOR (MICROSOFT-STYLE GANTT)
======================================================================
Replicate the key UX of Microsoft Project-style Gantt editor.

6.1 Layout
- At the project detail page (or dedicated Gantt page), create a main section like:

  - Toolbar at the top:
    - Title: "Gantt-schema"
    - Hint/subtitle: "Dra i staplarna för att flytta datum. Klicka för att redigera."
    - Zoom buttons: "Dag", "Vecka", "Månad" (data-mode attributes).
    - Optional: buttons for expand/collapse or filters.

  - Main area below, split horizontally:
    - LEFT: Task grid (fixed width, scrollable vertically).
    - RIGHT: Timeline canvas (scrollable horizontally and vertically aligned with grid rows).

- Use a flex layout so that the left grid and right timeline stay aligned by row.

6.2 Task Grid (Left)
- Implement a table-like grid with columns similar to Microsoft Project:

  Columns (with Swedish headers):
  - "Aktivitet"         (task name, editable)
  - "Start"             (start date)
  - "Slut"              (end date)
  - "Varaktighet"       (duration, e.g. "5 dagar")
  - "% klart"           (percent complete)
  - "Ansvarig"          (assigned_to)
  - "Föregångare"       (predecessors, comma-separated IDs or names)

- Behavior:
  - Rows correspond 1:1 with tasks from the backend.
  - Inline editing:
    - Click a cell to edit.
    - On blur or Enter, save changes via the API.
  - New task:
    - A "Lägg till aktivitet" button that appends a new row and creates a task on the backend.
  - Delete task:
    - A small delete icon/button per row.
  - Reordering:
    - Allow drag-handle in each row to drag tasks up/down.
    - On drop, call `/api/gantt/project/<project_id>/reorder`.

- Visual:
  - Use the existing dark-blue theme CSS variables.
  - Keep header sticky when scrolling vertically.
  - Use subtle hover and focus styling.

6.3 Timeline (Right)
- Render a time scale at the top:
  - Depends on selected zoom mode:
    - Day view: show days with dates.
    - Week view: show weeks grouped by month.
    - Month view: show months and maybe week markers.
  - Use vertical grid lines for dates/weeks.

- Render bars for each task:
  - Horizontally positioned from `start_date` to `end_date`.
  - Vertically aligned with the corresponding row in the grid.
  - Color:
    - Use accent color for active tasks.
    - Optional variations for status or percent complete.

- Interactions:
  - Drag-to-move:
    - Grab the bar body to shift start and end dates together.
  - Resize:
    - Grab left/right edges to change start or end date.
  - On drag/resize end:
    - Compute new dates.
    - Call `PUT /api/gantt/task/<task_id>` with updated dates.
  - Show a tooltip or inline label with date range while dragging/resizing.

- Dependencies:
  - Represent predecessors as simple dependency arrows/lines between bars.
  - On the timeline, draw lines from the end of predecessor task to start of dependent task.
  - For now, a simple visual connection is enough.

- Today line:
  - Draw a vertical line for "idag" based on current date.

- Scrolling & syncing:
  - Horizontal scroll only affects the timeline.
  - Vertical scroll keeps grid and timeline in sync:
    - Use one scroll container, or sync two scroll elements.

6.4 Zoom Modes
- Implement buttons "Dag", "Vecka", "Månad" with data-mode attributes.
- Clicking a zoom button:
  - Updates active state (CSS class "active").
  - Recalculates scale and grid spacing in the timeline.
  - Re-renders the bars with appropriate widths/positions.
- Ensure performance is acceptable for typical project sizes.

======================================================================
7. UX & DESIGN DETAILS
======================================================================
- Use the existing color variables and theme (likely defined in :root: `--bg`, `--bg-alt`, `--accent`, etc.).
- Maintain a consistent dark-blue background, with readable text and clear contrast.
- Make the Gantt area responsive:
  - On smaller screens, allow horizontal scrolling.
  - The grid may collapse some less important columns or allow horizontal scroll for the grid.
- Add subtle animations:
  - Fade-in of bars when data loads.
  - Smooth transitions when dragging/resizing.

- Error handling:
  - If API calls fail, show a non-blocking message (e.g. toast or inline text) in Swedish.
  - Ensure the UI recovers gracefully and reverts local changes if necessary.

======================================================================
8. INTEGRATION WITH EXISTING PAGES
======================================================================
- Identify where the current Gantt is embedded (project detail view, dedicated /gantt route, etc.).
- Replace the OLD Gantt UI with the NEW one in the main user flow, while keeping the old templates as `_old` backups.
- Ensure:
  - Project selection still works.
  - Links from project list to project detail (with Gantt) remain functional.
  - Any filters or tabs that previously existed still function or are improved.

- If there is a "Gantt overview" page for multiple projects:
  - Either adapt it to reuse the new Gantt components, or keep the old overview but clearly separate the new per-project Gantt.

======================================================================
9. CODE QUALITY & COMMENTS
======================================================================
- Add clear comments at the top of NEW Gantt JS and Python files explaining:
  - Purpose of the file.
  - Major classes/functions.
- Document the NEW API endpoints and expected JSON shapes in `gantt_refactor_plan.md` or a small section in existing docs.
- Leave TODO comments where additional improvements would be nice but are not essential right now.

======================================================================
10. FINAL CHECKLIST
======================================================================
Before you finish:

1. Ensure all `_old` Gantt files exist and contain the original code.
2. Ensure the NEW Gantt system:
   - Loads task data from the backend.
   - Displays the task grid and timeline together.
   - Allows creating, editing, reordering, and deleting tasks.
   - Allows dragging and resizing bars to change dates.
   - Supports zoom (Dag/Vecka/Månad) correctly.
3. Verify the dark-blue theme is consistent with the rest of the app.
4. Check there are no console errors or Python exceptions in normal use.
5. Update `gantt_refactor_plan.md` with:
   - Final file list.
   - Endpoint list.
   - Data model summary.
   - Short note on how to switch back to `_old` if ever needed.

Now, perform this refactor and implement the NEW Gantt system according to the above specification.
