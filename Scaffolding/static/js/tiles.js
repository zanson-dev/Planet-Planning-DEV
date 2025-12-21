(() => {
  "use strict";

  const U = window.ScaffoldUtils;
  const STORAGE_KEY = "scaffold.workspace.v1";
  const TILE_MIN_W = 320;
  const TILE_MIN_H = 240;

  function flattenNavigation(nav) {
    const byId = new Map();
    const byRoute = new Map();
    const leaves = [];

    function walk(items) {
      for (const item of items || []) {
        byId.set(item.id, item);
        if (item.children && item.children.length) walk(item.children);
        else {
          byRoute.set(item.route, item);
          leaves.push(item);
        }
      }
    }
    walk(nav.sidebar || []);
    return { byId, byRoute, leaves };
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
    if (node.sizes.length !== node.children.length) {
      node.sizes = node.children.map(() => 1 / node.children.length);
    }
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

  class TilesWorkspace {
    constructor(nav) {
      this.nav = nav;
      this.navIndex = flattenNavigation(nav);
      this.maxPanels = getMaxPanels(nav);
      this.rootEl = null;
      this.breadcrumbEl = null;
      this.dropIndicator = null;
      this.cache = new Map();
      this.state = { v: 1, tree: null, panels: {}, activePanelId: null, activeLeafId: null };
      this._syncUrlDebounced = U.debounce(() => this.syncUrl(), 120);
      this._syncStorageDebounced = U.debounce(() => this.persistStorage(), 120);
      this._drag = null;
      this._resize = null;
    }

    init(rootEl, breadcrumbEl) {
      this.rootEl = rootEl;
      this.breadcrumbEl = breadcrumbEl;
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
        this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: true, forceNew: true });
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
      this.activatePanel(next);
    }

    getLayoutFromUrl() {
      const url = new URL(window.location.href);
      return url.searchParams.get("layout");
    }

    applyDeepLink() {
      if (this.getLayoutFromUrl()) return;
      const path = window.__SCAFFOLD_CURRENT_PATH__ || window.location.pathname;
      const item = this.navIndex.byRoute.get(path);
      if (item) this.openRoute(item.route, { newPanel: false, replaceActive: true, focus: true });
    }

    onPopState() {
      const encoded = this.getLayoutFromUrl();
      if (!encoded) return;
      try {
        const decoded = U.base64UrlDecodeJson(encoded);
        if (decoded && decoded.v === 1 && decoded.tree && decoded.panels) {
          this.state = this.sanitizeLoadedState(decoded);
          this.render();
        }
      } catch {
        // ignore
      }
    }

    sanitizeLoadedState(loaded) {
      const panels = {};
      for (const [panelId, meta] of Object.entries(loaded.panels || {})) {
        if (!meta || typeof meta !== "object") continue;
        const item = this.navIndex.byId.get(meta.itemId);
        if (!item || item.children) continue;
        panels[panelId] = {
          panelId,
          itemId: item.id,
          title: item.label,
          route: item.route,
          fragment: item.fragment,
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
      this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: false, replaceActive: true });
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

    openRoute(route, opts = {}) {
      const item = this.navIndex.byRoute.get(route);
      if (!item) return toast(`Unknown route: ${route}`);
      this.openItem(item, opts);
    }

    findPanelByItemId(itemId) {
      for (const meta of Object.values(this.state.panels)) {
        if (meta.itemId === itemId) return meta;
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

    openItem(item, opts = {}) {
      const allowMulti = !!item.allow_multi_panel;
      const existing = !allowMulti ? this.findPanelByItemId(item.id) : null;
      if (existing && !opts.forceNew) {
        this.activatePanel(existing.panelId, { focus: !!opts.focus, skipSync: !!opts.skipSync });
        return;
      }

      const projectedCount = Object.keys(this.state.panels).length + 1;
      if (projectedCount > this.maxPanels) {
        const evicted = this.evictOldestUnpinned();
        if (!evicted) return toast(`Max panels reached (${this.maxPanels}). Unpin/close a panel to open more.`);
      }

      const panelId = U.uid("panel");
      this.state.panels[panelId] = {
        panelId,
        itemId: item.id,
        title: item.label,
        route: item.route,
        fragment: item.fragment,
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
      this.activatePanel(panelId);
      this.openRoute(defaultRoute(this.nav, this.navIndex), { newPanel: true, direction: dir, forceNew: true });
      if (prevActive && prevActive !== panelId) this.activatePanel(prevActive);
    }

    activatePanel(panelId, opts = {}) {
      const meta = this.state.panels[panelId];
      if (!meta) return;
      this.state.activePanelId = panelId;
      meta.accessedAt = now();
      const leaf = leafForPanel(this.state.tree, panelId);
      this.state.activeLeafId = leaf?.leafId || null;
      this.updateBreadcrumb();
      this.renderActiveState();
      if (!opts.skipSync) this.requestSync();
      this.loadPanelContent(panelId);
      if (opts.focus) {
        requestAnimationFrame(() => {
          const host = this.rootEl ? U.qs(`[data-panel-id="${panelId}"] .tile-header`, this.rootEl) : null;
          host?.focus();
        });
      }
    }

    updateBreadcrumb() {
      if (!this.breadcrumbEl) return;
      const meta = this.state.activePanelId ? this.state.panels[this.state.activePanelId] : null;
      this.breadcrumbEl.textContent = meta ? meta.title : "";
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

    async loadPanelContent(panelId) {
      if (!this.rootEl) return;
      const meta = this.state.panels[panelId];
      if (!meta) return;
      const host = U.qs(`[data-panel-id="${panelId}"]`, this.rootEl);
      if (!host) return;
      const body = host.querySelector("[data-panel-body]");
      if (!body) return;

      const url = `/fragment/${encodeURIComponent(meta.fragment)}`;
      body.innerHTML = `<div class="tile-loading" role="status" aria-live="polite">Loading…</div>`;
      if (this.cache.has(url)) {
        body.innerHTML = this.cache.get(url);
        return;
      }
      try {
        const res = await fetch(url, { headers: { "X-Requested-With": "fetch" } });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const html = await res.text();
        this.cache.set(url, html);
        body.innerHTML = html;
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

        if (!btn) return this.activatePanel(panelId);
        const act = btn.dataset.act;
        if (act === "close") this.closePanel(panelId);
        if (act === "pin") this.togglePin(panelId);
        if (act === "split-right") this.splitFromPanel(panelId, "row");
        if (act === "split-down") this.splitFromPanel(panelId, "col");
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
        splitEl,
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
      this.applyResizeToState(splitEl, r.idx, aPct, bPct);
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

    applyResizeToState(splitEl, idx, aPct, bPct) {
      const splitNode = this.findSplitNodeById(splitEl.dataset.splitId);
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
      if (!root) return;
      this.workspace = new TilesWorkspace(nav);
      this.workspace.init(root, breadcrumb);
    },
    openRoute(route, opts) {
      this.workspace?.openRoute(route, opts);
    },
  };

  window.ScaffoldTiles = Tiles;

  document.addEventListener("DOMContentLoaded", () => {
    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (nav) Tiles.init(nav);
  });
})();
