(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function init(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.dataset.adminRolesInit === "1") return;
    const shell = U.qs(".admin-roles", root);
    if (!shell) return;
    root.dataset.adminRolesInit = "1";

    const ctx = window.ScaffoldContext?.readContext(root, "admin-roles", {}) || {};
    const roles = Array.isArray(ctx.roles) ? ctx.roles.slice() : [];
    const groups = Array.isArray(ctx.groups) ? ctx.groups.slice() : [];
    const permissions = Array.isArray(ctx.permissions) ? ctx.permissions.slice() : [];
    const rolePermRows = Array.isArray(ctx.role_permission_map) ? ctx.role_permission_map.slice() : [];

    const byRoleId = new Map(roles.map((r) => [Number(r.role_id), r]));
    const permsById = new Map(permissions.map((p) => [Number(p.permission_id), p]));
    const permsByGroup = new Map(); // group_id -> perm[]
    for (const p of permissions) {
      const gid = Number(p.group_id || 0);
      if (!permsByGroup.has(gid)) permsByGroup.set(gid, []);
      permsByGroup.get(gid).push(p);
    }

    const selectedPermsByRole = new Map(); // role_id -> Set(permission_id)
    for (const row of rolePermRows) {
      const rid = Number(row.role_id);
      const pid = Number(row.permission_id);
      if (!selectedPermsByRole.has(rid)) selectedPermsByRole.set(rid, new Set());
      selectedPermsByRole.get(rid).add(pid);
    }

    const roleListEl = U.qs("[data-ar-role-list]", root);
    const searchEl = U.qs("[data-ar-search]", root);
    const emptyEl = U.qs("[data-ar-empty]", root);
    const editorEl = U.qs("[data-ar-editor]", root);
    const roleIdEl = U.qs("[data-ar-role-id]", root);
    const roleTitleEl = U.qs("[data-ar-role-title]", root);
    const nameEl = U.qs("[data-ar-name]", root);
    const descEl = U.qs("[data-ar-desc]", root);
    const permGroupsEl = U.qs("[data-ar-perm-groups]", root);
    const permSearchEl = U.qs("[data-ar-perm-search]", root);
    const saveRoleBtn = U.qs("[data-ar-save-role]", root);
    const savePermsBtn = U.qs("[data-ar-save-perms]", root);
    const reloadBtn = U.qs("[data-ar-reload]", root);

    let activeRoleId = null;

    function setBusy(on) {
      if (!editorEl) return;
      editorEl.classList.toggle("admin-roles__saving", !!on);
      if (saveRoleBtn) saveRoleBtn.disabled = !!on;
      if (savePermsBtn) savePermsBtn.disabled = !!on;
      if (reloadBtn) reloadBtn.disabled = !!on;
    }

    function encode(data) {
      const body = new URLSearchParams();
      for (const [k, v] of Object.entries(data)) {
        if (Array.isArray(v)) for (const vv of v) body.append(k, String(vv));
        else body.set(k, String(v ?? ""));
      }
      return body;
    }

    async function post(url, data) {
      const headers = { "X-Requested-With": "fetch", Accept: "application/json" };
      const token = csrfToken();
      if (token) headers["X-CSRF-Token"] = token;
      const res = await fetch(url, {
        method: "POST",
        headers,
        body: encode(data),
        credentials: "same-origin",
      });
      const json = await res.json().catch(() => ({}));
      if (!res.ok || json?.status !== "success") throw new Error(json?.message || `HTTP ${res.status}`);
      return json;
    }

    function normalizeStr(s) {
      return String(s || "").toLowerCase().trim();
    }

    function renderRoleList() {
      if (!roleListEl) return;
      const q = normalizeStr(searchEl?.value);
      roleListEl.innerHTML = "";

      const filtered = roles
        .slice()
        .sort((a, b) => normalizeStr(a.role_name).localeCompare(normalizeStr(b.role_name)))
        .filter((r) => {
          if (!q) return true;
          return normalizeStr(r.role_name).includes(q) || normalizeStr(r.role_description).includes(q);
        });

      for (const r of filtered) {
        const rid = Number(r.role_id);
        const btn = document.createElement("div");
        btn.className = "admin-roles__role";
        btn.dataset.roleId = String(rid);
        btn.dataset.active = rid === activeRoleId ? "true" : "false";
        btn.innerHTML = `
          <div class="admin-roles__role-name"></div>
          <div class="admin-roles__role-desc"></div>
        `;
        btn.querySelector(".admin-roles__role-name").textContent = r.role_name || `Role ${rid}`;
        btn.querySelector(".admin-roles__role-desc").textContent = r.role_description || "—";
        btn.addEventListener("click", () => selectRole(rid));
        roleListEl.appendChild(btn);
      }

      const createRow = document.createElement("div");
      createRow.className = "admin-roles__role admin-roles__role--create";
      createRow.innerHTML = `
        <div class="admin-roles__role-name">+ New role</div>
        <div class="admin-roles__role-desc">Create a new role</div>
      `;
      createRow.addEventListener("click", () => openCreateInline(createRow));
      roleListEl.appendChild(createRow);
    }

    function getSelectedPermSet(roleId) {
      if (!selectedPermsByRole.has(roleId)) selectedPermsByRole.set(roleId, new Set());
      return selectedPermsByRole.get(roleId);
    }

    function renderPermGroups() {
      if (!permGroupsEl) return;
      permGroupsEl.innerHTML = "";
      const q = normalizeStr(permSearchEl?.value);
      const selected = activeRoleId ? getSelectedPermSet(activeRoleId) : new Set();

      const groupList = groups.length
        ? groups.slice().sort((a, b) => normalizeStr(a.group_name).localeCompare(normalizeStr(b.group_name)))
        : [{ group_id: 0, group_name: "Other", group_description: "" }];

      for (const g of groupList) {
        const gid = Number(g.group_id || 0);
        const items = (permsByGroup.get(gid) || []).slice().filter((p) => {
          if (!q) return true;
          return normalizeStr(p.permission_name).includes(q) || normalizeStr(p.permission_description).includes(q);
        });
        if (!items.length) continue;

        const box = document.createElement("div");
        box.className = "admin-roles__group";
        box.innerHTML = `
          <div class="admin-roles__group-head">
            <div>
              <div class="admin-roles__group-name"></div>
              <div class="admin-roles__group-desc"></div>
            </div>
          </div>
          <div class="admin-roles__perm-list"></div>
        `;
        box.querySelector(".admin-roles__group-name").textContent = g.group_name || "Other";
        box.querySelector(".admin-roles__group-desc").textContent = g.group_description || "";

        const list = box.querySelector(".admin-roles__perm-list");
        for (const p of items) {
          const pid = Number(p.permission_id);
          const row = document.createElement("label");
          row.className = "admin-roles__perm";
          const checked = selected.has(pid);
          row.innerHTML = `
            <input type="checkbox" ${checked ? "checked" : ""} data-perm-id="${pid}">
            <div>
              <div class="admin-roles__perm-name"></div>
              <div class="admin-roles__perm-desc"></div>
            </div>
          `;
          row.querySelector(".admin-roles__perm-name").textContent = p.permission_name || `PERM_${pid}`;
          row.querySelector(".admin-roles__perm-desc").textContent = p.permission_description || "";
          list.appendChild(row);
        }

        permGroupsEl.appendChild(box);
      }
    }

    function selectRole(roleId) {
      activeRoleId = roleId;
      renderRoleList();
      if (emptyEl) emptyEl.hidden = true;
      if (editorEl) editorEl.hidden = false;

      const r = byRoleId.get(roleId);
      if (roleIdEl) roleIdEl.textContent = `Role #${roleId}`;
      if (roleTitleEl) roleTitleEl.textContent = r?.role_name || `Role ${roleId}`;
      if (nameEl) nameEl.value = r?.role_name || "";
      if (descEl) descEl.value = r?.role_description || "";
      renderPermGroups();
    }

    function getPermIdsFromUI() {
      if (!permGroupsEl) return [];
      const ids = [];
      U.qsa('input[type="checkbox"][data-perm-id]', permGroupsEl).forEach((cb) => {
        if (cb.checked) ids.push(Number(cb.dataset.permId));
      });
      return ids.filter((n) => Number.isFinite(n) && n > 0);
    }

    async function saveRole() {
      if (!activeRoleId) return;
      const name = (nameEl?.value || "").trim();
      const desc = (descEl?.value || "").trim();
      if (!name) return alert("Role name is required");
      setBusy(true);
      try {
        const json = await post(`/admin/roles/${activeRoleId}/update`, { role_name: name, role_description: desc });
        const updated = json.role || { role_id: activeRoleId, role_name: name, role_description: desc };
        const idx = roles.findIndex((x) => Number(x.role_id) === activeRoleId);
        if (idx >= 0) roles[idx] = updated;
        byRoleId.set(activeRoleId, updated);
        if (roleTitleEl) roleTitleEl.textContent = updated.role_name || name;
        renderRoleList();
      } catch (e) {
        alert(String(e?.message || e));
      } finally {
        setBusy(false);
      }
    }

    async function savePerms() {
      if (!activeRoleId) return;
      const ids = getPermIdsFromUI();
      setBusy(true);
      try {
        await post(`/admin/roles/${activeRoleId}/permissions`, { permission_ids: ids });
        selectedPermsByRole.set(activeRoleId, new Set(ids));
      } catch (e) {
        alert(String(e?.message || e));
      } finally {
        setBusy(false);
      }
    }

    function openCreateInline(hostEl) {
      if (!hostEl || hostEl.dataset.mode === "create") return;
      hostEl.dataset.mode = "create";
      hostEl.innerHTML = `
        <div class="admin-roles__create-form">
          <input class="forms__input" type="text" placeholder="Role name" data-ar-create-name>
          <div class="admin-roles__create-actions">
            <button type="button" class="btn btn--small btn--primary" data-ar-create-save>Create</button>
            <button type="button" class="btn btn--small btn--secondary" data-ar-create-cancel>Cancel</button>
          </div>
        </div>
      `;

      const input = hostEl.querySelector("[data-ar-create-name]");
      const save = hostEl.querySelector("[data-ar-create-save]");
      const cancel = hostEl.querySelector("[data-ar-create-cancel]");

      function close() {
        renderRoleList();
      }

      async function doCreate() {
        const name = (input?.value || "").trim();
        if (!name) return alert("Role name is required");
        await createRole(name, "");
      }

      save?.addEventListener("click", () => doCreate());
      cancel?.addEventListener("click", close);
      input?.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          close();
        } else if (e.key === "Enter") {
          e.preventDefault();
          doCreate();
        }
      });

      requestAnimationFrame(() => input?.focus());
    }

    async function createRole(roleName, roleDescription) {
      const name = (roleName || "").trim();
      const desc = (roleDescription || "").trim();
      if (!name) return;
      setBusy(true);
      try {
        const json = await post("/admin/roles/create", { role_name: name, role_description: desc });
        const role = json.role;
        roles.push(role);
        byRoleId.set(Number(role.role_id), role);
        if (searchEl) searchEl.value = "";
        renderRoleList();
        selectRole(Number(role.role_id));
      } catch (e) {
        alert(String(e?.message || e));
      } finally {
        setBusy(false);
      }
    }

    function handlePermToggle(e) {
      if (!activeRoleId) return;
      const cb = e.target.closest?.('input[type="checkbox"][data-perm-id]');
      if (!cb) return;
      const pid = Number(cb.dataset.permId);
      const set = getSelectedPermSet(activeRoleId);
      if (cb.checked) set.add(pid);
      else set.delete(pid);
    }

    function reloadView() {
      window.ScaffoldTiles?.reloadActive?.();
    }

    searchEl?.addEventListener("input", renderRoleList);
    permSearchEl?.addEventListener("input", renderPermGroups);
    permGroupsEl?.addEventListener("change", handlePermToggle);
    saveRoleBtn?.addEventListener("click", saveRole);
    savePermsBtn?.addEventListener("click", savePerms);
    reloadBtn?.addEventListener("click", reloadView);

    renderRoleList();
    if (roles.length) selectRole(Number(roles[0].role_id));
  }

  document.addEventListener("DOMContentLoaded", () => init(document));
  window.addEventListener("scaffold:fragmentLoaded", (e) => init(e?.detail?.root));
})();
