(() => {
  "use strict";

  const Ctx = window.ScaffoldContext;
  const Grid = window.DashboardGridUtils;
  const State = window.DashboardState;
  const Renderers = window.WidgetRenderers;
  const Data = window.WidgetData;

  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function init(root) {
    const scope = root || document;
    const rootEl = scope.querySelector("[data-dashboard-builder]");
    if (!rootEl || rootEl.dataset.bound) return;
    rootEl.dataset.bound = "1";

    const dashboard = Ctx.readContext(scope, "dashboard", {});
    const widgets = Ctx.readContext(scope, "widgets", []);
    const registryList = Ctx.readContext(scope, "widget-registry", []);
    const displayRoutes = Ctx.readContext(scope, "display-routes", []);
    const roles = new Set(Ctx.readContext(scope, "roles", []));
    const searchInput = rootEl.querySelector("#widgetSearch");

    const registry = new Map(registryList.map((w) => [w.key, w]));
    const gridEl = rootEl.querySelector("#builderGrid");
    const libraryEl = rootEl.querySelector("#widgetLibrary");
    const toolbar = rootEl.querySelector(".dashboard-toolbar__actions");
    const displayModal = rootEl.querySelector("#displayRouteModal");
    const permissionsModal = rootEl.querySelector("#permissionsModal");

    if (!gridEl || !libraryEl) return;

    if (window.WidgetSettingsModal?.init) {
      window.WidgetSettingsModal.init(rootEl);
    }

    State.init(dashboard, widgets);

    function toast(msg) {
      const el = document.createElement("div");
      el.className = "toast";
      el.textContent = msg;
      document.body.appendChild(el);
      setTimeout(() => el.remove(), 2200);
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

    function openModal(modal) {
      modal.classList.remove("modal--hidden");
      modal.setAttribute("aria-hidden", "false");
      const first = modal.querySelector("input, select, textarea, button");
      if (first) first.focus();
      return trapFocus(modal);
    }

    function closeModal(modal) {
      modal.classList.add("modal--hidden");
      modal.setAttribute("aria-hidden", "true");
    }

    function renderLibrary() {
      if (!libraryEl) return;
      libraryEl.innerHTML = "";
      const query = (searchInput?.value || "").trim().toLowerCase();
      const byCategory = {};
      registryList
        .filter((spec) => {
          if (!query) return true;
          const name = (spec.name || "").toLowerCase();
          const category = (spec.category || "").toLowerCase();
          return name.includes(query) || category.includes(query);
        })
        .forEach((spec) => {
          const cat = spec.category || "Other";
          byCategory[cat] = byCategory[cat] || [];
          byCategory[cat].push(spec);
        });
      Object.keys(byCategory).forEach((cat) => {
        const label = document.createElement("div");
        label.className = "dashboard-builder__category";
        label.textContent = cat;
        libraryEl.appendChild(label);
        byCategory[cat].forEach((spec) => {
          const item = document.createElement("div");
          item.className = "dashboard-builder__item";
          item.draggable = true;
          item.dataset.widgetType = spec.key;
          item.innerHTML = `
            <div class="dashboard-builder__item-name">${spec.name}</div>
            <div class="dashboard-builder__item-desc">${spec.renderer_hint || "widget"}</div>
          `;
          item.addEventListener("dragstart", (e) => {
            e.dataTransfer.setData("text/widget-type", spec.key);
          });
          item.addEventListener("click", () => {
            addWidget(spec.key, { x: 0, y: 0, w: spec.default_size?.w || 3, h: spec.default_size?.h || 2 });
          });
          libraryEl.appendChild(item);
        });
      });
    }

    function createWidgetCard(widget) {
      const card = document.createElement("article");
      card.className = "widget-card";
      if (widget.is_hidden) card.classList.add("widget-card--hidden");
      card.dataset.widgetId = widget.widget_id;
      card.dataset.widgetType = widget.widget_type;
      card.innerHTML = `
        <header class="widget-card__header" data-drag-handle="1">
          <div class="widget-card__titles">
            <h4 class="widget-card__title">${widget.title}</h4>
            ${widget.subtitle ? `<p class="widget-card__subtitle">${widget.subtitle}</p>` : ""}
          </div>
          <div class="widget-card__menu">
            <button class="btn btn--secondary btn--small btn--icon widget-card__menu-btn" type="button" aria-haspopup="true" aria-expanded="false">
              <svg class="hi-icon hi-icon--sm" aria-hidden="true"><use href="#hi-code"></use></svg>
            </button>
            <div class="widget-card__menu-list" role="menu" hidden>
              <button type="button" role="menuitem" data-action="edit">Edit settings</button>
              <button type="button" role="menuitem" data-action="duplicate">Duplicate</button>
              <button type="button" role="menuitem" data-action="hide">${widget.is_hidden ? "Show" : "Hide"}</button>
              <button type="button" role="menuitem" data-action="remove">Remove</button>
            </div>
          </div>
        </header>
        <div class="widget-card__body"><div class="widget-card__placeholder">Loading...</div></div>
        <footer class="widget-card__footer">
          <span class="widget-card__updated">Updated ${widget.updated_at || "-"}</span>
          <span class="widget-card__refresh">Auto refresh</span>
        </footer>
        <div class="widget-card__resize" data-resize="se" aria-hidden="true"></div>
      `;
      return card;
    }

    function renderGrid() {
      gridEl.innerHTML = "";
      const state = State.getState();
      if (!state.widgets.length) {
        gridEl.classList.add("is-empty");
        return;
      }
      gridEl.classList.remove("is-empty");
      const cfg = Grid.getGridConfig(gridEl);
      state.widgets.forEach((widget) => {
        const card = createWidgetCard(widget);
        const pos = Grid.normalizePosition(widget.position || widget.position_json || {}, cfg.cols);
        widget.position = pos;
        const style = Grid.positionStyle(pos);
        card.style.gridColumn = style.gridColumn;
        card.style.gridRow = style.gridRow;
        gridEl.appendChild(card);
        bindWidgetInteractions(card, widget);
        loadWidgetData(card, widget);
      });
    }

    async function loadWidgetData(card, widget) {
      try {
        const payload = await Data.loadWidget(widget, dashboard.dashboard_id, { context: { view: "builder" } });
        Renderers.renderWidget(card, payload, widget);
      } catch {
        const body = card.querySelector(".widget-card__body");
        if (body) body.innerHTML = `<div class="widget-card__placeholder">Failed to load</div>`;
      }
    }

    function bindWidgetMenu(card, widget) {
      const btn = card.querySelector(".widget-card__menu-btn");
      const menu = card.querySelector(".widget-card__menu-list");
      if (!btn || !menu) return;
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const open = !menu.hasAttribute("hidden");
        menu.toggleAttribute("hidden", open);
        btn.setAttribute("aria-expanded", String(!open));
        if (!open) {
          const onDoc = (evt) => {
            if (!card.contains(evt.target)) {
              menu.setAttribute("hidden", "true");
              btn.setAttribute("aria-expanded", "false");
            }
          };
          document.addEventListener("click", onDoc, { once: true });
        }
      });
      menu.querySelectorAll("button").forEach((item) => {
        item.addEventListener("click", async () => {
          menu.setAttribute("hidden", "true");
          btn.setAttribute("aria-expanded", "false");
          const action = item.dataset.action;
          if (action === "edit") {
            const spec = registry.get(widget.widget_type);
            window.WidgetSettingsModal.open(widget, spec, async (patch) => {
              await updateWidget(widget.widget_id, patch);
            });
          }
          if (action === "duplicate") {
            await duplicateWidget(widget.widget_id);
          }
          if (action === "hide") {
            await updateWidget(widget.widget_id, { is_hidden: widget.is_hidden ? 0 : 1 });
          }
          if (action === "remove") {
            if (confirm("Remove this widget?")) {
              await deleteWidget(widget.widget_id);
            }
          }
        });
      });
    }

    function bindWidgetInteractions(card, widget) {
      bindWidgetMenu(card, widget);
      const dragHandle = card.querySelector("[data-drag-handle]");
      if (dragHandle) {
        dragHandle.addEventListener("pointerdown", (e) => startDrag(e, card, widget));
      }
      const resizeHandle = card.querySelector("[data-resize]");
      if (resizeHandle) {
        resizeHandle.addEventListener("pointerdown", (e) => startResize(e, card, widget));
      }
    }

    function startDrag(e, card, widget) {
      if (e.button !== 0) return;
      const cfg = Grid.getGridConfig(gridEl);
      const start = { x: widget.position.x, y: widget.position.y };
      const origin = { x: e.clientX, y: e.clientY };
      card.setPointerCapture(e.pointerId);
      function onMove(ev) {
        const dx = ev.clientX - origin.x;
        const dy = ev.clientY - origin.y;
        const colDelta = Math.round(dx / (cfg.colWidth + cfg.gap));
        const rowDelta = Math.round(dy / cfg.rowHeight);
        const pos = Grid.normalizePosition(
          { x: start.x + colDelta, y: start.y + rowDelta, w: widget.position.w, h: widget.position.h },
          cfg.cols,
        );
        const style = Grid.positionStyle(pos);
        card.style.gridColumn = style.gridColumn;
        card.style.gridRow = style.gridRow;
      }
      function onUp(ev) {
        card.releasePointerCapture(ev.pointerId);
        card.removeEventListener("pointermove", onMove);
        card.removeEventListener("pointerup", onUp);
        const rect = card.getBoundingClientRect();
        const pos = Grid.pointToGrid(gridEl, rect.left + 4, rect.top + 4, widget.position);
        widget.position = pos;
        const next = Grid.resolveCollisions(State.getState().widgets, cfg.cols);
        State.setWidgets(next, true);
        renderGrid();
      }
      card.addEventListener("pointermove", onMove);
      card.addEventListener("pointerup", onUp);
    }

    function startResize(e, card, widget) {
      if (e.button !== 0) return;
      const cfg = Grid.getGridConfig(gridEl);
      const origin = { x: e.clientX, y: e.clientY };
      const start = { w: widget.position.w, h: widget.position.h };
      card.setPointerCapture(e.pointerId);
      function onMove(ev) {
        const dx = ev.clientX - origin.x;
        const dy = ev.clientY - origin.y;
        const wDelta = Math.round(dx / (cfg.colWidth + cfg.gap));
        const hDelta = Math.round(dy / cfg.rowHeight);
        const pos = Grid.normalizePosition(
          { x: widget.position.x, y: widget.position.y, w: start.w + wDelta, h: start.h + hDelta },
          cfg.cols,
        );
        const style = Grid.positionStyle(pos);
        card.style.gridColumn = style.gridColumn;
        card.style.gridRow = style.gridRow;
      }
      function onUp(ev) {
        card.releasePointerCapture(ev.pointerId);
        card.removeEventListener("pointermove", onMove);
        card.removeEventListener("pointerup", onUp);
        const dx = ev.clientX - origin.x;
        const dy = ev.clientY - origin.y;
        const wDelta = Math.round(dx / (cfg.colWidth + cfg.gap));
        const hDelta = Math.round(dy / cfg.rowHeight);
        const pos = Grid.normalizePosition(
          { x: widget.position.x, y: widget.position.y, w: start.w + wDelta, h: start.h + hDelta },
          cfg.cols,
        );
        widget.position = pos;
        const next = Grid.resolveCollisions(State.getState().widgets, cfg.cols);
        State.setWidgets(next, true);
        renderGrid();
      }
      card.addEventListener("pointermove", onMove);
      card.addEventListener("pointerup", onUp);
    }

    function addWidget(widgetType, position) {
      const spec = registry.get(widgetType);
      if (!spec) return;
      const payload = {
        widget_type: widgetType,
        position,
        title: spec.name,
        data_source_key: spec.default_data_source_key,
        options: spec.default_options || {},
      };
      fetch(`/api/dashboards/${dashboard.dashboard_id}/widgets`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
        body: JSON.stringify(payload),
      })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          State.addWidget(data.widget);
          const cfg = Grid.getGridConfig(gridEl);
          const next = Grid.resolveCollisions(State.getState().widgets, cfg.cols);
          State.setWidgets(next, false);
          renderGrid();
        })
        .catch(() => toast("Failed to add widget"));
    }

    function updateWidget(widgetId, patch) {
      return fetch(`/api/widgets/${widgetId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
        body: JSON.stringify(patch),
      })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          State.updateWidget(widgetId, data.widget, false);
          renderGrid();
        })
        .catch(() => toast("Failed to update widget"));
    }

    function deleteWidget(widgetId) {
      return fetch(`/api/widgets/${widgetId}`, { method: "DELETE", headers: { "X-CSRF-Token": csrfToken() } })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          State.removeWidget(widgetId);
          renderGrid();
        })
        .catch(() => toast("Failed to remove widget"));
    }

    function duplicateWidget(widgetId) {
      return fetch(`/api/widgets/${widgetId}/duplicate`, { method: "POST", headers: { "X-CSRF-Token": csrfToken() } })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          State.addWidget(data.widget);
          renderGrid();
        })
        .catch(() => toast("Failed to duplicate widget"));
    }

    function saveLayout() {
      const state = State.getState();
      const positions = state.widgets.map((w) => ({
        widget_id: w.widget_id,
        position: w.position,
      }));
      fetch(`/api/dashboards/${dashboard.dashboard_id}/widgets/reorder`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
        body: JSON.stringify({ positions }),
      })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          State.setDirty(false);
          toast("Layout saved");
        })
        .catch(() => toast("Failed to save layout"));
    }

    function exportJson() {
      const state = State.getState();
      const payload = {
        dashboard: dashboard,
        widgets: state.widgets,
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${dashboard.slug || "dashboard"}.json`;
      a.click();
      URL.revokeObjectURL(url);
    }

    function importJson() {
      if (!roles.has("ADMIN")) {
        toast("Admin only");
        return;
      }
      const input = document.createElement("input");
      input.type = "file";
      input.accept = "application/json";
      input.addEventListener("change", () => {
        const file = input.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          try {
            const data = JSON.parse(reader.result);
            fetch(`/api/dashboards/${dashboard.dashboard_id}/import`, {
              method: "POST",
              headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
              body: JSON.stringify({ widgets: data.widgets || [] }),
            })
              .then((r) => r.json())
              .then((res) => {
                if (res.status !== "success") throw new Error(res.message);
                window.location.reload();
              })
              .catch(() => toast("Import failed"));
          } catch {
            toast("Invalid JSON");
          }
        };
        reader.readAsText(file);
      });
      input.click();
    }

    function previewKiosk() {
      if (displayRoutes.length) {
        window.open(`/display/${displayRoutes[0].route_slug}`, "_blank");
      } else {
        window.open(`/dashboards/${dashboard.dashboard_id}`, "_blank");
      }
    }

    function duplicateDashboard() {
      fetch(`/api/dashboards/${dashboard.dashboard_id}/duplicate`, { method: "POST", headers: { "X-CSRF-Token": csrfToken() } })
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") throw new Error(data.message);
          window.location.href = `/dashboards/${data.dashboard.dashboard_id}/edit`;
        })
        .catch(() => toast("Failed to duplicate"));
    }

    function openDisplayRouteModal() {
      if (!displayModal) return;
      const cleanup = openModal(displayModal);
      const close = () => {
        cleanup();
        closeModal(displayModal);
        document.removeEventListener("keydown", onKey);
      };
      const onKey = (e) => {
        if (e.key === "Escape") close();
      };
      document.addEventListener("keydown", onKey);
      const slugInput = displayModal.querySelector("#displaySlug");
      const titleInput = displayModal.querySelector("#displayTitle");
      const pinToggle = displayModal.querySelector("#displayRequiresPin");
      const pinInput = displayModal.querySelector("#displayPin");
      if (slugInput && !slugInput.value) {
        slugInput.value = (dashboard.name || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
      }
      if (titleInput && !titleInput.value) {
        titleInput.value = dashboard.name || "Display";
      }
      if (pinToggle && pinInput) {
        pinInput.disabled = !pinToggle.checked;
        pinToggle.addEventListener("change", () => {
          pinInput.disabled = !pinToggle.checked;
          if (!pinToggle.checked) pinInput.value = "";
        });
      }
      displayModal.querySelector("[data-action='cancel']").onclick = close;
      displayModal.querySelector(".modal-close").onclick = close;
      displayModal.addEventListener(
        "click",
        (e) => {
          if (e.target === displayModal) close();
        },
        { once: true },
      );
    }

    function bindDisplayRouteForm() {
      if (!displayModal) return;
      const form = displayModal.querySelector("#displayRouteForm");
      const result = displayModal.querySelector("#displayRouteResult");
      if (!form) return;
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const payload = {
          dashboard_id: dashboard.dashboard_id,
          route_slug: form.querySelector("#displaySlug").value.trim(),
          title: form.querySelector("#displayTitle").value.trim() || dashboard.name,
          description: form.querySelector("#displayDescription").value.trim(),
          requires_pin: form.querySelector("#displayRequiresPin").checked,
          pin: form.querySelector("#displayPin").value.trim(),
        };
        const res = await fetch("/api/display-routes", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (data.status !== "success") {
          toast(data.message || "Failed to create display route");
          return;
        }
        const link = `${window.location.origin}/display/${data.display_route.route_slug}`;
        if (result) {
          result.hidden = false;
          result.textContent = `Display ready: ${link}`;
        }
      });
    }

    function openPermissionsModal() {
      if (!permissionsModal) return;
      const cleanup = openModal(permissionsModal);
      const close = () => {
        cleanup();
        closeModal(permissionsModal);
        document.removeEventListener("keydown", onKey);
      };
      const onKey = (e) => {
        if (e.key === "Escape") close();
      };
      document.addEventListener("keydown", onKey);
      permissionsModal.querySelector("[data-action='cancel']").onclick = close;
      permissionsModal.querySelector(".modal-close").onclick = close;
      permissionsModal.addEventListener(
        "click",
        (e) => {
          if (e.target === permissionsModal) close();
        },
        { once: true },
      );
      loadPermissions();
    }

    function loadPermissions() {
      if (!permissionsModal) return;
      const list = permissionsModal.querySelector("#permissionsList");
      if (!list) return;
      list.innerHTML = "";
      fetch(`/api/dashboards/${dashboard.dashboard_id}/permissions`)
        .then((r) => r.json())
        .then((data) => {
          if (data.status !== "success") return;
          data.permissions.forEach((p) => {
            const row = document.createElement("div");
            row.className = "dashboard-modal__list-row";
            row.innerHTML = `
              <span>${p.subject_type} ${p.subject_id}</span>
              <span>V:${p.can_view} E:${p.can_edit} S:${p.can_share}</span>
              <button class="btn btn--secondary btn--small" type="button">Remove</button>
            `;
            row.querySelector("button").addEventListener("click", () => {
              fetch(`/api/dashboards/${dashboard.dashboard_id}/permissions/${p.perm_id}`, {
                method: "DELETE",
                headers: { "X-CSRF-Token": csrfToken() },
              })
                .then(() => loadPermissions());
            });
            list.appendChild(row);
          });
        });
    }

    function bindPermissionsForm() {
      if (!permissionsModal) return;
      const form = permissionsModal.querySelector("#permissionsForm");
      if (!form) return;
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const payload = {
          subject_type: form.querySelector("#permSubjectType").value,
          subject_id: Number(form.querySelector("#permSubjectId").value),
          can_view: form.querySelector("#permView").checked,
          can_edit: form.querySelector("#permEdit").checked,
          can_share: form.querySelector("#permShare").checked,
        };
        fetch(`/api/dashboards/${dashboard.dashboard_id}/permissions`, {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
          body: JSON.stringify(payload),
        })
          .then((r) => r.json())
          .then((data) => {
            if (data.status !== "success") {
              toast(data.message || "Failed to add permission");
              return;
            }
            loadPermissions();
          });
      });
    }

    function bindToolbar() {
      if (!toolbar) return;
      toolbar.querySelectorAll("[data-action]").forEach((btn) => {
        const action = btn.dataset.action;
        btn.addEventListener("click", () => {
          if (action === "save") saveLayout();
          if (action === "undo") {
            State.undo();
            renderGrid();
          }
          if (action === "redo") {
            State.redo();
            renderGrid();
          }
          if (action === "preview") previewKiosk();
          if (action === "display-route") openDisplayRouteModal();
          if (action === "share") openPermissionsModal();
          if (action === "duplicate") duplicateDashboard();
          if (action === "export") exportJson();
          if (action === "import") importJson();
        });
      });
    }

    gridEl.addEventListener("dragover", (e) => e.preventDefault());
    gridEl.addEventListener("drop", (e) => {
      e.preventDefault();
      const widgetType = e.dataTransfer.getData("text/widget-type");
      const spec = registry.get(widgetType);
      if (!spec) return;
      const position = Grid.pointToGrid(gridEl, e.clientX, e.clientY, spec.default_size || { w: 3, h: 2 });
      addWidget(widgetType, position);
    });

    bindDisplayRouteForm();
    bindPermissionsForm();
    bindToolbar();
    if (searchInput) {
      searchInput.addEventListener("input", renderLibrary);
    }
    renderLibrary();
    renderGrid();
  }

  if (document.readyState !== "loading") {
    init(document);
  } else {
    document.addEventListener("DOMContentLoaded", () => init(document));
  }
  window.addEventListener("scaffold:fragmentLoaded", (e) => init(e.detail?.root));
})();
