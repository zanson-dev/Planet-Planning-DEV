(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  const STORAGE_KEY = "scaffold.sidebar.v1";
  const MOBILE_MAX = 900;

  const ICONS = {
    "layout-dashboard": `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 4h7v9H4z"/><path d="M13 4h7v5h-7z"/><path d="M13 11h7v9h-7z"/><path d="M4 15h7v5H4z"/></svg>`,
    folder: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7h6l2 2h10v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 7v-1a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v1"/></svg>`,
    "folder-open": `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7h6l2 2h10v3"/><path d="M21 12l-2 8H5a2 2 0 0 1-2-2V7"/><path d="M21 12H8a2 2 0 0 0-2 1.5L4.6 20"/></svg>`,
    archive: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7h18v4H3z"/><path d="M5 11v9h14v-9"/><path d="M10 15h4"/></svg>`,
    timeline: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 6h6"/><path d="M4 12h10"/><path d="M4 18h14"/><path d="M14 12l3-3 3 3"/><path d="M17 9v9"/></svg>`,
    shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 2l8 4v6c0 5-3.5 9.5-8 10-4.5-.5-8-5-8-10V6z"/><path d="M9.5 12l1.8 1.8L15 10"/></svg>`,
    settings: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/><path d="M19.4 15a7.8 7.8 0 0 0 .1-2l2-1.2-2-3.6-2.3.7a7.3 7.3 0 0 0-1.7-1l-.3-2.4H10.8l-.3 2.4a7.3 7.3 0 0 0-1.7 1L6.5 8.2l-2 3.6 2 1.2a7.8 7.8 0 0 0 .1 2l-2 1.2 2 3.6 2.3-.7c.5.4 1.1.7 1.7 1l.3 2.4h4.4l.3-2.4c.6-.3 1.2-.6 1.7-1l2.3.7 2-3.6z"/></svg>`,
  };

  function isMobile() {
    return window.innerWidth <= MOBILE_MAX;
  }

  function readState() {
    return U.storageGetJson(STORAGE_KEY, {
      collapsed: false,
      width: 240,
      expanded: [],
      activeId: null,
      mobileOpen: false,
    });
  }

  function writeState(state) {
    U.storageSetJson(STORAGE_KEY, state);
  }

  function applyIcons(sidebarEl) {
    U.qsa("[data-icon]", sidebarEl).forEach((el) => {
      const name = el.dataset.icon;
      const svg = ICONS[name];
      if (svg) el.innerHTML = svg;
      el.style.color = "rgba(255,255,255,.88)";
      el.style.display = "grid";
      el.style.placeItems = "center";
    });
  }

  function setSidebarWidth(sidebarEl, width) {
    const w = U.clamp(width, 200, 360);
    document.documentElement.style.setProperty("--sb-width", `${w}px`);
    return w;
  }

  function setCollapsed(sidebarEl, collapsed) {
    sidebarEl.dataset.collapsed = collapsed ? "true" : "false";
  }

  function setMobileOpen(sidebarEl, open) {
    sidebarEl.dataset.mobileOpen = open ? "true" : "false";
  }

  function setBackdrop(backdropEl, show) {
    backdropEl.hidden = !show;
  }

  function updateActive(sidebarEl, activeId) {
    U.qsa(".sb-row[aria-current]", sidebarEl).forEach((el) => el.removeAttribute("aria-current"));
    if (!activeId) return;
    const row = U.qs(`.sb-row[data-nav-id="${CSS.escape(activeId)}"]`, sidebarEl);
    if (row) row.setAttribute("aria-current", "page");
  }

  function applyExpanded(sidebarEl, expandedIds) {
    const expanded = new Set(expandedIds || []);
    U.qsa(".sb-item.is-parent", sidebarEl).forEach((li) => {
      const id = li.dataset.navId;
      const on = expanded.has(id);
      li.dataset.expanded = on ? "true" : "false";
      const btn = U.qs(`.sb-row[data-nav-id="${CSS.escape(id)}"]`, li);
      const submenu = U.qs(".sb-submenu", li);
      if (btn) btn.setAttribute("aria-expanded", on ? "true" : "false");
      if (submenu) submenu.hidden = !on;
    });
  }

  function setTooltips(sidebarEl, on) {
    U.qsa(".sb-row", sidebarEl).forEach((btn) => {
      if (on) btn.title = btn.getAttribute("aria-label") || "";
      else btn.removeAttribute("title");
    });
  }

  function initSidebar() {
    const sidebarEl = U.qs("[data-sidebar]");
    const backdropEl = U.qs("[data-sidebar-backdrop]");
    const toggleEl = U.qs("[data-sidebar-toggle]");
    const resizeEl = U.qs("[data-sidebar-resize]");
    if (!sidebarEl || !backdropEl || !toggleEl || !resizeEl) return;

    applyIcons(sidebarEl);

    const state = readState();
    state.width = setSidebarWidth(sidebarEl, state.width || 240);
    setCollapsed(sidebarEl, !!state.collapsed);
    setTooltips(sidebarEl, !!state.collapsed);
    applyExpanded(sidebarEl, state.expanded || []);
    updateActive(sidebarEl, state.activeId);
    toggleEl.setAttribute("aria-pressed", state.collapsed ? "true" : "false");

    // If the URL is a deep link (e.g. /gantt), align active highlight + expand parents.
    const currentPath = window.__SCAFFOLD_CURRENT_PATH__ || window.location.pathname;
    const routeBtn = U.qs(`.sb-row[data-route="${CSS.escape(currentPath)}"]`, sidebarEl);
    if (routeBtn) {
      state.activeId = routeBtn.dataset.navId;
      updateActive(sidebarEl, state.activeId);
      const parentItems = [];
      let p = routeBtn.closest(".sb-submenu");
      while (p) {
        const li = p.closest(".sb-item.is-parent");
        if (li?.dataset?.navId) parentItems.push(li.dataset.navId);
        p = li ? li.closest(".sb-submenu") : null;
      }
      for (const id of parentItems) {
        if (!state.expanded.includes(id)) state.expanded.push(id);
      }
      applyExpanded(sidebarEl, state.expanded);
      writeState(state);
    }

    function persist() {
      writeState(state);
    }

    function closeMobile() {
      state.mobileOpen = false;
      setMobileOpen(sidebarEl, false);
      setBackdrop(backdropEl, false);
      persist();
    }

    function openMobile() {
      state.mobileOpen = true;
      setMobileOpen(sidebarEl, true);
      setBackdrop(backdropEl, true);
      persist();
    }

    toggleEl.addEventListener("click", () => {
      if (isMobile()) return state.mobileOpen ? closeMobile() : openMobile();
      state.collapsed = !state.collapsed;
      setCollapsed(sidebarEl, state.collapsed);
      setTooltips(sidebarEl, state.collapsed);
      toggleEl.setAttribute("aria-pressed", state.collapsed ? "true" : "false");
      persist();
    });

    backdropEl.addEventListener("click", closeMobile);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && isMobile() && state.mobileOpen) closeMobile();
    });

    sidebarEl.addEventListener("click", (e) => {
      const btn = e.target.closest(".sb-row[data-nav-action]");
      if (!btn) return;
      const action = btn.dataset.navAction;
      const id = btn.dataset.navId;

      if (action === "toggle") {
        const isOn = state.expanded.includes(id);
        state.expanded = isOn ? state.expanded.filter((x) => x !== id) : state.expanded.concat([id]);
        applyExpanded(sidebarEl, state.expanded);
        return persist();
      }

      if (action === "open") {
        const route = btn.dataset.route;
        const ctrl = e.ctrlKey || e.metaKey;
        state.activeId = id;
        updateActive(sidebarEl, id);
        persist();

        if (route) {
          window.ScaffoldTiles?.openRoute(route, { newPanel: ctrl, replaceActive: !ctrl, focus: true });
          history.pushState(null, "", route);
          window.__SCAFFOLD_CURRENT_PATH__ = route;
        }
        if (isMobile()) closeMobile();
      }
    });

    // Drag-resize (desktop only)
    let resizing = null;
    resizeEl.addEventListener("pointerdown", (e) => {
      if (isMobile() || state.collapsed) return;
      e.preventDefault();
      resizeEl.setPointerCapture(e.pointerId);
      resizing = { startX: e.clientX, start: state.width };
    });
    resizeEl.addEventListener("pointermove", (e) => {
      if (!resizing) return;
      const delta = e.clientX - resizing.startX;
      state.width = setSidebarWidth(sidebarEl, resizing.start + delta);
    });
    resizeEl.addEventListener("pointerup", (e) => {
      if (!resizing) return;
      resizeEl.releasePointerCapture(e.pointerId);
      resizing = null;
      persist();
    });

    // Keyboard toggle (Ctrl+B)
    document.addEventListener("keydown", (e) => {
      const key = (e.key || "").toLowerCase();
      if ((e.ctrlKey || e.metaKey) && key === "b") {
        e.preventDefault();
        toggleEl.click();
      }
    });

    // React to viewport changes for mobile overlay
    window.addEventListener(
      "resize",
      U.debounce(() => {
        if (!isMobile()) {
          setBackdrop(backdropEl, false);
          state.mobileOpen = false;
          setMobileOpen(sidebarEl, false);
          persist();
        }
      }, 120),
    );
  }

  document.addEventListener("DOMContentLoaded", initSidebar);
})();
