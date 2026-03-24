YOU ARE CODEX. YOU WILL IMPLEMENT A FULLY WORKING NODE-BASED BLUEPRINT EDITOR (UNREAL-LIKE BLUEPRINTS) INSIDE MY EXISTING PLANET PLANNER FLASK APP.
THIS MUST INTEGRATE WITH MY CURRENT DARK-BLUE THEME, BEM CSS STRUCTURE, SQLITE DB PATTERN, ROUTING, AND LOGGING SYSTEM.
THE OLD SYSTEM MUST BE PRESERVED IN /_old/ WITHOUT BREAKING EXISTING ROUTES.

# 0) ABSOLUTE RULES
- DO NOT BREAK existing endpoints, templates, or static files.
- BEFORE modifying anything existing: create branch "cleanup-safe" (if git exists) and generate cleanup_plan.md with proposed file moves/edits.
- Preserve any existing gantt system as-is. New system is ADDITIVE.
- Any replaced/rewritten file must be backed up into /_old/<timestamp or name>/...
- Implement a working MVP end-to-end: UI + API + DB + save/load + compile + run + debugger highlight.
- Use BEM naming everywhere in CSS, and keep files grouped under /static/css/blocks and /static/js/...
- No heavy JS frameworks. Use ES modules.

# 1) TARGET FEATURE
Add a new “Blueprint Editor” module to Planet Planner:
- Route (page): GET /blueprint-editor
- Optional: GET /blueprint-editor/<graph_id> to open a specific graph
- New backend API under /api/blueprints/...
- Store graphs in SQLite with versioning (like your other tables).
- UI: dark-blue dev-tool style with:
  - top toolbar
  - left canvas (nodes)
  - right inspector
  - bottom console/log panel

# 2) FOLDER/FILE PLAN (IN EXISTING PROJECT)
Create these NEW files/folders (do not mix into gantt unless shared utils exist):

/blueprints/
  __init__.py
  bp_routes.py          # Flask routes for page(s)
  bp_api.py             # REST API endpoints
  bp_service.py         # orchestration
  bp_dao.py             # DB access
  bp_models.py          # typed dicts / dataclasses
  bp_validators.py      # graph validation + type rules
  bp_compiler.py        # compile to IR
  bp_runtime.py         # runtime execution + step debugger
  bp_events.py          # websocket/sse events broker
/db/
  blueprint_schema.sql  # appended schema/migration snippet
  migrate_blueprints.py # migration runner (safe, idempotent)

/templates/
  blueprint_editor.html # extends layout.html (your base layout)

/static/css/blocks/
  blueprint-editor.css  # main layout and components
  blueprint-node.css
  blueprint-pin.css
  blueprint-wire.css
  blueprint-toolbar.css
  blueprint-inspector.css
  blueprint-console.css
  blueprint-context-menu.css

/static/js/blueprints/
  index.js              # entrypoint for blueprint editor page
  api.js
  state.js
  viewport.js
  grid.js
  selection.js
  nodes.js
  pins.js
  wires.js
  contextMenu.js
  inspector.js
  consolePanel.js
  undo.js
  clipboard.js
  serializer.js
  compilerClient.js
  runtimeClient.js
  debuggerUI.js
/static/js/components/
  splitpane.js          # if you don’t have it; otherwise reuse existing
  toast.js              # reuse if already exists, else create

/_old/
  (auto-backups of any touched legacy files)

Also create/update:
- /requirements.txt (ONLY add what is required: Flask-SocketIO optional, eventlet optional)
- README.md section: Blueprint Editor usage + shortcuts + debug

# 3) INTEGRATION WITH EXISTING APP
- Register a Flask blueprint module called "bp_editor" to avoid confusion with “blueprints” concept.
- In app.py (or factory), add:
  - from blueprints.bp_routes import bp_editor_routes
  - from blueprints.bp_api import bp_blueprint_api
  - register_blueprint for both
- If your project already has an “api” package, place bp_api.py there instead; BUT still keep module separation.

Logging integration:
- Use the app’s existing logging system if present.
- If there is a logging service/middleware, call it on:
  - every API request: method, path, payload size, response status
  - every editor action event (frontend) posted in batches (optional)
  - compile results and runtime events
- If no centralized logger exists, create:
  - /blueprints/bp_logger.py using Python logging to file in /logs/blueprints.log
  - DO NOT break existing logs

# 4) DATABASE (SQLITE) – VERSIONED GRAPHS
Create tables (idempotent migrations):
- blueprint_graphs (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
  )
- blueprint_graph_versions (
    id TEXT PRIMARY KEY,
    graph_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(graph_id) REFERENCES blueprint_graphs(id)
  )
- blueprint_runtime_sessions (
    id TEXT PRIMARY KEY,
    graph_id TEXT NOT NULL,
    status TEXT NOT NULL,        -- running/paused/stopped/finished/error
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
  )

Indexes:
- idx_bp_versions_graph_id_version (graph_id, version)
- idx_bp_sessions_graph (graph_id)

Save logic:
- PUT save increments version and inserts a new row in blueprint_graph_versions.
- blueprint_graphs.updated_at is updated.

Seed:
- Create one demo graph “Demo: Print Hello” with Start -> Print("Hello") in seed or on first launch.

# 5) API SPEC (REST)
Prefix: /api/blueprints

Graphs:
- GET    /api/blueprints/graphs
- POST   /api/blueprints/graphs                 body: {name}
- GET    /api/blueprints/graphs/<id>            returns latest version payload
- PUT    /api/blueprints/graphs/<id>            body: full graph payload, saves new version
- DELETE /api/blueprints/graphs/<id>
- POST   /api/blueprints/graphs/<id>/export     returns JSON
- POST   /api/blueprints/graphs/import          multipart or json: payload -> creates new graph

Compile:
- POST /api/blueprints/graphs/<id>/compile
  returns {ok, errors:[{code,msg,node_id,pin_id}], warnings:[], ir:{...}}

Runtime:
- POST /api/blueprints/graphs/<id>/run          returns {session_id}
- POST /api/blueprints/runtime/<sid>/pause
- POST /api/blueprints/runtime/<sid>/continue
- POST /api/blueprints/runtime/<sid>/step
- POST /api/blueprints/runtime/<sid>/stop
- GET  /api/blueprints/runtime/<sid>/state      returns {status,current_node_id,variables,last_pin_values}

Events:
- Prefer WebSocket via Flask-SocketIO:
  namespace: /bp
  events:
    - runtime_event: {sid,type,node_id,pin_id,value,message,ts}
    - compile_event: {graph_id,type,message}
Fallback if websocket not possible:
- SSE endpoint: GET /api/blueprints/runtime/<sid>/events (text/event-stream)

# 6) FRONTEND PAGE (blueprint_editor.html)
Must extend the existing layout.html and include:
- your existing CSS base + add blueprint block CSS files
- your existing JS base + add /static/js/blueprints/index.js as type="module"

Layout:
- .bp-editor
  - .bp-toolbar (top)
  - .bp-workspace (main splitpane)
    - left: .bp-canvas
      - node layer (DOM)
      - wire layer (canvas)
      - grid layer (canvas or css background)
    - right: .bp-inspector
  - .bp-console (bottom, collapsible)

Use the app’s dark-blue CSS variables if they exist (ex: --bg, --bg-alt, --text-main, --accent, etc).
If not, define ONLY inside blueprint-editor.css while matching your theme.

# 7) UI INTERACTIONS (MUST IMPLEMENT)
Canvas:
- Pan: Space + drag OR middle mouse drag
- Zoom: Ctrl + wheel (zoom around cursor), clamp [0.25..2.5], show zoom % in toolbar
- Snap-to-grid toggle (default ON), grid size 16px

Nodes:
- Drag nodes via header
- Select: click; multi select shift+click
- Selection box: drag on empty canvas
- Delete: Del
- Duplicate: Ctrl+D
- Copy/paste: Ctrl+C / Ctrl+V (paste near cursor)
- Undo/redo: Ctrl+Z / Ctrl+Shift+Z (or Ctrl+Y)
- Focus: F (center viewport on selection)

Context menus:
- Right click canvas: Add Node (search input + categories)
- Right click node: Duplicate, Delete
- Right click pin: Break all links, Break selected link

Wires:
- Drag from output pin to input pin to connect
- Preview wire while dragging
- Click wire to select; Del removes
- Different visual style for exec wires vs data wires
- Highlight active node + wire during runtime events

Inspector:
- Shows selected node properties editable:
  - title
  - constants: value
  - variable nodes: variable name
- Shows live pin values during debug, and variables watch list

Console panel:
- Shows compile errors/warnings (click jumps to node)
- Shows runtime log (Print node + internal runtime logs)

# 8) GRAPH DATA MODEL (JS + PY MUST MATCH)
Graph payload format (single source of truth):
{
  "meta": {"name": "...", "created_at":"...", "updated_at":"..."},
  "nodes": [
    {
      "id":"uuid",
      "type":"Start|Print|Branch|Delay|Number|String|Add|Concat|Equals|ToString|GetVar|SetVar|Comment",
      "title":"...",
      "pos":{"x":123,"y":456},
      "props":{...},                 # node-specific editable properties
      "inputs":[{"id":"uuid","name":"...","kind":"exec|data","dir":"in","data_type":"exec|number|string|bool|any","default":...}],
      "outputs":[{"id":"uuid","name":"...","kind":"exec|data","dir":"out","data_type":"exec|number|string|bool|any"}]
    }
  ],
  "links": [
    {"id":"uuid","from_pin":"uuid","to_pin":"uuid","kind":"exec|data"}
  ]
}

Rules:
- links must be from out -> in only
- exec pins only connect exec
- data pins must be type compatible (exact or any)
- each input pin max 1 connection; output can connect many
- prevent self-link on same node if it causes invalid flow; at least warn

# 9) NODE LIBRARY (DEFAULT)
Implement definitions centrally so adding nodes is easy:
Exec nodes:
- Start: output exec
- Print: exec in, exec out, data in (any) + logs the value
- Branch: exec in, exec out True, exec out False, data in bool
- Delay: exec in/out, data in number seconds (simulate)
Data nodes:
- Number: output number constant (editable)
- String: output string constant (editable)
- Add: number + number -> number
- Concat: string + string -> string
- Equals: any + any -> bool (allow if same type or any)
- ToString: any -> string
Variables:
- GetVar: output any (by var name)
- SetVar: exec in/out, data in any, var name prop

Optional visual node:
- Comment: no pins, just resizable note (do if time allows; otherwise skip)

# 10) VALIDATION + COMPILATION (SERVER)
bp_validators.py must return:
- errors with code + message + node_id/pin_id
- warnings similarly

Validation checks:
- unique node IDs and pin IDs
- links reference valid pins
- direction rules
- type compatibility
- single inbound link to input pin
- Exec flow has a Start node (if multiple, warning and pick first deterministic)
- warn on unreachable nodes
- detect exec cycles -> warning (or error for MVP)

Compilation output IR (bp_compiler.py):
- maps for fast lookups: pin->node, node->pins, adjacency for exec
- runtime-ready plan for stepping:
  - next exec pins mapping
  - node function mapping by type
Return IR JSON.

# 11) RUNTIME ENGINE (SERVER) + DEBUGGER
bp_runtime.py:
- Create a runtime session record.
- Execute deterministically in background thread per session.
- Support modes:
  - continuous run
  - paused
  - step (one node at a time)
- Evaluate data inputs lazily:
  - if link exists, resolve upstream output (compute node output if needed)
  - else use default
- Maintain variables dict per session.
- Emit events:
  - node_enter, node_exit, pin_value, log, error, finished
- Delay node should not freeze the whole server:
  - Use sleep in background thread; ensure stop/pause checks while sleeping (sleep in small increments).

Frontend debugger:
- highlight current node on node_enter
- update inspector pin values on pin_value
- print logs to console

# 12) CSS (BEM + THEME MATCH)
Implement blueprint block CSS that matches the existing dark-blue tokens.
Naming examples:
- .bp-editor
- .bp-toolbar, .bp-toolbar__group, .bp-toolbar__btn
- .bp-canvas, .bp-canvas__world, .bp-canvas__wirelayer
- .bp-node, .bp-node__header, .bp-node__title, .bp-node__body
- .bp-pin, .bp-pin--exec, .bp-pin--data, .bp-pin__dot, .bp-pin__label
- .bp-inspector, .bp-inspector__section, .bp-inspector__row
- .bp-console, .bp-console__line, .bp-console__badge
- .bp-context-menu, .bp-context-menu__item

Add subtle hover, active highlights, focus rings, and accessible contrast.

# 13) DO NOT FORGET EXISTING “PLANET PLANNER” STYLE
If there is a global theme file (like theme-darkblue.css or your :root variables), reuse it.
If your layout.html already loads blocks like button.css/modal.css/utils.css etc, do not duplicate.
Only add new CSS blocks and include them in blueprint_editor.html.

# 14) ROBUSTNESS
- All API calls must have try/except with clean JSON errors.
- Frontend must show toast on errors.
- Add “dirty state” indicator (unsaved changes).
- Ctrl+S triggers save.
- When compile errors exist, highlight nodes and list them in console; clicking jumps to node.

# 15) FINAL DELIVERABLE
- All files created and wired.
- Migrations included and executed automatically on app start OR via explicit migrate script.
- Works locally: python app.py -> open /blueprint-editor -> create node -> connect -> save -> compile -> run -> see node highlight + logs.
- Provide README section: shortcuts, troubleshooting, how to add new nodes.

NOW IMPLEMENT IT IN THE EXISTING REPO.
IF YOU NEED TO MOVE ANY OLD FILES, PUT THEM IN /_old/ AND DO NOT DELETE THEM.
