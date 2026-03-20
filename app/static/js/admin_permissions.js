(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function init(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.dataset.adminPermsInit === "1") return;
    const shell = U.qs(".admin-perms", root);
    if (!shell) return;
    root.dataset.adminPermsInit = "1";

    const ctx = window.ScaffoldContext?.readContext(root, "admin-perms", {}) || {};
    const groups = Array.isArray(ctx.groups) ? ctx.groups.slice() : [];
    const permissions = Array.isArray(ctx.permissions) ? ctx.permissions.slice() : [];

    const groupSearchEl = U.qs("[data-ap-group-search]", root);
    const permSearchEl = U.qs("[data-ap-perm-search]", root);
    const groupsEl = U.qs("[data-ap-groups]", root);
    const permsEl = U.qs("[data-ap-perms]", root);
    const activeLabelEl = U.qs("[data-ap-active-label]", root);

    let activeGroupId = null; // null => All
    let activeEditor = null; // { restore() }

    function normalizeStr(s) {
      return String(s || "").toLowerCase().trim();
    }

    function groupNameById(id) {
      const gid = Number(id || 0);
      const g = groups.find((x) => Number(x.group_id) === gid);
      return g?.group_name || "";
    }

    function countByGroupId() {
      const m = new Map();
      for (const p of permissions) {
        const gid = Number(p.group_id || 0);
        m.set(gid, (m.get(gid) || 0) + 1);
      }
      return m;
    }

    function setBusy(el, on) {
      el?.classList?.toggle("admin-perms__saving", !!on);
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

    function restoreEditor() {
      if (!activeEditor) return;
      activeEditor.restore();
      activeEditor = null;
    }

    function renderGroups() {
      if (!groupsEl) return;
      const q = normalizeStr(groupSearchEl?.value);
      groupsEl.innerHTML = "";
      const counts = countByGroupId();

      const allItem = document.createElement("div");
      allItem.className = "admin-perms__group";
      allItem.dataset.active = activeGroupId === null ? "true" : "false";
      allItem.innerHTML = `
        <div class="admin-perms__group-name">
          <span>All</span>
          <span class="admin-perms__badge">${permissions.length}</span>
        </div>
        <div class="admin-perms__group-desc">All permissions</div>
      `;
      allItem.addEventListener("click", () => {
        activeGroupId = null;
        if (activeLabelEl) activeLabelEl.textContent = "All permissions";
        renderGroups();
        renderPerms();
      });
      groupsEl.appendChild(allItem);

      const filtered = groups
        .slice()
        .sort((a, b) => normalizeStr(a.group_name).localeCompare(normalizeStr(b.group_name)))
        .filter((g) => {
          if (!q) return true;
          return normalizeStr(g.group_name).includes(q) || normalizeStr(g.group_description).includes(q);
        });

      for (const g of filtered) {
        const gid = Number(g.group_id);
        const item = document.createElement("div");
        item.className = "admin-perms__group";
        item.dataset.groupId = String(gid);
        item.dataset.active = activeGroupId === gid ? "true" : "false";
        item.innerHTML = `
          <div class="admin-perms__group-name">
            <span></span>
            <span class="admin-perms__badge"></span>
          </div>
          <div class="admin-perms__group-desc"></div>
          <div class="admin-perms__group-actions">
            <button type="button" class="admin-perms__iconbtn" title="Edit group" data-ap-edit-group="1">E</button>
          </div>
        `;
        item.querySelector(".admin-perms__group-name span").textContent = g.group_name || `Group ${gid}`;
        item.querySelector(".admin-perms__badge").textContent = String(counts.get(gid) || 0);
        item.querySelector(".admin-perms__group-desc").textContent = g.group_description || "—";

        item.addEventListener("click", (e) => {
          if (e.target.closest("[data-ap-edit-group]")) return;
          activeGroupId = gid;
          if (activeLabelEl) activeLabelEl.textContent = `Group: ${g.group_name}`;
          renderGroups();
          renderPerms();
        });

        item.querySelector("[data-ap-edit-group]")?.addEventListener("click", (e) => {
          e.preventDefault();
          e.stopPropagation();
          restoreEditor();
          openGroupEditor(item, g);
        });

        groupsEl.appendChild(item);
      }

      const createItem = document.createElement("div");
      createItem.className = "admin-perms__group admin-perms__group--create";
      createItem.innerHTML = `
        <div class="admin-perms__group-name"><span>+ New group</span></div>
        <div class="admin-perms__group-desc">Create a new permission group</div>
      `;
      createItem.addEventListener("click", (e) => {
        e.preventDefault();
        restoreEditor();
        openGroupCreate(createItem);
      });
      groupsEl.appendChild(createItem);
    }

    function renderPerms() {
      if (!permsEl) return;
      const q = normalizeStr(permSearchEl?.value);
      permsEl.innerHTML = "";

      const filtered = permissions
        .slice()
        .filter((p) => {
          const gid = p.group_id === null || p.group_id === undefined ? null : Number(p.group_id);
          if (activeGroupId !== null && gid !== activeGroupId) return false;
          if (!q) return true;
          return (
            normalizeStr(p.permission_name).includes(q) ||
            normalizeStr(p.permission_description).includes(q) ||
            normalizeStr(p.group_name).includes(q)
          );
        })
        .sort((a, b) => normalizeStr(a.permission_name).localeCompare(normalizeStr(b.permission_name)));

      for (const p of filtered) {
        const row = document.createElement("div");
        row.className = "admin-perms__tr";
        row.dataset.permissionId = String(p.permission_id);
        row.innerHTML = `
          <div class="admin-perms__cell">
            <button type="button" class="admin-perms__field" data-ap-field="name"></button>
          </div>
          <div class="admin-perms__cell">
            <button type="button" class="admin-perms__field admin-perms__muted" data-ap-field="description"></button>
          </div>
          <div class="admin-perms__cell">
            <button type="button" class="admin-perms__field admin-perms__muted" data-ap-field="group"></button>
          </div>
        `;
        row.querySelector('[data-ap-field="name"]').textContent = p.permission_name || `PERM_${p.permission_id}`;
        row.querySelector('[data-ap-field="description"]').textContent = p.permission_description || "—";
        row.querySelector('[data-ap-field="group"]').textContent = p.group_name || "—";

        row.addEventListener("click", (e) => {
          const btn = e.target.closest("[data-ap-field]");
          if (!btn) return;
          e.preventDefault();
          e.stopPropagation();
          restoreEditor();
          openPermFieldEditor(btn, p);
        });

        permsEl.appendChild(row);
      }

      const create = document.createElement("div");
      create.className = "admin-perms__tr admin-perms__row-create";
      create.innerHTML = `
        <div class="admin-perms__cell"><button type="button" class="admin-perms__field">+ New permission</button></div>
        <div class="admin-perms__cell"></div>
        <div class="admin-perms__cell"></div>
      `;
      create.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        restoreEditor();
        openPermCreate(create);
      });
      permsEl.appendChild(create);
    }

    function openGroupCreate(host) {
      if (!host) return;
      const original = host;
      const wrapper = document.createElement("div");
      wrapper.className = "admin-perms__editor";
      wrapper.innerHTML = `
        <div class="admin-perms__create-form">
          <input class="forms__input" type="text" placeholder="Group name" data-x-name>
          <input class="forms__input" type="text" placeholder="Description (optional)" data-x-desc>
          <div class="admin-perms__editor-actions">
            <button type="button" class="btn btn--small btn--primary" data-x-save>Create</button>
            <button type="button" class="btn btn--small btn--secondary" data-x-cancel>Cancel</button>
          </div>
        </div>
      `;
      original.replaceWith(wrapper);
      const nameEl = wrapper.querySelector("[data-x-name]");
      const descEl = wrapper.querySelector("[data-x-desc]");

      function restore() {
        wrapper.replaceWith(original);
      }

      async function save() {
        const name = (nameEl.value || "").trim();
        const desc = (descEl.value || "").trim();
        if (!name) return alert("Group name is required");
        setBusy(wrapper, true);
        try {
          const json = await post("/admin/perms/group/create", { group_name: name, group_description: desc });
          groups.push(json.group);
          renderGroups();
        } catch (e) {
          alert(String(e?.message || e));
        } finally {
          setBusy(wrapper, false);
          restore();
        }
      }

      wrapper.querySelector("[data-x-save]")?.addEventListener("click", save);
      wrapper.querySelector("[data-x-cancel]")?.addEventListener("click", restoreEditor);
      nameEl?.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreEditor();
        } else if (e.key === "Enter") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => nameEl?.focus());
      activeEditor = { restore };
    }

    function openGroupEditor(itemEl, group) {
      const original = itemEl;
      const wrapper = document.createElement("div");
      wrapper.className = "admin-perms__editor";
      wrapper.innerHTML = `
        <div class="admin-perms__create-form">
          <input class="forms__input" type="text" placeholder="Group name" data-x-name>
          <input class="forms__input" type="text" placeholder="Description" data-x-desc>
          <div class="admin-perms__editor-actions">
            <button type="button" class="btn btn--small btn--primary" data-x-save>Save</button>
            <button type="button" class="btn btn--small btn--secondary" data-x-cancel>Cancel</button>
          </div>
        </div>
      `;
      original.replaceWith(wrapper);
      const nameEl = wrapper.querySelector("[data-x-name]");
      const descEl = wrapper.querySelector("[data-x-desc]");
      nameEl.value = group.group_name || "";
      descEl.value = group.group_description || "";

      function restore() {
        wrapper.replaceWith(original);
      }

      async function save() {
        const name = (nameEl.value || "").trim();
        const desc = (descEl.value || "").trim();
        if (!name) return alert("Group name is required");
        setBusy(wrapper, true);
        try {
          const json = await post(`/admin/perms/group/${group.group_id}/update`, { group_name: name, group_description: desc });
          const idx = groups.findIndex((g) => Number(g.group_id) === Number(group.group_id));
          if (idx >= 0) groups[idx] = json.group;
          // Update in permissions list too (for display).
          for (const p of permissions) {
            if (Number(p.group_id) === Number(group.group_id)) p.group_name = json.group.group_name;
          }
          renderGroups();
          renderPerms();
        } catch (e) {
          alert(String(e?.message || e));
        } finally {
          setBusy(wrapper, false);
          restore();
        }
      }

      wrapper.querySelector("[data-x-save]")?.addEventListener("click", save);
      wrapper.querySelector("[data-x-cancel]")?.addEventListener("click", restoreEditor);
      nameEl?.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreEditor();
        } else if (e.key === "Enter") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => nameEl?.focus());
      activeEditor = { restore };
    }

    function openPermFieldEditor(fieldBtn, perm) {
      const field = fieldBtn.dataset.apField;
      const original = fieldBtn;
      const wrapper = document.createElement("div");
      wrapper.className = "admin-perms__editor";

      const actions = document.createElement("div");
      actions.className = "admin-perms__editor-actions";
      const saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "btn btn--small btn--primary";
      saveBtn.textContent = "Save";
      const cancelBtn = document.createElement("button");
      cancelBtn.type = "button";
      cancelBtn.className = "btn btn--small btn--secondary";
      cancelBtn.textContent = "Cancel";
      actions.appendChild(saveBtn);
      actions.appendChild(cancelBtn);

      let input = null;
      if (field === "group") {
        input = document.createElement("select");
        input.className = "forms__input";
        const optNone = document.createElement("option");
        optNone.value = "";
        optNone.textContent = "—";
        input.appendChild(optNone);
        for (const g of groups.slice().sort((a, b) => normalizeStr(a.group_name).localeCompare(normalizeStr(b.group_name)))) {
          const opt = document.createElement("option");
          opt.value = String(g.group_id);
          opt.textContent = g.group_name;
          if (Number(perm.group_id) === Number(g.group_id)) opt.selected = true;
          input.appendChild(opt);
        }
      } else {
        input = document.createElement("input");
        input.className = "forms__input";
        input.type = "text";
        input.value = field === "name" ? (perm.permission_name || "") : (perm.permission_description || "");
      }

      wrapper.appendChild(input);
      wrapper.appendChild(actions);

      original.replaceWith(wrapper);

      function restore() {
        wrapper.replaceWith(original);
      }

      async function save() {
        const name = field === "name" ? (input.value || "").trim() : (perm.permission_name || "").trim();
        const desc = field === "description" ? (input.value || "").trim() : (perm.permission_description || "").trim();
        const gid = field === "group" ? (input.value || "") : (perm.group_id ?? "");
        if (!name) return alert("Permission name is required");
        setBusy(wrapper, true);
        try {
          const json = await post(`/admin/perms/permission/${perm.permission_id}/update`, {
            permission_name: name,
            permission_description: desc,
            group_id: gid,
          });
          const updated = json.permission;
          const idx = permissions.findIndex((p) => Number(p.permission_id) === Number(perm.permission_id));
          if (idx >= 0) permissions[idx] = updated;
          Object.assign(perm, updated);
          original.textContent =
            field === "name" ? (updated.permission_name || "") :
            field === "description" ? (updated.permission_description || "—") :
            (updated.group_name || "—");
          renderGroups();
          renderPerms();
        } catch (e) {
          alert(String(e?.message || e));
        } finally {
          setBusy(wrapper, false);
          restore();
        }
      }

      saveBtn.addEventListener("click", save);
      cancelBtn.addEventListener("click", restoreEditor);
      input.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreEditor();
        } else if (e.key === "Enter" && field !== "group") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => input.focus());
      activeEditor = { restore };
    }

    function openPermCreate(hostRow) {
      const original = hostRow;
      const wrapper = document.createElement("div");
      wrapper.className = "admin-perms__tr admin-perms__row-create";
      wrapper.innerHTML = `
        <div class="admin-perms__cell">
          <div class="admin-perms__create-form">
            <input class="forms__input" type="text" placeholder="Permission name" data-x-name>
          </div>
        </div>
        <div class="admin-perms__cell">
          <input class="forms__input" type="text" placeholder="Description (optional)" data-x-desc>
        </div>
        <div class="admin-perms__cell">
          <div class="admin-perms__create-form">
            <select class="forms__input" data-x-group></select>
            <div class="admin-perms__editor-actions">
              <button type="button" class="btn btn--small btn--primary" data-x-save>Create</button>
              <button type="button" class="btn btn--small btn--secondary" data-x-cancel>Cancel</button>
            </div>
          </div>
        </div>
      `;
      original.replaceWith(wrapper);

      const nameEl = wrapper.querySelector("[data-x-name]");
      const descEl = wrapper.querySelector("[data-x-desc]");
      const groupEl = wrapper.querySelector("[data-x-group]");

      const optNone = document.createElement("option");
      optNone.value = "";
      optNone.textContent = "—";
      groupEl.appendChild(optNone);
      for (const g of groups.slice().sort((a, b) => normalizeStr(a.group_name).localeCompare(normalizeStr(b.group_name)))) {
        const opt = document.createElement("option");
        opt.value = String(g.group_id);
        opt.textContent = g.group_name;
        if (activeGroupId !== null && Number(activeGroupId) === Number(g.group_id)) opt.selected = true;
        groupEl.appendChild(opt);
      }

      function restore() {
        wrapper.replaceWith(original);
      }

      async function save() {
        const name = (nameEl.value || "").trim();
        const desc = (descEl.value || "").trim();
        const gid = groupEl.value || "";
        if (!name) return alert("Permission name is required");
        setBusy(wrapper, true);
        try {
          const json = await post("/admin/perms/permission/create", {
            permission_name: name,
            permission_description: desc,
            group_id: gid,
          });
          permissions.push(json.permission);
          renderGroups();
          renderPerms();
        } catch (e) {
          alert(String(e?.message || e));
        } finally {
          setBusy(wrapper, false);
          restore();
        }
      }

      wrapper.querySelector("[data-x-save]")?.addEventListener("click", save);
      wrapper.querySelector("[data-x-cancel]")?.addEventListener("click", restoreEditor);
      nameEl?.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          restoreEditor();
        } else if (e.key === "Enter") {
          e.preventDefault();
          save();
        }
      });

      requestAnimationFrame(() => nameEl?.focus());
      activeEditor = { restore };
    }

    groupSearchEl?.addEventListener("input", renderGroups);
    permSearchEl?.addEventListener("input", renderPerms);

    renderGroups();
    renderPerms();

    document.addEventListener(
      "pointerdown",
      (e) => {
        if (!activeEditor) return;
        if (root.contains(e.target)) return;
        restoreEditor();
      },
      { passive: true },
    );
    root.addEventListener("keydown", (e) => {
      if (e.key === "Escape") restoreEditor();
    });
  }

  document.addEventListener("DOMContentLoaded", () => init(document));
  window.addEventListener("scaffold:fragmentLoaded", (e) => init(e?.detail?.root));
})();
