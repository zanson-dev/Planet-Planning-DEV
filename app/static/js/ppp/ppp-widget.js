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
    modeTitle: root.querySelector("[data-ppp-mode-title]"),
    modeText: root.querySelector("[data-ppp-mode-text]"),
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
    setBubble("Need help?");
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
        const confirmBtn = document.createElement("button");
        confirmBtn.type = "button";
        confirmBtn.className = "ppp__confirm";
        confirmBtn.textContent = "Confirm";
        confirmBtn.addEventListener("click", () => {
          sendMessage("Confirm", msg.meta.command, true);
        });
        node.appendChild(confirmBtn);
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
    if (elements.modeTitle) {
      elements.modeTitle.textContent = llmConfigured ? policySummary : "Safe assist";
    }
    if (elements.modeText) {
      elements.modeText.textContent = llmConfigured
        ? modeExplanation
        : "PPP kör fortfarande inom PAL-reglerna, men saknar lokal LLM-konfiguration och blir därför mer begränsad tills local-only modellen är aktiv.";
    }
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

  function sendMessage(text, command, confirm) {
    const content = (text || "").trim();
    if (!content && !command) return;
    addMessage("user", content || "Command", null);
    const payload = {
      message: content,
      command: command,
      confirm: Boolean(confirm),
      ...collectContext(),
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

  setOpen(state.open);
  renderMessages();
  renderSuggestions();
  requestSuggestions();
  fetchRepoWorkflow();
  fetchStatus();
  window.setInterval(fetchRepoWorkflow, 60000);
  window.setInterval(fetchStatus, 120000);
})();
