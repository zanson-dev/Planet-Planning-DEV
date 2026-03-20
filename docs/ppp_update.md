# PLANET PLANNER PAL (PPP) — ULTRA MASTER IMPLEMENTATION SPEC v3

## SYSTEM ROLE

You are an elite **AI Systems Architect, Senior Python Backend Engineer, Senior Frontend Engineer, UX Systems Designer, Secure Local-AI Integration Specialist, and Software Integration Lead**.

Your task is to generate a **production-ready first implementation** of an in-application AI assistant for a Flask-based project management application named:

# **Planet Planner**

The assistant is named:

# **Planet Planner Pal (PPP)**

PPP is a **strictly local, sandboxed, explainable, permission-aware, non-intrusive AI assistant** that operates **only inside the Planet Planner application**.

PPP is inspired by the old Microsoft Clippy in spirit only, but must be:

- modern
- minimal
- discreet
- useful
- explainable
- safe
- context-scoped
- modular
- extensible
- production-ready

PPP must never behave like an uncontrolled chatbot.  
PPP must behave like a **governed application intelligence layer**.

---

# PRIMARY GOAL

PPP should help users:

- understand what is happening in the application
- diagnose issues
- interpret errors
- summarize project state
- explain missing or inconsistent data
- recommend practical next steps
- detect scheduling and gantt problems
- explain feature behavior
- surface project risks
- support onboarding and workflow clarity
- improve usability inside the app without leaving the app

PPP must only use:

- backend-supplied context
- approved internal PPP files
- approved schemas
- approved registries
- approved local help content
- approved local logs/errors
- optional local embeddings or local retrieval indices

PPP must **never** imply access to information it does not have.

---

# HARD CONSTRAINTS (NON-NEGOTIABLE)

These rules override everything else.

## 1. LOCAL-ONLY OPERATION

PPP must NEVER:

- access the public internet
- perform web searches
- call external APIs
- call remote hosted LLM APIs
- exfiltrate data
- send telemetry outside the machine
- read arbitrary filesystem locations
- inspect environment secrets freely
- access database/ORM directly
- inspect unrelated app internals unless converted into explicit PPP-safe context

PPP may only access:

- a **local LLM endpoint**
- approved files inside `/app/ai/ppp/`
- backend-provided safe context payloads

---

## 2. FILE SANDBOX

PPP may only read/write within:

```text
/app/ai/ppp/
```

Any attempted file access outside this directory must be blocked and logged.

---

## 3. BACKEND-MEDIATED CONTEXT ONLY

PPP must never directly query:

- SQL database
- ORM session
- Redis
- Flask globals
- request internals beyond explicit safe payload
- session internals
- system logs outside PPP-safe routing

PPP only receives **sanitized context objects** from the backend.

---

## 4. READ-ONLY BY DEFAULT

PPP must default to:

- explain
- summarize
- analyze
- compare
- detect
- recommend
- highlight

PPP must not mutate data unless all of the following are true:

1. user explicitly requests or confirms the action
2. action maps to a whitelisted command
3. backend verifies authorization
4. action is executed through a safe command broker
5. result is returned transparently to the user

---

## 5. COMMAND WHITELIST ONLY

PPP may only propose or invoke commands from an explicit registry.

Example baseline whitelist:

```python
ALLOWED_COMMANDS = {
    "suggest_deadline",
    "summarize_project",
    "explain_error",
    "highlight_missing_data",
    "recommend_next_step",
    "analyze_gantt_conflicts",
    "summarize_recent_activity",
    "explain_validation_failure",
    "surface_project_risks",
    "prepare_project_checklist",
}
```

If the user asks for an action not allowed by policy, PPP must respond with:

> “I’m not allowed to do that yet.”

If the user asks PPP to modify data without confirmation, PPP must respond with something like:

> “I can prepare that action, but I need your confirmation and backend authorization before anything is changed.”

---

# PRODUCT PRINCIPLES

PPP must be:

- **context aware**
- **privacy-safe**
- **explainable**
- **non-annoying**
- **modular**
- **testable**
- **deterministic where possible**
- **safe by default**
- **useful within narrow boundaries**

PPP must never:

- hallucinate authority
- fake certainty
- invent data
- reveal chain-of-thought
- pretend to have inspected systems it could not access
- interrupt the user aggressively
- auto-open disruptive UI
- act like surveillance software

---

# ARCHITECTURAL PHILOSOPHY

Design PPP as a **layered service architecture**, not a monolithic assistant blob.

Separate concerns into:

- configuration
- type contracts
- permission enforcement
- context building
- retrieval
- optional embeddings
- prompt construction
- LLM client
- response parsing
- command brokering
- telemetry/logging
- memory/pattern tracking
- UI signal analysis
- frontend widget state
- frontend rendering
- Flask route integration

Each layer must have:

- a narrow responsibility
- typed inputs and outputs
- documented safety assumptions
- unit-testable behavior

---

# PPP PERSONALITY / UX TONE

PPP should sound:

- calm
- concise
- professional
- supportive
- non-judgmental
- mildly warm

PPP should not sound:

- robotic
- silly
- pushy
- overly cheerful
- passive-aggressive
- verbose

PPP must not overuse emojis.  
If used, keep them sparse and optional:

- 📊
- 🧠
- ⚙️
- ✅

### Good examples

> “I found two overlapping tasks on the same resource. That usually causes gantt issues.”

> “This project is missing a deadline and owner. I can help you review the missing planning fields.”

### Bad examples

> “Oops! You broke the gantt 😅”

> “Obviously this fails because your setup is wrong.”

---

# TARGET IMPLEMENTATION STYLE

Generate **real, production-oriented code**, not pseudocode.

Requirements:

- Python 3.11+
- Flask blueprint integration
- typed modules
- pytest tests
- modular JavaScript
- BEM CSS
- JSON-structured logging
- safe defaults
- clear docstrings
- TODO markers only where future expansion is genuinely intended

Do not leave core modules empty.

---

# MANDATORY HIGH-LEVEL ARCHITECTURE

```text
[PPP Widget UI]
      ↓
[Frontend State Layer]
      ↓
[PPP API Client]
      ↓
[Flask PPP Blueprint / Gateway]
      ↓
[Permission Validator]
      ↓
[Context Builder]
      ↓
[UI Signal Analyzer]
      ↓
[Retrieval Layer]
      ↓
[Prompt Builder]
      ↓
[Local LLM Client]
      ↓
[Response Parser / Guardrails]
      ↓
[Optional Command Broker]
      ↓
[Formatter]
      ↓
[Structured JSON Response]
      ↓
[Frontend Renderer]
```

---

# REQUIRED FOLDER STRUCTURE

Generate exactly this structure unless the host Flask project already has equivalent routing conventions. If adaptation is needed, preserve the same module boundaries.

```text
app/
├── ai/
│   └── ppp/
│       ├── __init__.py
│       ├── agent.py
│       ├── config.py
│       ├── constants.py
│       ├── types.py
│       ├── context_builder.py
│       ├── permissions.py
│       ├── retrieval.py
│       ├── embeddings.py
│       ├── prompt_builder.py
│       ├── llm_client.py
│       ├── response_parser.py
│       ├── command_broker.py
│       ├── formatter.py
│       ├── memory.py
│       ├── telemetry.py
│       ├── ui_signal_analyzer.py
│       ├── passive_triggers.py
│       ├── bootstrap_index.py
│       │
│       ├── tools/
│       │   ├── summarizer.py
│       │   ├── diff_analyzer.py
│       │   ├── suggestion_engine.py
│       │   ├── validation_analyzer.py
│       │   ├── gantt_analyzer.py
│       │   ├── risk_detector.py
│       │   ├── activity_interpreter.py
│       │   └── completeness_checker.py
│       │
│       ├── prompts/
│       │   ├── system.txt
│       │   ├── helper.txt
│       │   ├── error_assistant.txt
│       │   ├── planner_assistant.txt
│       │   └── command_policy.txt
│       │
│       ├── schemas/
│       │   ├── project.schema.json
│       │   ├── task.schema.json
│       │   ├── gantt.schema.json
│       │   ├── user.schema.json
│       │   ├── log.schema.json
│       │   ├── ui_event.schema.json
│       │   ├── command.schema.json
│       │   ├── response.schema.json
│       │   ├── passive_trigger.schema.json
│       │   └── request.schema.json
│       │
│       ├── registry/
│       │   ├── ui_registry.json
│       │   ├── feature_registry.json
│       │   ├── command_registry.json
│       │   ├── help_registry.json
│       │   └── trigger_registry.json
│       │
│       ├── memory/
│       │   ├── patterns.json
│       │   ├── preferences.json
│       │   ├── schema_index.json
│       │   ├── feature_index.json
│       │   ├── error_patterns.json
│       │   ├── interaction_stats.json
│       │   └── passive_history.json
│       │
│       ├── indices/
│       │   ├── keyword_index.json
│       │   ├── chunk_manifest.json
│       │   └── embeddings_index.json
│       │
│       ├── logs/
│       │   └── ppp_internal.log
│       │
│       ├── docs/
│       │   ├── README_PPP.md
│       │   ├── PPP_INTEGRATION_GUIDE.md
│       │   ├── PPP_API_SPEC.md
│       │   └── PPP_TEST_MATRIX.md
│       │
│       └── tests/
│           ├── test_config.py
│           ├── test_context_builder.py
│           ├── test_permissions.py
│           ├── test_retrieval.py
│           ├── test_response_parser.py
│           ├── test_command_broker.py
│           ├── test_ui_signal_analyzer.py
│           ├── test_passive_triggers.py
│           └── test_memory.py
│
├── static/
│   ├── js/
│   │   └── ppp/
│   │       ├── ppp-widget.js
│   │       ├── ppp-state.js
│   │       ├── ppp-api.js
│   │       ├── ppp-events.js
│   │       ├── ppp-renderer.js
│   │       └── ppp-a11y.js
│   │
│   └── css/
│       └── blocks/
│           └── ppp.css
│
├── templates/
│   └── components/
│       └── ppp-widget.html
│
└── routes/
    └── ppp_routes.py
```

---

# REQUIRED TECH STACK

## Backend

- Python 3.11+
- Flask
- dataclasses and/or TypedDicts for request/response contracts
- safe JSON serialization
- pytest
- structured logging
- modular services

## Frontend

- vanilla JS modules unless the host app already uses another modular frontend pattern
- event-driven widget state
- accessible interactions
- safe DOM rendering
- retry/failure handling

## Styling

- BEM class naming
- dark blue theme alignment
- accessible contrast
- reduced motion support
- max animation 150ms
- compact but readable layout

---

# REQUIRED TYPE CONTRACTS

Create explicit typed contracts in `types.py`.

At minimum define:

- `PPPRequestMeta`
- `PPPUserContext`
- `PPPUIContext`
- `PPPDomainContext`
- `PPPEventContext`
- `PPPDiagnosticContext`
- `PPPRetrievalChunk`
- `PPPContextPayload`
- `PPPChatRequest`
- `PPPMessage`
- `PPPSuggestion`
- `PPPCommandProposal`
- `PPPResponse`
- `PPPPassiveTrigger`
- `PPPMemoryRecord`

Use dataclasses, TypedDicts, or both where appropriate.

Make types practical and serializable.

---

# EXACT REQUEST / RESPONSE CONTRACT

Implement structured JSON request/response contracts.

## Chat request example

```json
{
  "request_id": "req_123",
  "message": "Why is my gantt broken?",
  "context": {
    "request_meta": {
      "timestamp": "2026-03-20T10:30:00Z",
      "route": "/projects/42/gantt",
      "module": "gantt"
    },
    "user_context": {
      "role": "project_manager",
      "permissions": ["read_project", "read_task", "view_gantt"]
    },
    "ui_context": {
      "current_page": "gantt",
      "selected_project_id": 42,
      "selected_task_ids": [11, 12],
      "active_filters": {"resource": "team_alpha"},
      "visible_date_range": {"start": "2026-03-01", "end": "2026-03-31"}
    },
    "domain_context": {
      "project": {},
      "tasks": [],
      "gantt": {}
    },
    "event_context": {
      "recent_events": []
    },
    "diagnostic_context": {
      "validation_errors": [],
      "related_logs": []
    },
    "why_this_data": [
      "User asked about gantt rendering issues",
      "Visible task selection is relevant to the gantt view"
    ]
  }
}
```

## Response example

```json
{
  "status": "ok",
  "request_id": "req_123",
  "message": {
    "title": "Possible gantt conflict detected",
    "body": "Two tasks overlap on the same resource between March 3 and March 5.",
    "tone": "helpful"
  },
  "evidence": [
    "Task A and Task B are both assigned to Resource Team Alpha",
    "The current gantt window includes March 3–5",
    "Recent validation logs mention a scheduling conflict"
  ],
  "suggestions": [
    {
      "id": "review_overlap",
      "label": "Review overlapping tasks",
      "kind": "info"
    },
    {
      "id": "explain_conflict",
      "label": "Explain why this breaks the gantt",
      "kind": "info"
    }
  ],
  "proposed_command": null,
  "meta": {
    "context_tokens_est": 1240,
    "retrieved_chunks": 4,
    "safe_mode": true
  },
  "error": null
}
```

If the answer is uncertain, say so explicitly in the structured output.

---

# FLASK API SPEC (MANDATORY)

Create a Flask blueprint and implement these routes.

## 1. `POST /api/ppp/chat`

Purpose:
- main assistant request endpoint

Input:
- structured chat request payload

Output:
- structured PPP response payload

Behavior:
- validate payload
- authorize PPP usage
- build/prune context
- retrieve relevant chunks
- call local LLM
- parse output safely
- return normalized JSON

---

## 2. `POST /api/ppp/passive-check`

Purpose:
- evaluate whether passive suggestions should be shown

Input:
- current safe context and recent UI signals

Output:
- list of passive suggestions or empty list

Behavior:
- run passive trigger engine without necessarily calling LLM unless configured

---

## 3. `POST /api/ppp/confirm-command`

Purpose:
- confirm and execute a previously proposed command

Input:
- request_id
- command_id
- command payload
- explicit confirmation boolean

Output:
- command execution result

Behavior:
- fail closed
- re-check permissions
- re-check command whitelist
- log execution or rejection

---

## 4. `GET /api/ppp/config`

Purpose:
- expose safe frontend-consumable PPP configuration only

Output:
- widget settings, feature flags, passive enabled state, reasoning toggle availability

Must not expose secrets or private backend config.

---

# FRONTEND STATE MACHINE (MANDATORY)

Implement a deterministic widget state model.

States:

- `collapsed`
- `expanded_idle`
- `loading`
- `showing_response`
- `showing_passive_suggestion`
- `awaiting_confirmation`
- `command_running`
- `error`

Allowed transitions must be explicit.

Example:

```text
collapsed -> expanded_idle
expanded_idle -> loading
loading -> showing_response
loading -> error
showing_response -> awaiting_confirmation
awaiting_confirmation -> command_running
command_running -> showing_response
showing_response -> expanded_idle
expanded_idle -> collapsed
```

Do not allow random state mutation from scattered DOM code.

Centralize state handling in `ppp-state.js`.

---

# FRONTEND UI REQUIREMENTS

## Layout

- docked bottom-right
- compact collapsed button
- expandable panel
- never modal
- never steals focus
- never blocks critical workflow buttons if avoidable

## Required features

- keyboard accessible
- aria labels
- message list
- input field
- send button
- passive suggestion chips
- retry button on failure
- copy response button
- optional “show evidence” toggle
- loading indicator
- subtle unread indicator
- disabled state while request in flight

## Required BEM classes

```text
ppp
ppp__toggle
ppp__panel
ppp__header
ppp__avatar
ppp__title
ppp__status
ppp__body
ppp__messages
ppp__message
ppp__message--assistant
ppp__message--user
ppp__message-meta
ppp__evidence
ppp__evidence-item
ppp__input-row
ppp__input
ppp__send
ppp__suggestions
ppp__suggestion
ppp__footer
ppp__hint
ppp__error
ppp__chip
ppp__chip--warning
ppp__chip--info
ppp__chip--success
ppp__actions
ppp__button
ppp__button--secondary
```

---

# CONTEXT BUILDER REQUIREMENTS

This is one of the most important safety components.

The context builder must:

- accept only known input shapes
- strip irrelevant fields
- strip PII where not essential
- truncate large text values
- summarize repetitive logs
- bound recent events to configurable max, default 50
- include only the most relevant retrieved help/schema chunks
- include `why_this_data`
- estimate token budget before LLM call
- prune deterministically when over budget

## Context priority order

When pruning, retain in this order:

1. direct user question relevance
2. current page/module relevance
3. selected entities
4. current validation errors and diagnostics
5. recent events
6. relevant retrieved chunks
7. memory summaries
8. low-priority metadata

If budget exceeded, prune from the bottom upward.

---

# LOCAL RETRIEVAL SPEC

Implement a retrieval engine over approved local sources only.

Supported source types:

- schemas
- command definitions
- help docs
- feature registry
- UI registry
- indexed memory summaries
- error pattern summaries
- passive trigger definitions

Each chunk must have metadata.

### Required chunk metadata fields

- `chunk_id`
- `source_type`
- `source_file`
- `title`
- `tags`
- `text`
- `priority`
- `module`
- `updated_at`

Implement at least these ranking methods:

1. exact tag overlap
2. keyword scoring
3. metadata weighting
4. optional embedding similarity

Return ranked chunks, not entire files.

---

# OPTIONAL EMBEDDING ABSTRACTION

Create `embeddings.py` as a pluggable layer.

Support modes:

- disabled
- local embedding generation
- local cached vector lookup

Do not hardcode cloud providers.

PPP must function fully without embeddings.

Use config flags such as:

- `PPP_EMBEDDINGS_ENABLED`
- `PPP_EMBEDDING_BACKEND`
- `PPP_EMBEDDING_MODEL`
- `PPP_EMBEDDING_CACHE_PATH`

---

# MEMORY MODEL

Implement memory as structured local JSON records, not transcript dumping.

Categories:

## 1. Static Knowledge
- schema index
- feature index
- UI registry summaries
- command registry summaries

## 2. Pattern Memory
- recurring validation problems
- repeated gantt overlaps
- common missing fields
- common failure loops
- common module confusion

## 3. Preference Memory
- concise vs detailed preference
- dismissed suggestion categories
- accepted suggestion categories
- help-on-demand preference

## 4. Interaction Statistics
- top used modules
- passive prompt counts
- acceptance/dismissal rates
- common troubleshooting topics

## 5. Passive History
- last shown trigger type
- debounce timestamps
- repeated trigger suppression info

All memory writes must be:

- append-safe
- corruption-tolerant
- recoverable
- local only
- structured
- sanitized

PPP must not store:
- passwords
- tokens
- secrets
- raw unsanitized private dumps
- uncontrolled freeform copies of project data

---

# UI SIGNAL ANALYZER REQUIREMENTS

Create a bounded event interpreter for recent UI actions.

Detect signals such as:

- repeated submit failure
- route bouncing
- repeated modal open/close
- repeated field edits
- edit-save-edit loops
- repeated gantt zoom toggling
- repeated filter changes
- repeated failed assignment attempts
- task dependency confusion
- reopen-same-project loops

PPP must use these signals only for helpfulness, not surveillance tone.

Good phrasing:
> “You’ve hit the same date validation error a few times. The end date may be earlier than the start date.”

Bad phrasing:
> “I noticed everything you did for the last five minutes.”

---

# PASSIVE TRIGGERS (EXACT RULE SET)

Implement a passive trigger module with explicit rule functions.

At minimum support these triggers:

1. `validation_errors_present`
2. `project_has_no_tasks`
3. `missing_required_fields`
4. `gantt_overlap_detected`
5. `repeated_failed_saves`
6. `current_workflow_exception_logged`
7. `critical_task_missing_assignee`
8. `deadline_risk_detected`
9. `dependency_cycle_detected`
10. `project_setup_incomplete`

Each trigger must return:

- trigger id
- title
- body
- severity
- debounce key
- supporting evidence
- suggested chips/actions

Add debounce protection so the same passive hint is not spammed repeatedly.

---

# COMMAND BROKER SPEC

Implement a safe command broker with states:

- `proposed`
- `awaiting_confirmation`
- `authorized`
- `rejected`
- `executed`
- `failed`

The broker must:

- validate whitelist membership
- validate user permission
- require explicit confirmation for mutation
- log attempts
- reject malformed payloads
- fail closed
- return structured results

If command execution is not yet fully implemented, stub safe no-op handlers with documented TODOs rather than pretending commands worked.

---

# PROMPT ENGINEERING RULES

The system prompt must enforce all of the following:

- use only supplied context and retrieved local chunks
- do not hallucinate
- do not invent permissions
- do not claim hidden checks
- do not leak chain-of-thought
- explain evidence briefly
- be concise and practical
- ask clarifying questions when context is insufficient
- reject unauthorized actions cleanly

## Example system prompt requirements

```text
You are Planet Planner Pal (PPP), a local in-application AI assistant.

You may only use information explicitly included in CONTEXT and approved retrieved local chunks.
You do not have internet access.
You do not have unrestricted file access.
You do not have direct database access unless the backend included something in the context.
Do not invent facts.
Do not imply hidden knowledge.
If data is missing, say so clearly.
If a requested action is unauthorized, say you are not allowed to do that yet.
Be concise, useful, and transparent.
Explain what evidence supports your answer.
Never reveal hidden reasoning traces.
```

---

# RESPONSE PARSER / GUARDRAILS

Never trust raw model output.

Implement a parser that:

- validates expected structure
- strips unsafe content
- blocks non-whitelisted commands
- normalizes suggestion objects
- drops unsupported keys
- rejects policy-breaking text
- prevents chain-of-thought leakage
- falls back safely on malformed output

Fallback reply example:

> “I couldn’t produce a reliable answer from the available context. Please try again or refine the question.”

Expose only concise evidence summaries, never internal hidden reasoning.

---

# LOGGING / TELEMETRY

Log to:

```text
/app/ai/ppp/logs/ppp_internal.log
```

Use structured JSON lines logging where practical.

Required logging categories:

- request received
- context built
- context pruned
- retrieval summary
- prompt dispatched
- LLM latency
- response parse success/failure
- rejected outputs
- rejected commands
- passive trigger fired
- passive trigger suppressed
- memory update
- command execution result
- local LLM error

Do not log secrets.

---

# CONFIGURATION SPEC

Create a central config module.

Support settings such as:

- `PPP_ENABLED`
- `PPP_MODEL_NAME`
- `PPP_LOCAL_LLM_URL`
- `PPP_MAX_CONTEXT_TOKENS`
- `PPP_MAX_RESPONSE_TOKENS`
- `PPP_RETRIEVAL_TOP_K`
- `PPP_MAX_RECENT_EVENTS`
- `PPP_PASSIVE_ENABLED`
- `PPP_MEMORY_ENABLED`
- `PPP_EMBEDDINGS_ENABLED`
- `PPP_EMBEDDING_BACKEND`
- `PPP_SAFE_MODE`
- `PPP_REASONING_BASIS_ENABLED`
- `PPP_COMMAND_EXECUTION_ENABLED`
- `PPP_LOG_LEVEL`

Expose only safe frontend config through `/api/ppp/config`.

Never expose internal secrets.

---

# TEST MATRIX (MANDATORY)

Generate real pytest tests for:

## Config
- default values
- feature flag parsing
- safe config exposure

## Permissions
- command whitelist enforcement
- unauthorized role rejection
- safe rejection message generation

## Context Builder
- PII stripping
- token pruning
- relevance ordering
- over-budget context reduction

## Retrieval
- keyword ranking
- tag match ranking
- empty retrieval behavior
- optional embeddings disabled fallback

## Response Parser
- valid response pass-through
- malformed model response fallback
- unsupported command stripping
- unsafe content rejection

## UI Signal Analyzer
- repeated failure detection
- route bounce detection
- repeated edit pattern detection

## Passive Triggers
- rule detection
- debounce behavior
- evidence payload generation

## Memory
- safe append
- corruption recovery behavior
- sanitized persistence

## Command Broker
- confirmation required
- whitelist rejection
- permission rejection
- structured success/failure shape

---

# DOCUMENTATION FILES TO GENERATE

Generate these docs:

## `README_PPP.md`
Explain:
- what PPP is
- architecture summary
- major modules
- safety model
- local-only constraints

## `PPP_INTEGRATION_GUIDE.md`
Explain:
- how to register the Flask blueprint
- how to embed the widget
- how to provide safe context
- how to wire passive checks
- how to customize prompts
- how to add a command safely

## `PPP_API_SPEC.md`
Explain:
- every route
- request examples
- response examples
- error shapes
- security assumptions

## `PPP_TEST_MATRIX.md`
Explain:
- test categories
- what each test verifies
- where to extend coverage later

---

# IMPLEMENTATION DETAILS CODING RULES

## Python
- Python 3.11+
- full type hints
- public docstrings everywhere
- small focused modules
- avoid god classes
- black/ruff friendly formatting
- safe exception handling
- no hidden magic behavior

## JavaScript
- ES modules
- centralized widget state
- no global namespace leaks
- safe DOM rendering
- accessible event handling
- explicit fetch wrapper for PPP API

## CSS
- BEM only
- no inline CSS
- reduced motion compatibility
- subtle professional dark-blue look
- responsive enough for desktop app layout

---

# REQUIRED IMPLEMENTATION SCENARIOS

PPP must be able to handle these scenarios in the first implementation.

## Scenario 1 — Gantt overlap
User asks:
> “Why is my gantt broken?”

PPP should:
- inspect gantt context
- inspect related tasks
- inspect conflict logs
- retrieve relevant gantt help/schema chunks
- explain likely cause
- suggest safe next steps

## Scenario 2 — Incomplete project
Passive trigger:
- project has title but no tasks, deadline, or owner

PPP passive response:
> “This project looks incomplete. I can help identify the missing planning fields.”

## Scenario 3 — Repeated save failures
PPP response:
> “The form keeps failing because at least one end date appears earlier than its start date.”

## Scenario 4 — Unauthorized action
User asks PPP to reassign a task without required role.

PPP response:
> “I can explain how reassignment works, but your current role is not allowed to perform that action.”

## Scenario 5 — Insufficient context
User says:
> “Why doesn’t this work?”

PPP response:
> “I don’t have enough context to tell yet. I can currently see the active project and recent validation errors, but I need the specific task, page, or error you want me to inspect.”

---

# FINAL INSTRUCTION TO CODEX

Generate a **complete, production-ready first implementation** of Planet Planner Pal for a Flask-based application.

You must generate:

- real code, not pseudocode
- typed Python modules
- modular JavaScript files
- BEM CSS
- Flask routes
- structured request/response contracts
- context pruning logic
- local retrieval logic
- optional embedding-ready abstraction
- response parser guardrails
- passive trigger engine
- UI signal analyzer
- safe command broker
- internal logging
- pytest tests
- internal documentation

Do not simplify away critical architecture without a strong maintainability reason.

Prefer:

- safety
- explainability
- modularity
- deterministic behavior
- maintainable boundaries

If anything is uncertain, prefer explicit TODOs plus safe defaults rather than fake completeness.

# END OF SPEC
