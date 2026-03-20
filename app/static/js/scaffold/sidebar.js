(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  const STORAGE_KEY = "scaffold.sidebar.v1";
  const MOBILE_MAX = 900;

  const ICONS = {
    "layout-dashboard": `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 4h7v9H4z"/><path d="M13 4h7v5h-7z"/><path d="M13 11h7v9h-7z"/><path d="M4 15h7v5H4z"/></svg>`,
    folder: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7h6l2 2h10v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 7v-1a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v1"/></svg>`,
    clock: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z"/><path d="M12 6v6l4 2"/></svg>`,
    users: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><path d="M9.5 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"/><path d="M22 21v-2a3.5 3.5 0 0 0-2.5-3.4"/><path d="M17 3.1a4 4 0 0 1 0 7.8"/></svg>`,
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

  function setSidebarWidth(width) {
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

  function navTrailForId(sidebarEl, activeId) {
    if (!activeId) return [];
    const row = U.qs(`.sb-row[data-nav-id="${CSS.escape(activeId)}"]`, sidebarEl);
    if (!row) return [];
    const labels = [];
    let item = row.closest(".sb-item");
    while (item) {
      const currentRow = U.qs(`.sb-row[data-nav-id="${CSS.escape(item.dataset.navId || "")}"]`, item);
      const label = currentRow?.getAttribute("aria-label") || currentRow?.querySelector(".sb-label")?.textContent || "";
      if (label) labels.unshift(label.trim());
      item = item.parentElement?.closest(".sb-item");
    }
    return labels;
  }

  function summaryForNavId(activeId) {
    const summaries = {
      projects: "Hantera projektets planering, ekonomi och produktion från en tydlig operativ startpunkt.",
      time: "Följ upp tid, resursbelastning och rapportering utan att lämna arbetsytan.",
      dashboards: "Visa helhetsbilden när du behöver ledningsöversikt eller demo-ready presentation.",
      manage_clients: "Arbeta vidare med relationer, kommersiell pipeline och klientrapporter.",
      invoices: "Växla till fakturaflödet för inkommande granskning, approvals och utgående leverans.",
      human_resources: "Fortsätt med medarbetare, onboarding, ärenden och HR-uppföljning.",
      config: "Justera kontrollplanet för roller, settings och systemkonfiguration.",
      home: "Starta från command center och öppna nästa operativa panel när du är redo.",
    };
    return summaries[activeId] || "Öppna en panel i den aktiva sektionen för att fortsätta arbetsflödet.";
  }

  function updateSpotlight(sidebarEl, activeId) {
    const sectionEl = U.qs("[data-sb-section]", sidebarEl);
    const titleEl = U.qs("[data-sb-title]", sidebarEl);
    const summaryEl = U.qs("[data-sb-summary]", sidebarEl);
    if (!sectionEl || !titleEl || !summaryEl) return;

    const trail = navTrailForId(sidebarEl, activeId);
    if (!trail.length) {
      sectionEl.textContent = "Workspace Overview";
      titleEl.textContent = "Välj en operativ yta";
      summaryEl.textContent = "Öppna Projekt, Dashboards eller Settings för att fortsätta i rätt arbetsflöde.";
      return;
    }

    sectionEl.textContent = trail[0];
    titleEl.textContent = trail[trail.length - 1];
    summaryEl.textContent = summaryForNavId(activeId);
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

  function expandParentsForBtn(btn, sidebarEl, state) {
    const parentItems = [];
    let p = btn.closest(".sb-submenu");
    while (p) {
      const li = p.closest(".sb-item.is-parent");
      if (li?.dataset?.navId) parentItems.push(li.dataset.navId);
      p = li ? li.closest(".sb-submenu") : null;
    }
    for (const id of parentItems) {
      if (!state.expanded.includes(id)) state.expanded.push(id);
    }
    applyExpanded(sidebarEl, state.expanded);
  }

  function initSidebar() {
    const sidebarEl = U.qs("[data-sidebar]");
    const backdropEl = U.qs("[data-sidebar-backdrop]");
    const toggleEl = U.qs("[data-sidebar-toggle]");
    const resizeEl = U.qs("[data-sidebar-resize]");
    if (!sidebarEl || !backdropEl || !toggleEl || !resizeEl) return;

    applyIcons(sidebarEl);

    const state = readState();
    state.width = setSidebarWidth(state.width || 240);
    setCollapsed(sidebarEl, !!state.collapsed);
    setTooltips(sidebarEl, !!state.collapsed);
    applyExpanded(sidebarEl, state.expanded || []);
    updateActive(sidebarEl, state.activeId);
    updateSpotlight(sidebarEl, state.activeId);
    toggleEl.setAttribute("aria-pressed", state.collapsed ? "true" : "false");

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
        updateSpotlight(sidebarEl, id);
        expandParentsForBtn(btn, sidebarEl, state);
        persist();

        if (route) {
          window.ScaffoldNav?.go(route, { newPanel: ctrl, replaceActive: !ctrl, focus: true });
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
      state.width = setSidebarWidth(resizing.start + delta);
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

    // Sync active highlight from workspace
    window.addEventListener("scaffold:routeChanged", (e) => {
      const route = e?.detail?.route;
      const navId = e?.detail?.navId;
      if (navId) {
        state.activeId = navId;
        updateActive(sidebarEl, navId);
        updateSpotlight(sidebarEl, navId);
        const btn = U.qs(`.sb-row[data-nav-id="${CSS.escape(navId)}"]`, sidebarEl);
        if (btn) expandParentsForBtn(btn, sidebarEl, state);
        persist();
        return;
      }
      if (route) {
        // Try to match sidebar item by route
        const btn = U.qs(`.sb-row[data-route="${CSS.escape(route)}"]`, sidebarEl);
        if (btn?.dataset?.navId) {
          state.activeId = btn.dataset.navId;
          updateActive(sidebarEl, state.activeId);
          updateSpotlight(sidebarEl, state.activeId);
          expandParentsForBtn(btn, sidebarEl, state);
          persist();
        }
      }
    });

    const currentPath = window.__SCAFFOLD_CURRENT_PATH__;
    if (!state.activeId && currentPath) {
      const currentRoute = String(currentPath).split("?", 1)[0];
      const btn = U.qs(`.sb-row[data-route="${CSS.escape(currentRoute)}"]`, sidebarEl);
      if (btn?.dataset?.navId) {
        state.activeId = btn.dataset.navId;
        updateActive(sidebarEl, state.activeId);
        updateSpotlight(sidebarEl, state.activeId);
        expandParentsForBtn(btn, sidebarEl, state);
        persist();
      }
    } else {
      updateSpotlight(sidebarEl, state.activeId);
    }

    function navSignature(nav) {
      const parts = [];
      function walk(items, parentId) {
        for (const it of items || []) {
          const id = String(it.id || "");
          const label = String(it.label || "");
          const route = it.route ? String(it.route) : "";
          const childIds = (it.children || []).map((c) => String(c.id || "")).join(",");
          parts.push([parentId || "", id, label, route, childIds].join("|"));
          if (it.children && it.children.length) walk(it.children, id);
        }
      }
      walk(nav?.sidebar || [], "");
      return parts.join(";;");
    }

    let lastSig = navSignature(window.__SCAFFOLD_NAVIGATION__ || {});

    function flattenBadges(items, out = {}) {
      for (const it of items || []) {
        if (it && typeof it === "object" && "id" in it) {
          out[String(it.id)] = it.badge;
        }
        if (it?.children && it.children.length) flattenBadges(it.children, out);
      }
      return out;
    }

    function applyBadgeForId(navId, badgeValue) {
      const li = U.qs(`.sb-item[data-nav-id="${CSS.escape(navId)}"]`, sidebarEl);
      if (!li) return;
      const row = U.qs(`.sb-row[data-nav-id="${CSS.escape(navId)}"]`, li) || U.qs(".sb-row", li);
      if (!row) return;

      const normalized = badgeValue === true ? 1 : badgeValue;
      const show = normalized !== null && normalized !== undefined && normalized !== 0 && normalized !== "0" && normalized !== "";
      let badgeEl = U.qs(".sb-badge", row);

      if (!show) {
        badgeEl?.remove();
        return;
      }

      if (!badgeEl) {
        badgeEl = document.createElement("span");
        badgeEl.className = "sb-badge";
        row.appendChild(badgeEl);
      }
      badgeEl.textContent = String(normalized);
      badgeEl.setAttribute("aria-label", `${String(normalized)} notifications`);
    }

    window.ScaffoldSidebar = {
      render(nav) {
        try {
          const sig = navSignature(nav || {});
          if (lastSig && sig && sig !== lastSig) {
            console.info("[Scaffold] Navigation structure changed; reloading page");
            window.location.reload();
            return;
          }
          lastSig = sig || lastSig;

          const badges = flattenBadges(nav?.sidebar || []);
          for (const [id, v] of Object.entries(badges)) {
            applyBadgeForId(id, v);
          }
        } catch (err) {
          console.error("[Scaffold] Sidebar render failed", err);
        }
      },
    };
  }

  document.addEventListener("DOMContentLoaded", initSidebar);
})();

(function () {
  if (!window.io) return;

  const socket = io();

  socket.on("scaffold:navigation:reload", (payload) => {
    console.info(
      "[Scaffold] Navigation reloaded",
      payload
    );

    // Option A: soft refresh navigation only
    reloadNavigationFromServer();

    // Option B (fallback): full page reload
    // window.location.reload();
  });

  async function reloadNavigationFromServer() {
    if (reloadNavigationFromServer._inFlight) return;
    reloadNavigationFromServer._inFlight = true;
    try {
      const res = await fetch("/config/navigation", {
        headers: { "X-Requested-With": "fetch" },
      });

      if (!res.ok) throw new Error("Failed to reload navigation");

      const nav = await res.json();
      window.__SCAFFOLD_NAVIGATION__ = nav;

      // Soft-refresh badges; reload page if navigation structure changed.
      if (window.ScaffoldSidebar && typeof window.ScaffoldSidebar.render === "function") {
        window.ScaffoldSidebar.render(nav);
      } else {
        console.warn("[Scaffold] Sidebar renderer not ready; skipping nav refresh");
      }

    } catch (err) {
      console.error("[Scaffold] Nav reload failed", err);
    } finally {
      reloadNavigationFromServer._inFlight = false;
    }
  }

  // Badge counters can change without a navigation.yaml edit, so poll occasionally.
  setInterval(() => {
    if (document.hidden) return;
    reloadNavigationFromServer();
  }, 30000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) reloadNavigationFromServer();
  });
})();
