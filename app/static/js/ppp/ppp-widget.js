(() => {
  "use strict";

  const root = document.querySelector("[data-ppp]");
  if (!root || !window.PPPState || !window.PPPApi) return;

  const stateApi = window.PPPState;
  const api = window.PPPApi;
  let state = stateApi.loadState();

  const elements = {
    toggle: root.querySelector("[data-ppp-toggle]"),
    body: root.querySelector("[data-ppp-body]"),
    messages: root.querySelector("[data-ppp-messages]"),
    repo: root.querySelector("[data-ppp-repo]"),
    repoStatus: root.querySelector("[data-ppp-repo-status]"),
    repoMessage: root.querySelector("[data-ppp-repo-message]"),
    repoList: root.querySelector("[data-ppp-repo-list]"),
    repoReview: root.querySelector("[data-ppp-repo-review]"),
    form: root.querySelector("[data-ppp-form]"),
    input: root.querySelector("[data-ppp-input]"),
    suggestions: root.querySelector("[data-ppp-suggestions]"),
    indicator: root.querySelector("[data-ppp-indicator]"),
    bubble: root.querySelector("[data-ppp-bubble]"),
    bubbleText: root.querySelector("[data-ppp-bubble-text]"),
    statusLlm: root.querySelector("[data-ppp-status-llm]"),
    statusPolicy: root.querySelector("[data-ppp-status-policy]"),
    statusMcp: root.querySelector("[data-ppp-status-mcp]"),
    statusContext7: root.querySelector("[data-ppp-status-context7]"),
<<<<<<< Updated upstream
    statusBroker: root.querySelector("[data-ppp-status-broker]"),
    modeTitle: root.querySelector("[data-ppp-mode-title]"),
    modeText: root.querySelector("[data-ppp-mode-text]"),
    opsTitle: root.querySelector("[data-ppp-ops-title]"),
    opsText: root.querySelector("[data-ppp-ops-text]"),
    safeSteps: root.querySelector("[data-ppp-safe-steps]"),
    approvalLane: root.querySelector("[data-ppp-approval-lane]"),
    brokerLane: root.querySelector("[data-ppp-broker-lane]"),
    brokerCommands: root.querySelector("[data-ppp-broker-commands]"),
    brokerTickets: root.querySelector("[data-ppp-broker-tickets]"),
    brokerAudit: root.querySelector("[data-ppp-broker-audit]"),
    compactText: root.querySelector("[data-ppp-compact-text]"),
    approvalTemplate: root.querySelector("[data-ppp-approval-template]"),
    executionTemplate: root.querySelector("[data-ppp-execution-template]"),
=======
    modeTitle: root.querySelector("[data-ppp-mode-title]"),
    modeText: root.querySelector("[data-ppp-mode-text]"),
>>>>>>> Stashed changes
  };

  function truncateText(text, maxLen) {
    const trimmed = (text || "").trim();
    if (!trimmed) return "";
    if (trimmed.length <= maxLen) return trimmed;
    return `${trimmed.slice(0, maxLen - 3)}...`;
  }

  function setBubble(text) {
    if (!elements.bubble || !elements.bubbleText) return;
    const next = (text || "").trim();
    if (!next || state.open) {
      elements.bubble.hidden = true;
      return;
    }
    elements.bubbleText.textContent = next;
    elements.bubble.hidden = false;
  }

  function updateBubble() {
    if (state.open) {
      setBubble("");
      return;
    }
    const messages = state.messages || [];
    const lastAssistant = [...messages]
      .reverse()
      .find((msg) => msg.role === "assistant" && !(msg.meta && msg.meta.no_bubble));
    if (lastAssistant && lastAssistant.text) {
      setBubble(truncateText(lastAssistant.text, 90));
      return;
    }
    const suggestions = state.suggestions || [];
    if (suggestions.length) {
      const hint = suggestions[0]?.message || "Need help?";
      setBubble(`Try: ${truncateText(hint, 70)}`);
      return;
    }
    setBubble("");
  }

  function nudgeAssistant() {
    root.classList.remove("ppp--nudge");
    void root.offsetWidth;
    root.classList.add("ppp--nudge");
    window.setTimeout(() => {
      root.classList.remove("ppp--nudge");
    }, 700);
  }

  function setOpen(open) {
    state = stateApi.setOpen(state, open);
    root.classList.toggle("ppp--collapsed", !state.open);
    root.classList.toggle("ppp--compact", !state.open);
    root.setAttribute("data-ppp-mode", state.open ? "expanded" : "compact");
    if (elements.body) {
      elements.body.hidden = !state.open;
    }
    if (elements.toggle) {
      elements.toggle.setAttribute("aria-expanded", state.open ? "true" : "false");
      elements.toggle.textContent = state.open ? "Collapse" : "Open";
    }
    updateBubble();
  }

  function renderMessages() {
    if (!elements.messages) return;
    elements.messages.innerHTML = "";
    (state.messages || []).forEach((msg) => {
      const node = document.createElement("div");
      node.className = `ppp__message ppp__message--${msg.role}`;
      const text = document.createElement("p");
      text.textContent = msg.text || "";
      node.appendChild(text);

      if (msg.meta && msg.meta.data_used && msg.meta.why) {
        const details = document.createElement("details");
        details.className = "ppp__details";
        const summary = document.createElement("summary");
        summary.textContent = "Why this response";
        details.appendChild(summary);
        const used = document.createElement("div");
        used.className = "ppp__details-block";
        used.innerHTML = `<strong>Data used:</strong> ${msg.meta.data_used.join(", ")}`;
        const why = document.createElement("div");
        why.className = "ppp__details-block";
        why.innerHTML = `<strong>Why:</strong> ${msg.meta.why.join(" ")}`;
        details.appendChild(used);
        details.appendChild(why);
        node.appendChild(details);
      }

      if (msg.meta && msg.meta.requires_confirmation && msg.meta.command) {
        if (elements.approvalTemplate && msg.meta.approval_flow) {
          const approvalNode = elements.approvalTemplate.content.firstElementChild.cloneNode(true);
          const title = approvalNode.querySelector("[data-ppp-approval-title]");
          const summary = approvalNode.querySelector("[data-ppp-approval-summary]");
          const next = approvalNode.querySelector("[data-ppp-approval-next]");
          if (title) {
            title.textContent = msg.meta.command_description
              ? `${msg.meta.approval_flow.label}: ${msg.meta.command_description}`
              : msg.meta.approval_flow.label || "Awaiting confirmation";
          }
          if (summary) {
            summary.textContent = msg.meta.approval_flow.summary || "";
          }
          if (next) {
            next.textContent = msg.meta.approval_flow.next_step || "";
          }
          node.appendChild(approvalNode);
        }
        const confirmBtn = document.createElement("button");
        confirmBtn.type = "button";
        confirmBtn.className = "ppp__confirm";
        confirmBtn.textContent = "Review and confirm";
        confirmBtn.addEventListener("click", () => {
          sendMessage("Confirm", msg.meta.command, true);
        });
        node.appendChild(confirmBtn);
      }

      if (msg.meta && msg.meta.execution_plan && elements.executionTemplate) {
        const planNode = elements.executionTemplate.content.firstElementChild.cloneNode(true);
        const title = planNode.querySelector("[data-ppp-plan-title]");
        const summary = planNode.querySelector("[data-ppp-plan-summary]");
        const steps = planNode.querySelector("[data-ppp-plan-steps]");
        const previewTitle = planNode.querySelector("[data-ppp-plan-preview-title]");
        const previewSummary = planNode.querySelector("[data-ppp-plan-preview-summary]");
        const previewState = planNode.querySelector("[data-ppp-plan-preview-state]");
        const previewAction = planNode.querySelector("[data-ppp-plan-preview-action]");
        const previewBlocked = planNode.querySelector("[data-ppp-plan-preview-blocked]");
        const previewChecks = planNode.querySelector("[data-ppp-plan-preview-checks]");
        const handoffSummary = planNode.querySelector("[data-ppp-plan-handoff-summary]");
        const handoffDetails = planNode.querySelector("[data-ppp-plan-handoff-details]");
        const handoffApprovals = planNode.querySelector("[data-ppp-plan-handoff-approvals]");
        const resultSummary = planNode.querySelector("[data-ppp-plan-result-summary]");
        const resultDetails = planNode.querySelector("[data-ppp-plan-result-details]");
        const plan = msg.meta.execution_plan;
        if (title) {
          title.textContent = `${plan.command || "command"} on ${plan.target || "current target"}`;
        }
        if (summary) {
          summary.textContent = `Broker mode: ${plan.broker_mode || "preview_only"}. Authorization: ${plan.authorization || "backend_required"}.`;
        }
        if (steps && Array.isArray(plan.steps)) {
          steps.innerHTML = "";
          plan.steps.forEach((step) => {
            const item = document.createElement("li");
            item.textContent = step;
            steps.appendChild(item);
          });
        }
        if (plan.preview_result) {
          if (previewTitle) {
            previewTitle.textContent = plan.preview_result.label || "Preview";
          }
          if (previewSummary) {
            previewSummary.textContent = plan.preview_result.summary || "";
          }
          if (previewState) {
            previewState.textContent = plan.preview_result.ready_to_submit ? "Ready for broker handoff" : "Blocked pending review";
          }
          if (previewAction) {
            previewAction.textContent = plan.preview_result.recommended_operator_action || "";
          }
          if (previewBlocked && Array.isArray(plan.preview_result.blocked_by)) {
            previewBlocked.innerHTML = "";
            plan.preview_result.blocked_by.forEach((step) => {
              const item = document.createElement("li");
              item.textContent = step;
              previewBlocked.appendChild(item);
            });
          }
          if (previewChecks && Array.isArray(plan.preview_result.checks)) {
            previewChecks.innerHTML = "";
            plan.preview_result.checks.forEach((step) => {
              const item = document.createElement("li");
              item.textContent = step;
              previewChecks.appendChild(item);
            });
          }
        }
        if (plan.handoff_packet) {
          if (handoffSummary) {
            handoffSummary.textContent = `${plan.handoff_packet.command || "command"} queued for ${plan.handoff_packet.queue || "broker review"}. Ticket ${plan.handoff_packet.ticket_preview?.ticket_id || "preview"}.`;
          }
          if (handoffDetails) {
            handoffDetails.innerHTML = "";
            [
              `Requested by: ${plan.handoff_packet.requested_by || "operator"}`,
              `Target scope: ${plan.handoff_packet.target_scope || plan.target || "current target"}`,
              `Ready to submit: ${plan.handoff_packet.ready_to_submit ? "yes" : "no"}`,
              `Blocker reason: ${plan.handoff_packet.blocker_reason || "none"}`,
              `Ticket state: ${plan.handoff_packet.ticket_preview?.state || "ready_for_review"}`,
              `Operator summary: ${plan.handoff_packet.operator_summary || "Review required"}`,
            ].forEach((step) => {
              const item = document.createElement("li");
              item.textContent = step;
              handoffDetails.appendChild(item);
            });
          }
          if (handoffApprovals && Array.isArray(plan.handoff_packet.required_approvals)) {
            handoffApprovals.innerHTML = "";
            plan.handoff_packet.required_approvals.forEach((step) => {
              const item = document.createElement("li");
              item.textContent = `Approval: ${step}`;
              handoffApprovals.appendChild(item);
            });
          }
        }
        if (plan.broker_result) {
          if (resultSummary) {
            resultSummary.textContent = `${plan.broker_result.label || "Broker result"}: ${plan.broker_result.summary || ""}`;
          }
          if (resultDetails) {
            resultDetails.innerHTML = "";
            [
              `Status: ${plan.broker_result.status || "preview_only"}`,
              `Next owner: ${plan.broker_result.next_owner || "operator"}`,
              `Operator action: ${plan.broker_result.operator_action || "Review required"}`,
            ].forEach((step) => {
              const item = document.createElement("li");
              item.textContent = step;
              resultDetails.appendChild(item);
            });
            if (Array.isArray(plan.broker_result.blocked_by)) {
              plan.broker_result.blocked_by.forEach((step) => {
                const item = document.createElement("li");
                item.textContent = `Blocker: ${step}`;
                resultDetails.appendChild(item);
              });
            }
          }
        }
        node.appendChild(planNode);
      }

      elements.messages.appendChild(node);
    });
    elements.messages.scrollTop = elements.messages.scrollHeight;
    updateBubble();
  }

  function renderSuggestions() {
    if (!elements.suggestions) return;
    elements.suggestions.innerHTML = "";
    const suggestions = state.suggestions || [];
    suggestions.forEach((item) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "ppp__suggestion";
      chip.textContent = item.message || "Suggestion";
      chip.addEventListener("click", () => {
        sendMessage(item.message || "Help", item.command || null, false);
      });
      elements.suggestions.appendChild(chip);
    });
    if (elements.indicator) {
      elements.indicator.hidden = suggestions.length === 0;
    }
    updateBubble();
  }

  function collectContext() {
    const contextScripts = Array.from(
      document.querySelectorAll('script[type="application/json"][data-scaffold-context]')
    );
    const contexts = {};
    let projectId = null;
    contextScripts.forEach((script) => {
      const name = script.getAttribute("data-scaffold-context") || "context";
      try {
        const parsed = JSON.parse(script.textContent || "{}");
        contexts[name] = parsed;
        projectId = projectId || parsed.projectId || parsed.project_id || null;
      } catch {
        contexts[name] = {};
      }
    });

    const validationErrors = Array.from(
      document.querySelectorAll(
        "[aria-invalid='true'], .field-error, .form-error, .error, input:invalid, textarea:invalid, select:invalid"
      )
    )
      .map((el) => el.getAttribute("name") || el.getAttribute("id") || el.tagName.toLowerCase())
      .slice(0, 10);

    const selectedTaskIds = Array.from(
      document.querySelectorAll("[data-task-id].is-selected, [data-task-id].selected, [data-task-id][aria-selected='true']")
    )
      .map((el) => el.getAttribute("data-task-id"))
      .filter((id) => id)
      .map((id) => Number(id))
      .filter((id) => Number.isFinite(id))
      .slice(0, 20);

    return {
      page: window.__SCAFFOLD_CURRENT_PATH__ || window.location.pathname,
      ui_context: {
        current_page: window.__SCAFFOLD_CURRENT_PATH__ || window.location.pathname,
        projectId,
        validation_errors: validationErrors,
        contexts,
      },
      selected_task_ids: selectedTaskIds,
    };
  }

  function isPlainObject(value) {
    return !!value && typeof value === "object" && !Array.isArray(value);
  }

  function mergeContext(baseContext, overrideContext) {
    const base = isPlainObject(baseContext) ? { ...baseContext } : {};
    const override = isPlainObject(overrideContext) ? overrideContext : {};
    const merged = { ...base, ...override };
    const baseUi = isPlainObject(base.ui_context) ? base.ui_context : {};
    const overrideUi = isPlainObject(override.ui_context) ? override.ui_context : {};
    merged.ui_context = { ...baseUi, ...overrideUi };
    if (Array.isArray(override.selected_task_ids)) {
      merged.selected_task_ids = override.selected_task_ids.slice(0, 20);
    }
    return merged;
  }

  function addMessage(role, text, meta) {
    const message = { role, text, meta };
    state = stateApi.addMessage(state, message);
    renderMessages();
    if (role === "assistant") {
      nudgeAssistant();
    }
  }

  function renderRepoWorkflow(event) {
    if (!elements.repo || !elements.repoStatus || !elements.repoMessage || !elements.repoList) return;
    if (!event || typeof event !== "object") {
      elements.repo.hidden = true;
      return;
    }
    const source = event.source || "fs";
    const message = (event.message || "").trim();
    const changes = Array.isArray(event.changes) ? event.changes : [];
    const count = Number(event.count || changes.length || 0);

    elements.repo.hidden = false;
    elements.repoStatus.textContent = source === "commit" ? "Commit update" : "Working tree";

    if (source === "commit" && message) {
      elements.repoMessage.textContent = message;
    } else if (count) {
      elements.repoMessage.textContent = `${count} file(s) changed.`;
    } else {
      elements.repoMessage.textContent = "Changes detected.";
    }

    elements.repoList.innerHTML = "";
    changes.slice(0, 5).forEach((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      elements.repoList.appendChild(li);
    });
  }

  function fetchRepoWorkflow() {
    if (!api.getRepoWorkflow) return;
    api
      .getRepoWorkflow()
      .then((res) => {
        renderRepoWorkflow(res ? res.event : null);
      })
      .catch(() => {
        renderRepoWorkflow(null);
      });
  }

  function renderStatus(status) {
    if (!status || typeof status !== "object") return;
    let llmConfigured = false;
    let policySummary = "Safe assist";
    let modeExplanation =
      "Ställ en fråga om aktuell vy, be om nästa steg eller granska förslag innan du bekräftar någon åtgärd.";

    if (elements.statusLlm) {
      const llm = status.llm || {};
      if (llm.endpoint_local === false) {
        elements.statusLlm.textContent = "Remote blocked";
      } else if (llm.configured) {
        elements.statusLlm.textContent = `${llm.model || "configured"} via ${llm.format || "local"}`;
        llmConfigured = true;
      } else {
        elements.statusLlm.textContent = "Not configured";
      }
    }
    if (elements.statusPolicy) {
      const policy = status.policy || {};
      const allowed = Number(policy.allowed_command_count || 0);
      const mutating = Number(policy.mutating_command_count || 0);
      elements.statusPolicy.textContent = `${allowed} commands, ${mutating} gated`;
      policySummary = mutating > 0 ? "Guarded operations" : "Read-only guidance";
      modeExplanation =
        mutating > 0
          ? "PPP kan föreslå åtgärder, men muterande kommandon ligger bakom bekräftelse och policy-gating."
          : "PPP är i ett rent read-only läge och fokuserar på analys, förslag och sammanfattning.";
    }
    if (elements.statusMcp) {
      const mcp = status.mcp || {};
      if (!mcp.enabled) {
        elements.statusMcp.textContent = "Disabled";
      } else {
        elements.statusMcp.textContent = `${mcp.available_server_count || 0}/${mcp.server_count || 0} servers`;
      }
    }
    if (elements.statusContext7) {
      const context7 = status.context7 || {};
      elements.statusContext7.textContent = context7.enabled
        ? `${context7.preset_count || 0} presets`
        : "Disabled";
    }
<<<<<<< Updated upstream
    if (elements.statusBroker) {
      const broker = status.broker || {};
      elements.statusBroker.textContent = `${broker.queue || "ppp_review_queue"} / ${broker.queue_state || "preview-only"}`;
    }
=======
>>>>>>> Stashed changes
    if (elements.modeTitle) {
      elements.modeTitle.textContent = llmConfigured ? policySummary : "Safe assist";
    }
    if (elements.modeText) {
      elements.modeText.textContent = llmConfigured
        ? modeExplanation
        : "PPP kör fortfarande inom PAL-reglerna, men saknar lokal LLM-konfiguration och blir därför mer begränsad tills local-only modellen är aktiv.";
    }
<<<<<<< Updated upstream
    if (elements.compactText) {
      elements.compactText.textContent = llmConfigured
        ? "Read-only by default. Expand for full context."
        : "Local model missing. Expand for guarded fallback details.";
    }
    if (elements.opsTitle) {
      elements.opsTitle.textContent = status.operational_state?.label || "PPP håller sig inom PAL-reglerna";
    }
    if (elements.opsText) {
      elements.opsText.textContent =
        status.operational_state?.summary ||
        "Panelen visar vad som är säkert att göra just nu och när ett steg kräver uttrycklig bekräftelse.";
    }
    if (elements.safeSteps) {
      elements.safeSteps.innerHTML = "";
      const steps = Array.isArray(status.safe_next_steps) ? status.safe_next_steps : [];
      steps.forEach((step) => {
        const item = document.createElement("li");
        item.textContent = step;
        elements.safeSteps.appendChild(item);
      });
    }
    if (elements.approvalLane) {
      const approvals = Array.isArray(status.approval_lane?.required_approvals)
        ? status.approval_lane.required_approvals.join(" -> ")
        : "";
      elements.approvalLane.textContent = approvals
        ? `${status.approval_lane?.summary || ""} Required approvals: ${approvals}.`
        : status.approval_lane?.summary ||
          "Muterande steg stoppas tills du uttryckligen bekräftar dem.";
    }
    if (elements.brokerLane) {
      const approvals = Array.isArray(status.broker?.required_approvals)
        ? status.broker.required_approvals.join(" -> ")
        : "";
      elements.brokerLane.textContent = approvals
        ? `${status.broker?.summary || ""} Approval chain: ${approvals}.`
        : status.broker?.summary ||
          "Bekräftade kommandon går till broker preview och handoff i stället för direkt körning.";
    }
    if (elements.brokerCommands) {
      elements.brokerCommands.innerHTML = "";
      const commands = Array.isArray(status.broker?.commands) ? status.broker.commands : [];
      commands.forEach((entry) => {
        const item = document.createElement("li");
        const approvals = Array.isArray(entry.required_approvals) ? entry.required_approvals.join(" -> ") : "";
        item.textContent = approvals
          ? `${entry.command || "command"}: ${entry.description || "Brokered action"} (${approvals})`
          : `${entry.command || "command"}: ${entry.description || "Brokered action"}`;
        elements.brokerCommands.appendChild(item);
      });
    }
    if (elements.brokerTickets) {
      elements.brokerTickets.innerHTML = "";
      const tickets = Array.isArray(status.broker?.recent_tickets) ? status.broker.recent_tickets : [];
      tickets.forEach((entry) => {
        const item = document.createElement("li");
        item.textContent = `${entry.ticket_id || "PPP-ticket"}: ${entry.status || "preview"} -> ${entry.owner || "operator"}${entry.reason ? ` (${entry.reason})` : ""}`;
        elements.brokerTickets.appendChild(item);
      });
    }
    if (elements.brokerAudit) {
      elements.brokerAudit.innerHTML = "";
      const trail = Array.isArray(status.broker?.audit_trail) ? status.broker.audit_trail : [];
      trail.forEach((entry) => {
        const item = document.createElement("li");
        item.textContent = `${entry.ticket_id || "PPP-ticket"}: ${entry.event || "broker_event"} - ${entry.summary || "No summary"}`;
        elements.brokerAudit.appendChild(item);
      });
    }
=======
>>>>>>> Stashed changes
  }

  function fetchStatus() {
    if (!api.getStatus) return;
    api
      .getStatus()
      .then((status) => {
        renderStatus(status);
      })
      .catch(() => {
        renderStatus({
          llm: { configured: false, endpoint_local: false },
          policy: { allowed_command_count: 0, mutating_command_count: 0 },
          mcp: { enabled: false },
          context7: { enabled: false },
        });
      });
  }

<<<<<<< Updated upstream
  function sendMessage(text, command, confirm, contextOverride) {
=======
  function sendMessage(text, command, confirm) {
>>>>>>> Stashed changes
    const content = (text || "").trim();
    if (!content && !command) return;
    addMessage("user", content || "Command", null);
    const mergedContext = mergeContext(collectContext(), contextOverride);
    const payload = {
      message: content,
      command: command,
      confirm: Boolean(confirm),
      ...mergedContext,
    };
    api
      .sendMessage(payload)
      .then((res) => {
        const meta = {
          data_used: res.data_used || [],
          why: res.why || [],
          requires_confirmation: res.requires_confirmation,
          command: res.command,
        };
        addMessage("assistant", res.message || "Ready.", meta);
        if (Array.isArray(res.suggestions)) {
          state = stateApi.setSuggestions(state, res.suggestions);
          renderSuggestions();
        }
      })
      .catch((err) => {
        addMessage("assistant", err.message || "PPP hit an error.", null);
      });
  }

  function requestSuggestions() {
    const payload = collectContext();
    api
      .getSuggestions(payload)
      .then((res) => {
        if (res && Array.isArray(res.suggestions)) {
          state = stateApi.setSuggestions(state, res.suggestions);
          renderSuggestions();
        }
      })
      .catch(() => {
        renderSuggestions();
      });
  }

  if (elements.toggle) {
    elements.toggle.addEventListener("click", () => setOpen(!state.open));
  }

  if (elements.bubble) {
    elements.bubble.addEventListener("click", () => {
      setOpen(true);
      if (elements.input) elements.input.focus();
    });
  }

  if (elements.form && elements.input) {
    elements.form.addEventListener("submit", (event) => {
      event.preventDefault();
      sendMessage(elements.input.value, null, false);
      elements.input.value = "";
    });
    elements.input.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        elements.form.requestSubmit();
      }
    });
  }

  if (elements.repoReview) {
    elements.repoReview.addEventListener("click", () => {
      setOpen(true);
      sendMessage("Review latest repo update.", null, false);
    });
  }

  window.addEventListener("ppp:context-action", (event) => {
    const detail = isPlainObject(event?.detail) ? event.detail : {};
    const command = typeof detail.command === "string" ? detail.command.trim() : "";
    const message = typeof detail.message === "string" ? detail.message.trim() : "";
    const context = isPlainObject(detail.context) ? detail.context : {};
    if (!command && !message) return;
    setOpen(true);
    sendMessage(message || "Context action", command || null, false, context);
    if (elements.input) elements.input.focus();
  });

  setOpen(state.open);
  renderMessages();
  renderSuggestions();
  requestSuggestions();
  fetchRepoWorkflow();
  fetchStatus();
  window.setInterval(fetchRepoWorkflow, 60000);
  window.setInterval(fetchStatus, 120000);
})();
