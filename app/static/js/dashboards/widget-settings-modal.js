(() => {
  "use strict";

  const instances = new Map();
  let activeInstance = null;

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function trapFocus(modal) {
    const focusable = Array.from(
      modal.querySelectorAll("button, [href], input, select, textarea, [tabindex]:not([tabindex='-1'])"),
    );
    if (!focusable.length) return () => {};
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    function handle(e) {
      if (e.key !== "Tab") return;
      if (e.shiftKey && document.activeElement === first) {
        last.focus();
        e.preventDefault();
      } else if (!e.shiftKey && document.activeElement === last) {
        first.focus();
        e.preventDefault();
      }
    }
    modal.addEventListener("keydown", handle);
    return () => modal.removeEventListener("keydown", handle);
  }

  function buildOptionField(key, spec, value) {
    const type = spec.type || "string";
    const label = spec.label || key;
    const row = document.createElement("div");
    row.className = "widget-modal__row";
    row.dataset.optionKey = key;
    row.dataset.optionType = type;
    if (type === "boolean") {
      row.innerHTML = `
        <label>
          <input type="checkbox" ${value ? "checked" : ""}>
          ${escapeHtml(label)}
        </label>
      `;
      return row;
    }
    if (spec.enum && Array.isArray(spec.enum)) {
      const opts = spec.enum
        .map((opt) => `<option value="${escapeHtml(opt)}" ${opt === value ? "selected" : ""}>${escapeHtml(opt)}</option>`)
        .join("");
      row.innerHTML = `
        <label>${escapeHtml(label)}</label>
        <select>${opts}</select>
      `;
      return row;
    }
    if (type === "object" || type === "array") {
      const raw = JSON.stringify(value || (type === "array" ? [] : {}), null, 2);
      row.innerHTML = `
        <label>${escapeHtml(label)}</label>
        <textarea rows="4">${escapeHtml(raw)}</textarea>
      `;
      return row;
    }
    row.innerHTML = `
      <label>${escapeHtml(label)}</label>
      <input type="${type === "number" || type === "integer" ? "number" : "text"}" value="${escapeHtml(value ?? "")}">
    `;
    return row;
  }

  function buildOptions(optionsEl, schema, options) {
    optionsEl.innerHTML = "";
    const entries = Object.entries(schema || {});
    if (!entries.length) return;
    entries.forEach(([key, spec]) => {
      const value = options ? options[key] : spec.default;
      optionsEl.appendChild(buildOptionField(key, spec, value));
    });
  }

  function readOptions(optionsEl) {
    const out = {};
    optionsEl.querySelectorAll("[data-option-key]").forEach((row) => {
      const key = row.dataset.optionKey;
      const type = row.dataset.optionType;
      const input = row.querySelector("input, textarea, select");
      if (!input) return;
      let value;
      if (type === "boolean") {
        value = input.checked;
      } else if (type === "number" || type === "integer") {
        value = Number(input.value || 0);
      } else if (type === "object" || type === "array") {
        try {
          value = JSON.parse(input.value || (type === "array" ? "[]" : "{}"));
        } catch {
          value = type === "array" ? [] : {};
        }
      } else {
        value = input.value;
      }
      out[key] = value;
    });
    return out;
  }

  function createInstance(modal) {
    const form = modal.querySelector("#widgetSettingsForm");
    const optionsEl = modal.querySelector("#widgetOptions");
    const closeBtn = modal.querySelector(".modal-close");
    if (!form || !optionsEl) return null;

    let current = null;
    let onSave = null;
    let focusCleanup = null;
    let escHandler = null;

    function openModal() {
      modal.classList.remove("modal--hidden");
      modal.setAttribute("aria-hidden", "false");
      const first = modal.querySelector("input, select, textarea, button");
      if (first) first.focus();
      focusCleanup = trapFocus(modal);
      escHandler = (e) => {
        if (e.key === "Escape" && !modal.classList.contains("modal--hidden")) closeModal();
      };
      document.addEventListener("keydown", escHandler);
    }

    function closeModal() {
      modal.classList.add("modal--hidden");
      modal.setAttribute("aria-hidden", "true");
      current = null;
      onSave = null;
      if (focusCleanup) {
        focusCleanup();
        focusCleanup = null;
      }
      if (escHandler) {
        document.removeEventListener("keydown", escHandler);
        escHandler = null;
      }
    }

    function open(widget, spec, handleSave) {
      current = { widget, spec };
      onSave = handleSave;
      form.querySelector("#widgetTitle").value = widget.title || "";
      form.querySelector("#widgetSubtitle").value = widget.subtitle || "";
      form.querySelector("#widgetRefresh").value = widget.refresh_seconds || 60;
      form.querySelector("#widgetSource").value = widget.data_source_key || "";
      buildOptions(optionsEl, (spec && spec.config_schema) || {}, widget.options || {});
      openModal();
    }

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!current || !onSave) return;
      const patch = {
        title: form.querySelector("#widgetTitle").value.trim(),
        subtitle: form.querySelector("#widgetSubtitle").value.trim(),
        refresh_seconds: Number(form.querySelector("#widgetRefresh").value || 60),
        data_source_key: form.querySelector("#widgetSource").value.trim(),
        options: readOptions(optionsEl),
      };
      onSave(patch);
      closeModal();
    });

    modal.querySelectorAll("[data-action='cancel']").forEach((btn) => {
      btn.addEventListener("click", closeModal);
    });
    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal();
    });

    return { open };
  }

  function init(root) {
    const scope = root || document;
    let modal = scope.querySelector("#widgetSettingsModal");
    if (!modal && scope !== document) {
      modal = document.querySelector("#widgetSettingsModal");
    }
    if (!modal) return;
    if (modal.dataset.bound) {
      const existing = instances.get(modal);
      if (existing) activeInstance = existing;
      return;
    }
    modal.dataset.bound = "1";
    const instance = createInstance(modal);
    if (!instance) return;
    instances.set(modal, instance);
    activeInstance = instance;
  }

  function open(widget, spec, handleSave) {
    if (!activeInstance) init(document);
    if (activeInstance) activeInstance.open(widget, spec, handleSave);
  }

  window.WidgetSettingsModal = { init, open };
})();
