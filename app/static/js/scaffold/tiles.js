(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  const STORAGE_KEY = "scaffold.workspace.v1";
  const TILE_MIN_W = 320;
  const TILE_MIN_H = 240;

  function flattenNavigation(nav) {
    const byId = new Map();
    const byRoute = new Map(); // pathname -> item
    const trailsById = new Map();
    const trailsByRoute = new Map();
    const leaves = [];

    function walk(items, trail = []) {
      for (const item of items || []) {
        const nextTrail = trail.concat([
          {
            id: item.id,
            label: item.label,
            route: item.route || null,
          },
        ]);
        byId.set(item.id, item);
        trailsById.set(item.id, nextTrail);
        if (item.children && item.children.length) walk(item.children, nextTrail);
        else {
          byRoute.set(item.route, item);
          trailsByRoute.set(item.route, nextTrail);
          leaves.push(item);
        }
      }
    }
    walk(nav.sidebar || []);
    return { byId, byRoute, leaves, trailsById, trailsByRoute };
  }

  function now() {
    return Date.now();
  }

  function defaultRoute(nav, navIndex) {
    const fromConfig = nav?.settings?.default_route;
    if (fromConfig && navIndex.byRoute.has(fromConfig)) return fromConfig;
    return navIndex.leaves[0]?.route || "/dashboard";
  }

  function getMaxPanels(nav) {
    const v = nav?.settings?.max_panels;
    const n = Number(v);
    return Number.isFinite(n) && n >= 1 ? Math.floor(n) : 4;
  }

  function normalizeSizes(sizes) {
    const sum = sizes.reduce((a, b) => a + b, 0) || 1;
    return sizes.map((n) => n / sum);
  }

  function makeLeaf(panelId) {
    return { type: "leaf", leafId: U.uid("leaf"), panelId };
  }

  function makeSplit(dir, children, sizes) {
    const s = sizes && sizes.length === children.length ? sizes : children.map(() => 1 / children.length);
    return { type: "split", splitId: U.uid("split"), dir, children, sizes: normalizeSizes(s) };
  }

  function visitLeaves(node, fn) {
    if (!node) return;
    if (node.type === "leaf") return fn(node);
    for (const child of node.children) visitLeaves(child, fn);
  }

  function listPanelIds(node) {
    const ids = [];
    visitLeaves(node, (leaf) => ids.push(leaf.panelId));
    return ids;
  }

  function leafForPanel(node, panelId) {
    let found = null;
    visitLeaves(node, (leaf) => {
      if (leaf.panelId === panelId) found = leaf;
    });
    return found;
  }

  function findPathToLeaf(node, leafId, path = []) {
    if (!node) return null;
    if (node.type === "leaf") {
      return node.leafId === leafId ? path.concat([{ node, index: -1 }]) : null;
    }
    for (let i = 0; i < node.children.length; i++) {
      const child = node.children[i];
      const res = findPathToLeaf(child, leafId, path.concat([{ node, index: i }]));
      if (res) return res;
    }
    return null;
  }

  function cleanupTree(node) {
    if (!node) return null;
    if (node.type === "leaf") return node;
    node.children = node.children.map(cleanupTree).filter(Boolean);
    if (node.children.length === 1) return node.children[0];
    node.sizes = normalizeSizes(node.sizes.slice(0, node.children.length));
    if (node.sizes.length !== node.children.length) node.sizes = node.children.map(() => 1 / node.children.length);
    return node;
  }

  function removePanelFromTree(node, panelId) {
    if (!node) return null;
    if (node.type === "leaf") return node.panelId === panelId ? null : node;

    const nextChildren = [];
    const nextSizes = [];
    for (let i = 0; i < node.children.length; i++) {
      const child = removePanelFromTree(node.children[i], panelId);
      if (child) {
        nextChildren.push(child);
        nextSizes.push(node.sizes[i] ?? 0);
      }
    }
    node.children = nextChildren;
    node.sizes = normalizeSizes(nextSizes.length ? nextSizes : nextChildren.map(() => 1 / nextChildren.length));
    return cleanupTree(node);
  }

  function toast(msg) {
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(() => el.remove(), 2400);
  }

  function normalizePathname(pathname) {
    if (!pathname) return "/";
    if (!pathname.startsWith("/")) return `/${pathname}`;
    return pathname;
  }

  function splitRoute(route) {
    try {
      const url = new URL(route, window.location.href);
      return { pathname: url.pathname, search: url.search, full: url.pathname + url.search };
    } catch {
      return { pathname: normalizePathname(route.split("?")[0] || "/"), search: "", full: route };
    }
  }

  function panelKeyForPathname(pathname) {
    const p = normalizePathname(pathname);
    const m = p.match(/^\/project\/\d+\/(details|schedule|time|diary|budget|cost-estimate|deviations|issues|logbook)(?:\/|$)/);
    if (m) return `/project/:id/${m[1]}`;
    return p;
  }

  class TilesWorkspace {
    constructor(nav) {
      this.nav = nav;
      this.navIndex = flattenNavigation(nav);
      this.maxPanels = getMaxPanels(nav);
      this.rootEl = null;
      this.breadcrumbEl = null;
      this.sectionEl = null;
      this.summaryEl = null;
      this.dropIndicator = null;
      this.cache = new Map(); // route -> html
      this._scriptInFlight = new Map();
      this.state = { v: 1, tree: null, panels: {}, activePanelId: null, activeLeafId: null };
      this._syncUrlDebounced = U.debounce(() => this.syncUrl(), 120);
      this._syncStorageDebounced = U.debounce(() => this.persistStorage(), 120);
      this._drag = null;
      this._resize = null;
    }

    init(rootEl, breadcrumbEl, sectionEl, summaryEl) {
      this.rootEl = rootEl;
      this.breadcrumbEl = breadcrumbEl;
      this.sectionEl = sectionEl;
      this.summaryEl = summaryEl;
      this.dropIndicator = document.createElement("div");
      this.dropIndicator.className = "tile-drop-indicator";
      document.body.appendChild(this.dropIndicator);

      this.loadInitialState();
      this.render();
      this.installEvents();
      this.installPanelEvents(rootEl);
      this.applyDeepLink();
    }

    installEvents() {
      document.addEventListener("keydown", (e) => this.onKeyDown(e), { passive: false });
      window.addEventListener("popstate", () => this.onPopState());

      U.qs("[data-ws-new-panel]")?.addEventListener("click", () => {
        this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: true, forceNew: true, focus: true });
      });
      U.qs("[data-ws-reset]")?.addEventListener("click", () => this.resetLayout());
    }

    onKeyDown(e) {
      const key = (e.key || "").toLowerCase();
      if (e.ctrlKey && key === "w") {
        e.preventDefault();
        if (this.state.activePanelId) this.closePanel(this.state.activePanelId);
      } else if (e.ctrlKey && key === "tab") {
        e.preventDefault();
        this.cyclePanel(+1);
      }
    }

    cyclePanel(delta) {
      const ids = listPanelIds(this.state.tree);
      if (!ids.length) return;
      const idx = Math.max(0, ids.indexOf(this.state.activePanelId));
      const next = ids[(idx + delta + ids.length) % ids.length];
      this.activatePanel(next, { focus: true });
    }

    getLayoutFromUrl() {
      const url = new URL(window.location.href);
      return url.searchParams.get("layout");
    }

    applyDeepLink() {
      if (this.getLayoutFromUrl()) return;
      const current = splitRoute(window.__SCAFFOLD_CURRENT_PATH__ || window.location.href);
      const pathname = normalizePathname(current.pathname);
      // Always respect the current URL as a deep link (even if not present in YAML).
      // This allows e.g. `/project/123/details` to open in a panel after a full refresh.
      if (pathname && pathname !== "/") {
        this.openRoute(current.full, { newPanel: false, replaceActive: true, focus: true, skipSync: true });
      }
    }

    onPopState() {
      const encoded = this.getLayoutFromUrl();
      if (encoded) {
        try {
          const decoded = U.base64UrlDecodeJson(encoded);
          if (decoded && decoded.v === 1 && decoded.tree && decoded.panels) {
            this.state = this.sanitizeLoadedState(decoded);
            this.render();
            if (this.state.activePanelId) this.activatePanel(this.state.activePanelId);
            return;
          }
        } catch {
          // ignore
        }
      }

      const current = splitRoute(window.location.href);
      this.openRoute(current.full, { replaceActive: true, focus: true });
    }

    sanitizeLoadedState(loaded) {
      const panels = {};
      for (const [panelId, meta] of Object.entries(loaded.panels || {})) {
        if (!meta || typeof meta !== "object") continue;
        const route = typeof meta.route === "string" ? meta.route : null;
        if (!route) continue;
        const title = typeof meta.title === "string" && meta.title ? meta.title : route;
        panels[panelId] = {
          panelId,
          navId: typeof meta.navId === "string" ? meta.navId : null,
          title,
          route,
          key: typeof meta.key === "string" ? meta.key : panelKeyForPathname(splitRoute(route).pathname),
          pinned: !!meta.pinned,
          createdAt: Number(meta.createdAt) || now(),
          accessedAt: Number(meta.accessedAt) || now(),
        };
      }
      let tree = this.sanitizeTree(loaded.tree, new Set(Object.keys(panels)));
      tree = cleanupTree(tree);
      const ids = listPanelIds(tree);
      const active = ids.includes(loaded.activePanelId) ? loaded.activePanelId : ids[0] || null;
      const leaf = active ? leafForPanel(tree, active) : null;
      return { v: 1, tree, panels, activePanelId: active, activeLeafId: leaf?.leafId || null };
    }

    sanitizeTree(node, allowedPanelIds) {
      if (!node) return null;
      if (node.type === "leaf") return allowedPanelIds.has(node.panelId) ? node : null;
      if (node.type === "split" && (node.dir === "row" || node.dir === "col") && Array.isArray(node.children)) {
        const children = node.children.map((c) => this.sanitizeTree(c, allowedPanelIds)).filter(Boolean);
        const sizes = Array.isArray(node.sizes) ? node.sizes.map(Number) : [];
        const split = makeSplit(node.dir, children, sizes);
        if (typeof node.splitId === "string" && node.splitId) split.splitId = node.splitId;
        return split;
      }
      return null;
    }

    loadInitialState() {
      const urlLayout = this.getLayoutFromUrl();
      if (urlLayout) {
        try {
          const decoded = U.base64UrlDecodeJson(urlLayout);
          if (decoded && decoded.v === 1) {
            this.state = this.sanitizeLoadedState(decoded);
            return;
          }
        } catch {
          // fall through
        }
      }

      const saved = U.storageGetJson(STORAGE_KEY, null);
      if (saved && saved.v === 1) {
        this.state = this.sanitizeLoadedState(saved);
        return;
      }

      this.state = { v: 1, tree: null, panels: {}, activePanelId: null, activeLeafId: null };
      this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: false, replaceActive: true, skipSync: true });
      this.persistStorage();
      this.syncUrl();
    }

    resetLayout() {
      this.state = { v: 1, tree: null, panels: {}, activePanelId: null, activeLeafId: null };
      this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: false, replaceActive: true, focus: true });
    }

    persistStorage() {
      U.storageSetJson(STORAGE_KEY, this.state);
    }

    syncUrl() {
      const url = new URL(window.location.href);
      url.searchParams.set("layout", U.base64UrlEncodeJson(this.state));
      history.replaceState(null, "", url);
    }

    requestSync() {
      this._syncStorageDebounced();
      this._syncUrlDebounced();
    }

    findNavByPathname(pathname) {
      const p = normalizePathname(pathname);
      if (this.navIndex.byRoute.has(p)) return this.navIndex.byRoute.get(p);
      if (p.endsWith("/") && this.navIndex.byRoute.has(p.slice(0, -1))) return this.navIndex.byRoute.get(p.slice(0, -1));
      if (!p.endsWith("/") && this.navIndex.byRoute.has(p + "/")) return this.navIndex.byRoute.get(p + "/");
      let best = null;
      let bestLen = -1;
      for (const [route, item] of this.navIndex.byRoute.entries()) {
        const normalizedRoute = normalizePathname(route);
        if (normalizedRoute === "/") continue;
        if (p === normalizedRoute || p.startsWith(`${normalizedRoute}/`)) {
          if (normalizedRoute.length > bestLen) {
            best = item;
            bestLen = normalizedRoute.length;
          }
        }
      }
      if (best) return best;
      return null;
    }

    deriveTitle(pathname) {
      const parts = pathname.split("/").filter(Boolean);
      if (!parts.length) return "Home";
      const last = parts[parts.length - 1];
      return last.replace(/[-_]/g, " ").replace(/\b\w/g, (m) => m.toUpperCase());
    }

    findPanelByRoute(route) {
      for (const meta of Object.values(this.state.panels)) {
        if (meta.route === route) return meta;
      }
      return null;
    }

    findPanelByKey(key) {
      for (const meta of Object.values(this.state.panels)) {
        if (meta.key === key) return meta;
      }
      return null;
    }

    evictOldestUnpinned() {
      const metas = Object.values(this.state.panels);
      const unpinned = metas.filter((m) => !m.pinned);
      if (!unpinned.length) return null;
      unpinned.sort((a, b) => (a.createdAt || 0) - (b.createdAt || 0));
      this.closePanel(unpinned[0].panelId, { skipSync: true });
      return unpinned[0];
    }

    openRoute(route, opts = {}) {
      const parsed = splitRoute(route);
      const item = this.findNavByPathname(parsed.pathname);
      const allowMulti = !!item?.allow_multi_panel;
      const key = panelKeyForPathname(parsed.pathname);
      const existing = !allowMulti ? this.findPanelByKey(key) : null;

      if (existing && !opts.forceNew) {
        existing.route = parsed.full;
        existing.title = item?.label || this.deriveTitle(parsed.pathname);
        existing.navId = item?.id || existing.navId || null;
        this.activatePanel(existing.panelId, { focus: !!opts.focus, skipSync: !!opts.skipSync });
        return;
      }

      const projectedCount = Object.keys(this.state.panels).length + 1;
      if (projectedCount > this.maxPanels) {
        const evicted = this.evictOldestUnpinned();
        if (!evicted) return toast(`Max panels reached (${this.maxPanels}). Unpin/close a panel to open more.`);
      }

      const panelId = U.uid("panel");
      const title = item?.label || this.deriveTitle(parsed.pathname);
      this.state.panels[panelId] = {
        panelId,
        navId: item?.id || null,
        title,
        route: parsed.full,
        key,
        pinned: false,
        createdAt: now(),
        accessedAt: now(),
      };

      if (!this.state.tree) {
        this.state.tree = makeLeaf(panelId);
        this.state.activePanelId = panelId;
        this.state.activeLeafId = this.state.tree.leafId;
      } else if (opts.newPanel) {
        const dir = opts.direction === "col" ? "col" : "row";
        this.splitActiveAndInsert(panelId, dir);
      } else if (opts.replaceActive && this.state.activePanelId) {
        const prev = this.state.activePanelId;
        const leaf = leafForPanel(this.state.tree, prev);
        if (leaf) leaf.panelId = panelId;
        delete this.state.panels[prev];
        this.state.activePanelId = panelId;
        this.state.activeLeafId = leaf?.leafId || null;
      } else {
        this.replaceActiveOrCreate(panelId);
      }

      this.render();
      this.activatePanel(panelId, { focus: !!opts.focus, skipSync: !!opts.skipSync });
      if (!opts.skipSync) this.requestSync();
    }

    replaceActiveOrCreate(panelId) {
      const prev = this.state.activePanelId;
      if (!prev || !this.state.tree) {
        this.state.tree = makeLeaf(panelId);
        this.state.activePanelId = panelId;
        this.state.activeLeafId = this.state.tree.leafId;
        return;
      }
      const leaf = leafForPanel(this.state.tree, prev);
      if (!leaf) return;
      leaf.panelId = panelId;
      delete this.state.panels[prev];
      this.state.activePanelId = panelId;
      this.state.activeLeafId = leaf.leafId;
    }

    splitActiveAndInsert(newPanelId, dir) {
      if (!this.state.tree || !this.state.activeLeafId) {
        this.state.tree = makeLeaf(newPanelId);
        this.state.activePanelId = newPanelId;
        this.state.activeLeafId = this.state.tree.leafId;
        return;
      }
      const path = findPathToLeaf(this.state.tree, this.state.activeLeafId);
      if (!path) return;
      const leafNode = path[path.length - 1].node;
      if (!leafNode || leafNode.type !== "leaf") return;

      if (path.length === 1) {
        const oldLeaf = leafNode;
        const newLeaf = makeLeaf(newPanelId);
        this.state.tree = makeSplit(dir, [oldLeaf, newLeaf], [0.5, 0.5]);
        this.state.activeLeafId = newLeaf.leafId;
        this.state.activePanelId = newPanelId;
        return;
      }

      const parentEntry = path[path.length - 2];
      const parent = parentEntry.node;
      const idx = parentEntry.index;
      if (!parent || parent.type !== "split") return;

      if (parent.dir === dir) {
        const newLeaf = makeLeaf(newPanelId);
        parent.children.splice(idx + 1, 0, newLeaf);
        parent.sizes.splice(idx + 1, 0, parent.sizes[idx] ?? 1 / parent.children.length);
        parent.sizes = normalizeSizes(parent.sizes);
        this.state.tree = cleanupTree(this.state.tree);
        this.state.activeLeafId = newLeaf.leafId;
        this.state.activePanelId = newPanelId;
      } else {
        const oldLeaf = parent.children[idx];
        const newLeaf = makeLeaf(newPanelId);
        parent.children[idx] = makeSplit(dir, [oldLeaf, newLeaf], [0.5, 0.5]);
        this.state.tree = cleanupTree(this.state.tree);
        this.state.activeLeafId = newLeaf.leafId;
        this.state.activePanelId = newPanelId;
      }
    }

    closePanel(panelId, opts = {}) {
      if (!this.state.panels[panelId]) return;
      delete this.state.panels[panelId];
      this.state.tree = removePanelFromTree(this.state.tree, panelId);

      const ids = listPanelIds(this.state.tree);
      if (!ids.length) {
        this.state.activePanelId = null;
        this.state.activeLeafId = null;
        this.render();
        if (!opts.skipSync) this.requestSync();
        return;
      }

      if (this.state.activePanelId === panelId || !ids.includes(this.state.activePanelId)) {
        this.state.activePanelId = ids[0];
      }
      this.render();
      if (this.state.activePanelId) this.activatePanel(this.state.activePanelId, { skipSync: !!opts.skipSync });
      if (!opts.skipSync) this.requestSync();
    }

    togglePin(panelId) {
      const meta = this.state.panels[panelId];
      if (!meta) return;
      meta.pinned = !meta.pinned;
      this.render();
      this.requestSync();
    }

    splitFromPanel(panelId, dir) {
      const prevActive = this.state.activePanelId;
      this.activatePanel(panelId, { skipSync: true });
      this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: true, direction: dir, forceNew: true, focus: true });
      if (prevActive && prevActive !== panelId) this.activatePanel(prevActive, { skipSync: true });
      this.requestSync();
    }

    activatePanel(panelId, opts = {}) {
      const prevActive = this.state.activePanelId;
      const meta = this.state.panels[panelId];
      if (!meta) return;
      this.state.activePanelId = panelId;
      meta.accessedAt = now();
      const leaf = leafForPanel(this.state.tree, panelId);
      this.state.activeLeafId = leaf?.leafId || null;
      this.updateBreadcrumb();
      this.renderActiveState();
      if (!opts.skipSync) this.requestSync();
      // Only (re)load panel HTML when needed; reloading on every click breaks form inputs/buttons.
      if (opts.forceReload) {
        this.loadPanelContent(panelId, { force: true });
      } else if (!this.isPanelContentCurrent(panelId)) {
        this.loadPanelContent(panelId);
      } else if (prevActive !== panelId) {
        // Panel became active but already has correct content; do nothing.
      }

      window.dispatchEvent(new CustomEvent("scaffold:routeChanged", { detail: { route: meta.route, navId: meta.navId } }));

      if (opts.focus) {
        requestAnimationFrame(() => {
          const host = this.rootEl ? U.qs(`[data-panel-id="${panelId}"] .tile-header`, this.rootEl) : null;
          host?.focus();
        });
      }
    }

    isPanelContentCurrent(panelId) {
      if (!this.rootEl) return false;
      const meta = this.state.panels[panelId];
      if (!meta) return false;
      const host = U.qs(`[data-panel-id="${panelId}"]`, this.rootEl);
      const body = host?.querySelector?.("[data-panel-body]");
      if (!body) return false;
      const loadedRoute = body.dataset.route || "";
      if (loadedRoute !== meta.route) return false;
      const html = (body.innerHTML || "").trim();
      return html.length > 0;
    }

    routeHintForSection(sectionId) {
      const hints = {
        projects: "Hantera planering, ekonomi och produktion utan att lämna workspace-läget.",
        time: "Fortsätt i tidflödet för registrering, uppföljning och resurskontroll.",
        dashboards: "Växla till visualiseringar när du behöver överblick eller demo-ready storytelling.",
        manage_clients: "Arbeta vidare med klientrelationer, rapporter och kommersiell uppföljning.",
        invoices: "Följ fakturaflödet från inkommande granskning till utgående leverans.",
        human_resources: "Fortsätt med personalflöden, onboarding och HR-uppföljning.",
        config: "Justera system, roller och settings från samma kontrollcenter.",
        home: "Starta i command center och gå vidare till rätt operativa modul.",
      };
      return hints[sectionId] || "Fortsätt i den aktiva panelen eller öppna en ny vy för nästa steg.";
    }

    trailForMeta(meta) {
      if (!meta) return [];
      if (meta.navId && this.navIndex.trailsById.has(meta.navId)) {
        return this.navIndex.trailsById.get(meta.navId) || [];
      }
      const item = this.findNavByPathname(splitRoute(meta.route).pathname);
      if (item?.id && this.navIndex.trailsById.has(item.id)) {
        return this.navIndex.trailsById.get(item.id) || [];
      }
      return [];
    }

    updateBreadcrumb() {
      if (!this.breadcrumbEl && !this.sectionEl && !this.summaryEl) return;
      const meta = this.state.activePanelId ? this.state.panels[this.state.activePanelId] : null;
      if (!meta) {
        if (this.sectionEl) this.sectionEl.textContent = "Workspace Overview";
        if (this.breadcrumbEl) this.breadcrumbEl.textContent = "Välj en operativ yta";
        if (this.summaryEl) {
          this.summaryEl.textContent = "Öppna Projekt, Dashboards eller Settings för att fortsätta i rätt arbetsflöde.";
        }
        return;
      }

      const trail = this.trailForMeta(meta);
      const section = trail[0] || null;
      const labels = trail.map((entry) => entry.label).filter(Boolean);
      const breadcrumb = labels.length ? `${labels.join(" / ")} / ${meta.title}` : meta.title;

      if (this.sectionEl) {
        this.sectionEl.textContent = section?.label || "Aktiv panel";
      }
      if (this.breadcrumbEl) {
        this.breadcrumbEl.textContent = breadcrumb;
      }
      if (this.summaryEl) {
        this.summaryEl.textContent = this.routeHintForSection(section?.id);
      }
    }

    renderActiveState() {
      if (!this.rootEl) return;
      U.qsa("[data-panel-id]", this.rootEl).forEach((el) => {
        const active = el.dataset.panelId === this.state.activePanelId;
        el.dataset.active = active ? "true" : "false";
        const header = el.querySelector(".tile-header");
        if (header) header.setAttribute("aria-selected", active ? "true" : "false");
      });
    }

    async loadPanelContent(panelId, opts = {}) {
      if (!this.rootEl) return;
      const meta = this.state.panels[panelId];
      if (!meta) return;
      const host = U.qs(`[data-panel-id="${panelId}"]`, this.rootEl);
      if (!host) return;
      const body = host.querySelector("[data-panel-body]");
      if (!body) return;

      const url = meta.route;
      body.dataset.route = "";
      body.innerHTML = `<div class="tile-loading" role="status" aria-live="polite">Loading…</div>`;

      if (!opts.force && this.cache.has(url)) {
        body.innerHTML = this.cache.get(url);
        this.afterFragmentLoaded(panelId, meta.route, body);
        return;
      }
      if (opts.force) this.cache.delete(url);

      try {
        const res = await fetch(url, {
          headers: { "X-Scaffold-Fragment": "1", "X-Requested-With": "fetch", Accept: "text/html" },
          credentials: "same-origin",
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const html = await res.text();
        this.cache.set(url, html);
        body.innerHTML = html;
        this.afterFragmentLoaded(panelId, meta.route, body);
      } catch (err) {
        body.innerHTML = `
          <div class="tile-error" role="alert">
            <div><strong>Failed to load</strong> ${meta.title}</div>
            <div style="margin-top:8px; opacity:.85">${String(err)}</div>
            <div style="margin-top:10px">
              <button class="ws-btn" type="button" data-retry>Retry</button>
            </div>
          </div>
        `;
        body.querySelector("[data-retry]")?.addEventListener("click", () => this.loadPanelContent(panelId), { once: true });
      }
    }

    reloadActive() {
      if (!this.state.activePanelId) return;
      this.loadPanelContent(this.state.activePanelId, { force: true });
    }

    afterFragmentLoaded(panelId, route, bodyEl) {
      bodyEl.dataset.route = route || "";
      const links = Array.from(bodyEl.querySelectorAll('link[rel="stylesheet"][href]'));
      for (const link of links) {
        const href = link.getAttribute("href");
        if (!href) continue;
        const abs = new URL(href, window.location.href).href;
        const already = Array.from(document.head.querySelectorAll('link[rel="stylesheet"][href]')).some(
          (l) => new URL(l.getAttribute("href"), window.location.href).href === abs,
        );
        if (!already) {
          const n = document.createElement("link");
          n.rel = "stylesheet";
          n.href = href;
          document.head.appendChild(n);
        }
        link.remove();
      }

      // Remove executable scripts from fragment HTML; keep JSON context blobs for page initializers.
      bodyEl.querySelectorAll("script").forEach((s) => {
        const type = (s.getAttribute("type") || "").trim().toLowerCase();
        const isJson = type === "application/json";
        if (!isJson) s.remove();
      });

      // Bridge for legacy page scripts that still read from window.* globals.
      // Only used for pages we haven't refactored to event-based init yet.
      const ganttCtxEl = bodyEl.querySelector('script[type="application/json"][data-scaffold-context="gantt"]');
      if (ganttCtxEl) {
        try {
          window.GANTT_DATA = JSON.parse(ganttCtxEl.textContent || "{}");
        } catch {
          window.GANTT_DATA = window.GANTT_DATA || {};
        }
        const ganttVersion = ganttCtxEl.dataset.ganttVersion || "legacy";
        if (ganttVersion === "new") {
          this.loadDynamicModule("/static/js/gantt/gantt_new.js", `gantt_${panelId}`).catch(() => toast("Failed to load gantt_new.js"));
        } else {
          this.loadDynamicScript("/static/js/gantt.js", `gantt_${panelId}`).catch(() => toast("Failed to load gantt.js"));
        }
      }

      // Clients page uses fragment-safe initializer from a dedicated script.
      if (bodyEl.querySelector(".client-table")) {
        this.loadDynamicScript("/static/js/clients.js", `clients_${panelId}`).catch(() => {
          toast("Failed to load clients.js");
        });
      }
      if (bodyEl.querySelector(".companies-table")) {
        this.loadDynamicScript("/static/js/companies.js", `companies_${panelId}`).catch(() => {
          toast("Failed to load companies.js");
        });
      }

      window.dispatchEvent(new CustomEvent("scaffold:fragmentLoaded", { detail: { panelId, route, root: bodyEl } }));
    }

    loadDynamicScript(urlBase, cacheKey) {
      const key = `${urlBase}|${cacheKey}`;
      if (this._scriptInFlight.has(key)) return this._scriptInFlight.get(key);

      const p = new Promise((resolve, reject) => {
        const sep = urlBase.includes("?") ? "&" : "?";
        const src = `${urlBase}${sep}scaffold=${encodeURIComponent(cacheKey)}&_=${Date.now()}`;
        const s = document.createElement("script");
        s.src = src;
        s.async = true;
        s.onload = () => resolve(true);
        s.onerror = () => reject(new Error(`Failed to load ${urlBase}`));
        document.head.appendChild(s);
      }).finally(() => {
        this._scriptInFlight.delete(key);
      });

      this._scriptInFlight.set(key, p);
      return p;
    }

    loadDynamicModule(urlBase, cacheKey) {
      const key = `module:${urlBase}|${cacheKey}`;
      if (this._scriptInFlight.has(key)) return this._scriptInFlight.get(key);

      const sep = urlBase.includes("?") ? "&" : "?";
      const src = `${urlBase}${sep}scaffold=${encodeURIComponent(cacheKey)}&_=${Date.now()}`;
      const p = import(src)
        .then(() => true)
        .catch((err) => {
          throw err;
        })
        .finally(() => {
          this._scriptInFlight.delete(key);
        });

      this._scriptInFlight.set(key, p);
      return p;
    }

    render() {
      if (!this.rootEl) return;
      this.rootEl.innerHTML = "";
      if (!this.state.tree) return;
      this.rootEl.appendChild(this.renderNode(this.state.tree));
      this.renderActiveState();
    }

    renderNode(node) {
      return node.type === "leaf" ? this.renderLeaf(node) : this.renderSplit(node);
    }

    renderSplit(node) {
      const el = document.createElement("div");
      el.className = "tile-split";
      el.dataset.dir = node.dir;
      el.dataset.splitId = node.splitId;

      node.children.forEach((child, i) => {
        const pane = document.createElement("div");
        pane.className = "tile-pane";
        pane.style.flexBasis = `${(node.sizes[i] || 1 / node.children.length) * 100}%`;
        pane.appendChild(this.renderNode(child));
        el.appendChild(pane);

        if (i < node.children.length - 1) {
          const splitter = document.createElement("div");
          splitter.className = "tile-splitter";
          splitter.dataset.splitIndex = String(i);
          splitter.dataset.dir = node.dir;
          el.appendChild(splitter);
        }
      });

      requestAnimationFrame(() => this.layoutSplitters(el));
      return el;
    }

    layoutSplitters(splitEl) {
      const dir = splitEl.dataset.dir;
      const panes = Array.from(splitEl.querySelectorAll(":scope > .tile-pane"));
      const splitters = Array.from(splitEl.querySelectorAll(":scope > .tile-splitter"));
      if (panes.length < 2) return;
      const gapPx = parseFloat(getComputedStyle(splitEl).gap || "0") || 0;
      for (let i = 0; i < splitters.length; i++) {
        const pane = panes[i];
        const sp = splitters[i];
        if (dir === "row") {
          const x = pane.offsetLeft + pane.offsetWidth + gapPx / 2;
          sp.style.left = `${x}px`;
          sp.style.top = "0";
          sp.style.bottom = "0";
        } else {
          const y = pane.offsetTop + pane.offsetHeight + gapPx / 2;
          sp.style.top = `${y}px`;
          sp.style.left = "0";
          sp.style.right = "0";
        }
      }
    }

    renderLeaf(leaf) {
      const meta = this.state.panels[leaf.panelId];
      const panel = document.createElement("section");
      panel.className = "tile-panel";
      panel.dataset.panelId = leaf.panelId;
      panel.dataset.leafId = leaf.leafId;

      const header = document.createElement("header");
      header.className = "tile-header";
      header.tabIndex = 0;
      header.dataset.dragHandle = "1";
      header.setAttribute("role", "tab");
      header.setAttribute("aria-selected", leaf.panelId === this.state.activePanelId ? "true" : "false");

      const title = document.createElement("div");
      title.className = "tile-title";
      title.innerHTML = `<span class="tile-title-text"></span><span class="tile-title-pill" hidden>PINNED</span>`;
      title.querySelector(".tile-title-text").textContent = meta?.title || "Panel";
      if (meta?.pinned) title.querySelector(".tile-title-pill").hidden = false;

      const actions = document.createElement("div");
      actions.className = "tile-actions";
      actions.innerHTML = `
        <button class="tile-btn" type="button" data-act="pin" title="Pin">📌</button>
        <button class="tile-btn" type="button" data-act="split-right" title="Split right">➡</button>
        <button class="tile-btn" type="button" data-act="split-down" title="Split down">⬇</button>
        <button class="tile-btn" type="button" data-act="close" title="Close">✖</button>
      `;

      header.appendChild(title);
      header.appendChild(actions);

      const body = document.createElement("div");
      body.className = "tile-body";
      body.dataset.panelBody = "1";

      panel.appendChild(header);
      panel.appendChild(body);
      return panel;
    }

    installPanelEvents(root) {
      root.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-act]");
        const panelEl = e.target.closest("[data-panel-id]");
        if (!panelEl) return;
        const panelId = panelEl.dataset.panelId;

        if (!btn) {
          if (panelId !== this.state.activePanelId) this.activatePanel(panelId);
          return;
        }
        const act = btn.dataset.act;
        if (act === "close") this.closePanel(panelId);
        if (act === "pin") this.togglePin(panelId);
        if (act === "split-right") this.splitFromPanel(panelId, "row");
        if (act === "split-down") this.splitFromPanel(panelId, "col");
      });

      // Link interception inside panels (SPA-style navigation)
      root.addEventListener("click", (e) => {
        const a = e.target.closest("a[href]");
        if (!a) return;
        if (a.target && a.target !== "_self") return;
        if (a.hasAttribute("download")) return;
        const href = a.getAttribute("href");
        if (!href) return;
        if (!U.isSameOriginUrl(href)) return;
        const url = new URL(href, window.location.href);
        if (url.origin !== window.location.origin) return;
        if (url.pathname === window.location.pathname && url.search === window.location.search && url.hash) return;

        e.preventDefault();
        const ctrl = e.ctrlKey || e.metaKey;
        window.ScaffoldNav?.go(url.pathname + url.search, { newPanel: ctrl, replaceActive: !ctrl, focus: true });
      });

      root.addEventListener("pointerdown", (e) => {
        const splitter = e.target.closest(".tile-splitter");
        if (splitter) return this.startResize(e, splitter);
        const header = e.target.closest("[data-drag-handle]");
        if (header && !e.target.closest("button")) this.startDrag(e, header);
      });
    }

    startResize(e, splitter) {
      const splitEl = splitter.closest(".tile-split");
      if (!splitEl) return;
      e.preventDefault();
      splitter.dataset.active = "true";

      const dir = splitEl.dataset.dir;
      const idx = Number(splitter.dataset.splitIndex);
      const panes = Array.from(splitEl.querySelectorAll(":scope > .tile-pane"));
      const rect = splitEl.getBoundingClientRect();

      this._resize = {
        splitter,
        dir,
        splitId: splitEl.dataset.splitId,
        idx,
        startX: e.clientX,
        startY: e.clientY,
        rect,
        startSizes: panes.map((p) => (dir === "row" ? p.getBoundingClientRect().width : p.getBoundingClientRect().height)),
      };

      splitter.setPointerCapture(e.pointerId);
      splitter.addEventListener("pointermove", this._onResizeMove);
      splitter.addEventListener("pointerup", this._onResizeUp, { once: true });
    }

    _onResizeMove = (e) => {
      const r = this._resize;
      if (!r) return;
      const delta = r.dir === "row" ? e.clientX - r.startX : e.clientY - r.startY;
      const total = r.dir === "row" ? r.rect.width : r.rect.height;

      const a0 = r.startSizes[r.idx];
      const b0 = r.startSizes[r.idx + 1];
      let a = a0 + delta;
      let b = b0 - delta;

      if (r.dir === "row") {
        if (a < TILE_MIN_W) { b -= TILE_MIN_W - a; a = TILE_MIN_W; }
        if (b < TILE_MIN_W) { a -= TILE_MIN_W - b; b = TILE_MIN_W; }
      } else {
        if (a < TILE_MIN_H) { b -= TILE_MIN_H - a; a = TILE_MIN_H; }
        if (b < TILE_MIN_H) { a -= TILE_MIN_H - b; b = TILE_MIN_H; }
      }

      const aPct = U.clamp(a / total, 0.05, 0.95);
      const bPct = U.clamp(b / total, 0.05, 0.95);
      this.applyResizeToState(r.splitId, r.idx, aPct, bPct);
      this.render();
    };

    _onResizeUp = (e) => {
      const r = this._resize;
      if (!r) return;
      r.splitter.dataset.active = "false";
      r.splitter.releasePointerCapture(e.pointerId);
      r.splitter.removeEventListener("pointermove", this._onResizeMove);
      this._resize = null;
      this.requestSync();
    };

    applyResizeToState(splitId, idx, aPct, bPct) {
      const splitNode = this.findSplitNodeById(splitId);
      if (!splitNode) return;
      const sizes = splitNode.sizes.slice();
      const restSum = sizes.reduce((acc, s, i) => acc + (i === idx || i === idx + 1 ? 0 : s), 0);
      const remaining = Math.max(0.01, 1 - restSum);
      const sumPair = aPct + bPct;
      sizes[idx] = (aPct / sumPair) * remaining;
      sizes[idx + 1] = (bPct / sumPair) * remaining;
      splitNode.sizes = normalizeSizes(sizes);
      this.state.tree = cleanupTree(this.state.tree);
    }

    findSplitNodeById(splitId) {
      if (!splitId) return null;
      let found = null;
      (function walk(node) {
        if (!node || found) return;
        if (node.type === "split") {
          if (node.splitId === splitId) found = node;
          node.children.forEach(walk);
        }
      })(this.state.tree);
      return found;
    }

    startDrag(e, headerEl) {
      const panelEl = headerEl.closest("[data-panel-id]");
      if (!panelEl) return;
      const leafId = panelEl.dataset.leafId;
      const path = findPathToLeaf(this.state.tree, leafId);
      if (!path || path.length < 2) return;
      const parentEntry = path[path.length - 2];
      const parent = parentEntry.node;
      if (!parent || parent.type !== "split") return;

      e.preventDefault();
      headerEl.setPointerCapture(e.pointerId);
      this._drag = {
        pointerId: e.pointerId,
        headerEl,
        panelEl,
        parent,
        startIndex: parentEntry.index,
        currentIndex: parentEntry.index,
      };

      headerEl.addEventListener("pointermove", this._onDragMove);
      headerEl.addEventListener("pointerup", this._onDragUp, { once: true });
    }

    _onDragMove = (e) => {
      const d = this._drag;
      if (!d) return;
      const parentSplitEl = d.panelEl.closest(".tile-split");
      if (!parentSplitEl) return;
      const panes = Array.from(parentSplitEl.querySelectorAll(":scope > .tile-pane"));
      const rects = panes.map((p) => p.getBoundingClientRect());
      const isRow = parentSplitEl.dataset.dir === "row";
      const pos = isRow ? e.clientX : e.clientY;

      let insertAt = rects.length - 1;
      for (let i = 0; i < rects.length; i++) {
        const mid = isRow ? (rects[i].left + rects[i].right) / 2 : (rects[i].top + rects[i].bottom) / 2;
        if (pos < mid) { insertAt = i; break; }
      }
      d.currentIndex = insertAt;
      this.showDropIndicator(rects, insertAt, isRow);
    };

    showDropIndicator(rects, insertAt, isRow) {
      const r = rects[Math.min(insertAt, rects.length - 1)];
      const el = this.dropIndicator;
      el.dataset.on = "true";
      if (isRow) {
        el.style.left = `${Math.round(r.left - 6)}px`;
        el.style.top = `${Math.round(r.top + 6)}px`;
        el.style.width = "12px";
        el.style.height = `${Math.round(r.height - 12)}px`;
      } else {
        el.style.left = `${Math.round(r.left + 6)}px`;
        el.style.top = `${Math.round(r.top - 6)}px`;
        el.style.width = `${Math.round(r.width - 12)}px`;
        el.style.height = "12px";
      }
    }

    _onDragUp = (e) => {
      const d = this._drag;
      if (!d) return;
      d.headerEl.releasePointerCapture(d.pointerId);
      d.headerEl.removeEventListener("pointermove", this._onDragMove);
      this.dropIndicator.dataset.on = "false";

      const from = d.startIndex;
      let to = d.currentIndex;
      if (to > from) to -= 1;

      if (to !== from && d.parent && d.parent.type === "split") {
        const movedChild = d.parent.children.splice(from, 1)[0];
        const movedSize = d.parent.sizes.splice(from, 1)[0];
        d.parent.children.splice(to, 0, movedChild);
        d.parent.sizes.splice(to, 0, movedSize);
        d.parent.sizes = normalizeSizes(d.parent.sizes);
        this.state.tree = cleanupTree(this.state.tree);
        this.render();
        this.requestSync();
      }
      this._drag = null;
    };
  }

  const Tiles = {
    workspace: null,
    init(nav) {
      const root = U.qs("[data-tiles-root]");
      const breadcrumb = U.qs("[data-ws-breadcrumb]");
      const section = U.qs("[data-ws-section]");
      const summary = U.qs("[data-ws-summary]");
      if (!root) return;
      this.workspace = new TilesWorkspace(nav);
      this.workspace.init(root, breadcrumb, section, summary);
    },
    openRoute(route, opts) {
      this.workspace?.openRoute(route, opts);
    },
  };

  function pushRoute(route) {
    const current = new URL(window.location.href);
    const parsed = splitRoute(route);
    current.pathname = parsed.pathname;
    current.search = parsed.search;
    const existingLayout = new URL(window.location.href).searchParams.get("layout");
    if (existingLayout) current.searchParams.set("layout", existingLayout);
    history.pushState(null, "", current);
    window.__SCAFFOLD_CURRENT_PATH__ = current.pathname + current.search;
  }

  window.ScaffoldTiles = Tiles;
  window.ScaffoldNav = {
    go(route, opts = {}) {
      pushRoute(route);
      Tiles.openRoute(route, opts);
    },
    refresh() {
      Tiles.workspace?.reloadActive?.();
    },
  };

  document.addEventListener("DOMContentLoaded", () => {
    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (nav) Tiles.init(nav);
  });
})();
