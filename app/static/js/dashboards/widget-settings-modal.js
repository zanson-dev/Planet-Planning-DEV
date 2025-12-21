(() => {
  "use strict";

  const modal = document.getElementById("widgetSettingsModal");
  if (!modal) return;
  const form = modal.querySelector("#widgetSettingsForm");
  const optionsEl = modal.querySelector("#widgetOptions");
  const closeBtn = modal.querySelector(".modal-close");

  let current = null;
  let onSave = null;

  function openModal() {
    modal.classList.remove("modal--hidden");
    modal.setAttribute("aria-hidden", "false");
    const first = modal.querySelector("input, select, textarea");
    if (first) first.focus();
  }

  let focusCleanup = null;

  function closeModal() {
    modal.classList.add("modal--hidden");
    modal.setAttribute("aria-hidden", "true");
    current = null;
    onSave = null;
    if (focusCleanup) {
      focusCleanup();
      focusCleanup = null;
    }
  }

  function trapFocus() {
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

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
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

  function buildOptions(schema, options) {
    optionsEl.innerHTML = "";
    const entries = Object.entries(schema || {});
    if (!entries.length) return;
    entries.forEach(([key, spec]) => {
      const value = options ? options[key] : spec.default;
      optionsEl.appendChild(buildOptionField(key, spec, value));
    });
  }

  function readOptions() {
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

  function open(widget, spec, handleSave) {
    current = { widget, spec };
    onSave = handleSave;
    form.querySelector("#widgetTitle").value = widget.title || "";
    form.querySelector("#widgetSubtitle").value = widget.subtitle || "";
    form.querySelector("#widgetRefresh").value = widget.refresh_seconds || 60;
    form.querySelector("#widgetSource").value = widget.data_source_key || "";
    buildOptions(spec?.config_schema || {}, widget.options || {});
    openModal();
    focusCleanup = trapFocus();
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!current || !onSave) return;
    const patch = {
      title: form.querySelector("#widgetTitle").value.trim(),
      subtitle: form.querySelector("#widgetSubtitle").value.trim(),
      refresh_seconds: Number(form.querySelector("#widgetRefresh").value || 60),
      data_source_key: form.querySelector("#widgetSource").value.trim(),
      options: readOptions(),
    };
    onSave(patch);
    closeModal();
  });

  modal.querySelectorAll("[data-action='cancel']").forEach((btn) => {
    btn.addEventListener("click", closeModal);
  });
  closeBtn?.addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !modal.classList.contains("modal--hidden")) closeModal();
  });

  window.WidgetSettingsModal = { open };
})();
