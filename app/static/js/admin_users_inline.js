(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function closestRow(el) {
    return el?.closest?.("tr[data-user-id]") || null;
  }

  function readRolesContext(root) {
    const ctx = window.ScaffoldContext?.readContext(root, "admin-users", {}) || {};
    const roles = Array.isArray(ctx.roles) ? ctx.roles : [];
    return roles
      .map((r) => ({ role_id: Number(r.role_id), role_name: String(r.role_name || "") }))
      .filter((r) => Number.isFinite(r.role_id) && r.role_id > 0 && r.role_name);
  }

  function parseRoleIds(str) {
    if (!str) return [];
    return String(str)
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => Number(s))
      .filter((n) => Number.isFinite(n) && n > 0);
  }

  function encodeForm(data) {
    const body = new URLSearchParams();
    for (const [k, v] of Object.entries(data)) {
      if (Array.isArray(v)) {
        for (const vv of v) body.append(k, String(vv));
      } else {
        body.set(k, String(v ?? ""));
      }
    }
    return body;
  }

  function makeBtn(text, variant) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = `btn btn--small ${variant || "btn--secondary"}`;
    b.textContent = text;
    return b;
  }

  function initAdminUsers(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.dataset.adminUsersInit === "1") return;
    if (!U.qs(".admin-users", root)) return;
    root.dataset.adminUsersInit = "1";

    const roles = readRolesContext(root);
    let active = null;

    function restoreActive() {
      if (!active) return;
      active.restore();
      active = null;
    }

    async function postJson(url, body) {
      const headers = { "X-Requested-With": "fetch", Accept: "application/json" };
      const token = csrfToken();
      if (token) headers["X-CSRF-Token"] = token;
      const res = await fetch(url, {
        method: "POST",
        headers,
        body,
        credentials: "same-origin",
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || data?.status !== "success") {
        const msg = data?.message || `HTTP ${res.status}`;
        throw new Error(msg);
      }
      return data;
    }

    function setCell(el, node) {
      const parent = el.parentNode;
      parent.replaceChild(node, el);
      return node;
    }

    function openTextEditor(fieldEl, row, field) {
      const userId = row.dataset.userId;
      const original = fieldEl;
      const originalText = original.textContent;

      const wrapper = document.createElement("div");
      wrapper.className = "admin-users__editor";

      const input = document.createElement("input");
      input.className = "forms__input";
      input.type = field === "email" ? "email" : "text";
      input.value = field === "username" ? row.dataset.username || "" : row.dataset.email || "";

      const actions = document.createElement("div");
      actions.className = "admin-users__editor-actions";
      const saveBtn = makeBtn("Save", "btn--primary");
      saveBtn.type = "button";
      const cancelBtn = makeBtn("Cancel", "btn--secondary");

      actions.appendChild(saveBtn);
      actions.appendChild(cancelBtn);

      wrapper.appendChild(input);
      wrapper.appendChild(actions);

      const newEl = setCell(original, wrapper);

      function restore() {
        try {
          setCell(newEl, original);
        } catch {
          // ignore
        }
      }

      async function save() {
        const username = field === "username" ? input.value.trim() : (row.dataset.username || "").trim();
        const email = field === "email" ? input.value.trim() : (row.dataset.email || "").trim();
        if (!username) return;

        newEl.classList.add("admin-users__saving");
        try {
          await postJson(`/admin/users/${userId}/update`, encodeForm({ username, email_address: email }));
          row.dataset.username = username;
          row.dataset.email = email;
          if (field === "username") {
            original.textContent = username;
          } else {
            original.textContent = email || "—";
          }
          restore();
        } catch (e) {
          newEl.classList.remove("admin-users__saving");
          alert(String(e?.message || e));
        }
      }

      saveBtn.addEventListener("click", save);
      cancelBtn.addEventListener("click", restoreActive);
      input.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreActive();
        } else if (e.key === "Enter") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => input.focus());
      active = { restore };
    }

    function openRolesEditor(fieldEl, row) {
      const userId = row.dataset.userId;
      const original = fieldEl;
      const originalText = original.textContent;

      const wrapper = document.createElement("div");
      wrapper.className = "admin-users__editor";

      const select = document.createElement("select");
      select.className = "forms__input";
      select.multiple = true;
      select.size = Math.min(6, Math.max(3, roles.length || 3));

      const currentIds = new Set(parseRoleIds(row.dataset.roleIds));
      for (const r of roles) {
        const opt = document.createElement("option");
        opt.value = String(r.role_id);
        opt.textContent = r.role_name;
        if (currentIds.has(r.role_id)) opt.selected = true;
        select.appendChild(opt);
      }

      const hint = document.createElement("div");
      hint.className = "admin-users__editor-note";
      hint.textContent = "Ctrl/Cmd-klick för flera.";

      const actions = document.createElement("div");
      actions.className = "admin-users__editor-actions";
      const saveBtn = makeBtn("Save", "btn--primary");
      const cancelBtn = makeBtn("Cancel", "btn--secondary");
      actions.appendChild(saveBtn);
      actions.appendChild(cancelBtn);

      wrapper.appendChild(select);
      wrapper.appendChild(hint);
      wrapper.appendChild(actions);

      const newEl = setCell(original, wrapper);

      function restore() {
        try {
          setCell(newEl, original);
        } catch {
          // ignore
        }
      }

      async function save() {
        const selected = Array.from(select.selectedOptions).map((o) => Number(o.value)).filter((n) => Number.isFinite(n));
        newEl.classList.add("admin-users__saving");
        try {
          await postJson(`/admin/users/${userId}/roles`, encodeForm({ role_ids: selected }));
          const roleNames = roles
            .filter((r) => selected.includes(r.role_id))
            .map((r) => r.role_name);
          row.dataset.roleIds = selected.join(",");
          row.dataset.roleNames = roleNames.join(", ");
          original.textContent = roleNames.length ? roleNames.join(", ") : "—";
          restore();
        } catch (e) {
          newEl.classList.remove("admin-users__saving");
          alert(String(e?.message || e));
        }
      }

      saveBtn.addEventListener("click", save);
      cancelBtn.addEventListener("click", restoreActive);
      select.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreActive();
        }
      });

      requestAnimationFrame(() => select.focus());
      active = { restore };
    }

    function openPasswordEditor(buttonEl, row) {
      const userId = row.dataset.userId;
      const original = buttonEl;

      const wrapper = document.createElement("div");
      wrapper.className = "admin-users__editor";

      const inputRow = document.createElement("div");
      inputRow.className = "admin-users__editor-row";

      const input = document.createElement("input");
      input.className = "forms__input";
      input.type = "password";
      input.placeholder = "New password (min 6)";
      input.minLength = 6;

      inputRow.appendChild(input);

      const actions = document.createElement("div");
      actions.className = "admin-users__editor-actions";
      const saveBtn = makeBtn("Save", "btn--danger");
      const cancelBtn = makeBtn("Cancel", "btn--secondary");
      actions.appendChild(saveBtn);
      actions.appendChild(cancelBtn);

      wrapper.appendChild(inputRow);
      wrapper.appendChild(actions);

      const newEl = setCell(original, wrapper);

      function restore() {
        try {
          setCell(newEl, original);
        } catch {
          // ignore
        }
      }

      async function save() {
        const pw = input.value || "";
        if (pw.length < 6) return alert("Password must be at least 6 characters");
        newEl.classList.add("admin-users__saving");
        try {
          await postJson(`/admin/users/${userId}/password`, encodeForm({ new_password: pw }));
          restore();
        } catch (e) {
          newEl.classList.remove("admin-users__saving");
          alert(String(e?.message || e));
        }
      }

      saveBtn.addEventListener("click", save);
      cancelBtn.addEventListener("click", restoreActive);
      input.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreActive();
        } else if (e.key === "Enter") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => input.focus());
      active = { restore };
    }

    root.addEventListener("click", (e) => {
      const fieldEl = e.target.closest?.("[data-au-field]");
      if (!fieldEl) return;
      const field = fieldEl.dataset.auField;
      const row = closestRow(fieldEl);
      if (!row) return;

      e.preventDefault();
      e.stopPropagation();

      if (active) restoreActive();

      if (field === "username" || field === "email") return openTextEditor(fieldEl, row, field);
      if (field === "roles") return openRolesEditor(fieldEl, row);
      if (field === "password") return openPasswordEditor(fieldEl, row);
    });

    root.addEventListener("keydown", (e) => {
      if (e.key === "Escape") restoreActive();
    });

    document.addEventListener("pointerdown", (e) => {
      if (!active) return;
      const inside = root.contains(e.target);
      if (!inside) restoreActive();
    }, { passive: true });
  }

  document.addEventListener("DOMContentLoaded", () => initAdminUsers(document));
  window.addEventListener("scaffold:fragmentLoaded", (e) => initAdminUsers(e?.detail?.root));
})();
