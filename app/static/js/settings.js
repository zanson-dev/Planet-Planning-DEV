(() => {
  "use strict";

  const API_URL = "/api/settings";

  const state = {
    settings: {},
    pending: {},
    saveTimer: null,
    navDefaults: null,
  };

  const boundRoots = new WeakSet();

  function qs(sel, root = document) {
    return root.querySelector(sel);
  }

  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function qsa(sel, root = document) {
    return Array.from(root.querySelectorAll(sel));
  }

  function statusEl() {
    return qs("[data-settings-status]");
  }

  function setStatus(kind, msg) {
    const el = statusEl();
    if (!el) return;
    el.dataset.state = kind || "";
    el.textContent = msg || "";
  }

  function setSaveEnabled(enabled) {
    const btn = qs('[data-action="save-now"]');
    if (!btn) return;
    btn.disabled = !enabled;
  }

  function setCurrent(root, key, value) {
    if (!root) return;
    const el = qs(`[data-current="${CSS.escape(String(key))}"]`, root);
    if (!el) return;
    el.textContent = value || "";
  }

  function normalizeHex(s) {
    if (typeof s !== "string") return null;
    const v = s.trim();
    if (!v) return null;
    if (!v.startsWith("#")) return null;
    if (v.length === 4) {
      const r = v[1],
        g = v[2],
        b = v[3];
      if (!/[0-9a-fA-F]/.test(r + g + b)) return null;
      return `#${r}${r}${g}${g}${b}${b}`.toLowerCase();
    }
    if (v.length === 7) {
      if (!/^#[0-9a-fA-F]{6}$/.test(v)) return null;
      return v.toLowerCase();
    }
    return null;
  }

  function hexToRgb(hex) {
    const h = normalizeHex(hex);
    if (!h) return null;
    const n = parseInt(h.slice(1), 16);
    return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
  }

  function rgbToHex({ r, g, b }) {
    const clamp = (x) => Math.max(0, Math.min(255, Math.round(x)));
    const h = (x) => clamp(x).toString(16).padStart(2, "0");
    return `#${h(r)}${h(g)}${h(b)}`;
  }

  function mixHex(hex, mixWithHex, t) {
    const a = hexToRgb(hex);
    const b = hexToRgb(mixWithHex);
    if (!a || !b) return null;
    const k = Math.max(0, Math.min(1, Number(t)));
    return rgbToHex({
      r: a.r + (b.r - a.r) * k,
      g: a.g + (b.g - a.g) * k,
      b: a.b + (b.b - a.b) * k,
    });
  }

  function setVar(name, value) {
    const root = document.documentElement;
    if (!value) root.style.removeProperty(name);
    else root.style.setProperty(name, value);
  }

  function applyThemePreset(theme) {
    const t = (theme || "").toLowerCase();
    const root = document.documentElement;
    root.dataset.theme = t || "";

    if (t === "dark") {
      setVar("--bg", "#122548");
      setVar("--bg-header", "#0a1427");
      setVar("--bg-alt", "#19335f");
      setVar("--bg-hover", "#27467f");
      setVar("--bg-modal", "#0a1a3a");
      return;
    }

    // "darker" (default) or unset -> let CSS defaults win.
    setVar("--bg", null);
    setVar("--bg-header", null);
    setVar("--bg-alt", null);
    setVar("--bg-hover", null);
    setVar("--bg-modal", null);
  }

  function applyAccent(accent) {
    const hex = normalizeHex(accent);
    if (!hex) {
      setVar("--accent", null);
      setVar("--accent-soft", null);
      setVar("--sb-accent", null);
      setVar("--sb-accent-2", null);
      return;
    }
    setVar("--accent", hex);
    const soft = mixHex(hex, "#000000", 0.12) || hex;
    setVar("--accent-soft", soft);
    setVar("--sb-accent", hex);
    const sb2 = hexToRgb(hex);
    if (sb2) setVar("--sb-accent-2", `rgba(${sb2.r}, ${sb2.g}, ${sb2.b}, 0.16)`);
  }

  function applyFont(fontFamily, fontSizePx) {
    const root = document.documentElement;
    if (typeof fontFamily === "string" && fontFamily.trim()) root.style.fontFamily = fontFamily.trim();
    else root.style.fontFamily = "";

    const n = Number(fontSizePx);
    if (Number.isFinite(n) && n >= 12 && n <= 20) root.style.fontSize = `${Math.floor(n)}px`;
    else root.style.fontSize = "";
  }

  function applyFlags(reduceMotion, highContrast) {
    const root = document.documentElement;
    root.dataset.reduceMotion = reduceMotion ? "1" : "0";
    root.dataset.highContrast = highContrast ? "1" : "0";
  }

  function applySettings(s) {
    const settings = s && typeof s === "object" ? s : {};
    applyThemePreset(settings.theme_preset);
    applyAccent(settings.accent);
    applyFont(settings.font_family, settings.font_size_px);
    applyFlags(!!settings.reduce_motion, !!settings.high_contrast);
  }

  function updateReadouts(root, settings) {
    const style = getComputedStyle(document.documentElement);
    const accent = (style.getPropertyValue("--accent") || "").trim();
    const fontFamily = (style.fontFamily || "").trim().replace(/\"/g, "");
    const fontSize = (style.fontSize || "").trim();

    const theme = settings?.theme_preset ? String(settings.theme_preset) : "Default";
    setCurrent(root, "theme", theme);
    setCurrent(root, "accent", accent ? `Current: ${accent}` : "");
    setCurrent(root, "font_family", fontFamily ? `Current: ${fontFamily}` : "");
    setCurrent(root, "font_size", fontSize ? `Current: ${fontSize}` : "");

    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (nav?.settings) {
      const route = nav.settings.default_route ? String(nav.settings.default_route) : "";
      const maxPanels = nav.settings.max_panels != null ? String(nav.settings.max_panels) : "";
      setCurrent(root, "startup_route", route ? `Current: ${route}` : "");
      setCurrent(root, "max_panels", maxPanels ? `Current: ${maxPanels}` : "");
    }
  }

  function updateAllReadouts() {
    for (const root of qsa("[data-settings-page]")) updateReadouts(root, state.settings);
  }

  function initNavDefaults() {
    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (!nav || !nav.settings) return;
    state.navDefaults = {
      default_route: nav.settings.default_route,
      max_panels: nav.settings.max_panels,
    };
  }

  function syncNavFromSettings(settings) {
    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (!nav) return;
    nav.user_settings = settings || {};
    nav.settings = nav.settings || {};

    const base = state.navDefaults || {};
    const route = settings?.workspace_default_route;
    const maxPanels = settings?.workspace_max_panels;

    nav.settings.default_route = route || base.default_route || nav.settings.default_route;
    nav.settings.max_panels = maxPanels ?? base.max_panels ?? nav.settings.max_panels;

    if (window.ScaffoldTiles?.workspace) {
      try {
        window.ScaffoldTiles.workspace.nav = nav;
        window.ScaffoldTiles.workspace.maxPanels = Number(nav.settings.max_panels) || window.ScaffoldTiles.workspace.maxPanels;
      } catch {
        // ignore
      }
    }
  }

  async function fetchJson(url, opts) {
    const requestOptions = { credentials: "same-origin", ...(opts || {}) };
    const headers = new Headers(requestOptions.headers || {});
    const method = String(requestOptions.method || "GET").toUpperCase();
    if (method !== "GET" && method !== "HEAD") {
      const token = csrfToken();
      if (token && !headers.has("X-CSRF-Token")) headers.set("X-CSRF-Token", token);
    }
    requestOptions.headers = headers;
    const res = await fetch(url, requestOptions);
    const ct = (res.headers.get("content-type") || "").toLowerCase();
    if (!ct.includes("application/json")) return null;
    const data = await res.json();
    return { res, data };
  }

  async function loadSettingsFromApi() {
    try {
      const out = await fetchJson(API_URL, { method: "GET", headers: { Accept: "application/json" } });
      if (!out || !out.res.ok) return null;
      if (!out.data || out.data.status !== "success") return null;
      return out.data.settings && typeof out.data.settings === "object" ? out.data.settings : {};
    } catch {
      return null;
    }
  }

  async function refreshSettingsInto(root) {
    if (!root) return;
    const fresh = await loadSettingsFromApi();
    if (!fresh) return;
    state.settings = fresh;
    applySettings(fresh);
    syncNavFromSettings(fresh);
    applyToControls(root, fresh);
    updateReadouts(root, fresh);
    setStatus("saved", "Saved");
    setSaveEnabled(false);
  }

  async function savePatch(patch) {
    try {
      setStatus("saving", "Saving...");
      setSaveEnabled(false);
      const out = await fetchJson(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(patch || {}),
      });
      if (!out || !out.res.ok) throw new Error("save_failed");
      if (!out.data || out.data.status !== "success") throw new Error("save_failed");
      const next = out.data.settings && typeof out.data.settings === "object" ? out.data.settings : {};
      state.settings = next;
      applySettings(next);
      syncNavFromSettings(next);
      updateAllReadouts();
      setStatus("saved", "Saved");
      setSaveEnabled(false);
      return next;
    } catch {
      setStatus("error", "Could not save");
      setSaveEnabled(true);
      return null;
    }
  }

  function queueSave(key, value) {
    state.pending[key] = value;
    setStatus("saving", "Unsaved changes");
    setSaveEnabled(true);
    if (state.saveTimer) clearTimeout(state.saveTimer);
    state.saveTimer = setTimeout(() => {
      const patch = { ...state.pending };
      state.pending = {};
      state.saveTimer = null;
      savePatch(patch);
    }, 700);
  }

  function saveNow() {
    if (state.saveTimer) clearTimeout(state.saveTimer);
    state.saveTimer = null;
    const patch = { ...state.pending };
    state.pending = {};
    if (!Object.keys(patch).length) {
      setSaveEnabled(false);
      setStatus("saved", "Saved");
      return;
    }
    savePatch(patch);
  }

  function walkNav(items, prefix = "", out = []) {
    for (const it of items || []) {
      const label = it?.label ? String(it.label) : "";
      const nextPrefix = prefix && label ? `${prefix} / ${label}` : label || prefix;
      if (it?.children && it.children.length) walkNav(it.children, nextPrefix, out);
      else if (it?.route) out.push({ route: String(it.route), label: nextPrefix || String(it.route) });
    }
    return out;
  }

  function buildStartupOptions(selectEl) {
    if (!selectEl) return;
    const nav = window.__SCAFFOLD_NAVIGATION__;
    const seen = new Set(qsa("option", selectEl).map((o) => o.value));
    const routes = nav ? walkNav(nav.sidebar || []) : [];
    for (const r of routes) {
      if (!r.route || seen.has(r.route)) continue;
      const opt = document.createElement("option");
      opt.value = r.route;
      opt.textContent = r.label;
      selectEl.appendChild(opt);
      seen.add(r.route);
    }
  }

  function readControlValue(el) {
    const key = el.dataset.setting;
    if (!key) return { key: null, value: null };

    if (el.type === "checkbox") return { key, value: !!el.checked };

    if (el.type === "number") {
      const raw = String(el.value || "").trim();
      if (!raw) return { key, value: null };
      const n = Math.floor(Number(raw));
      return { key, value: Number.isFinite(n) ? n : null };
    }

    const raw = String(el.value ?? "").trim();
    return { key, value: raw ? raw : null };
  }

  function applyToControls(root, settings) {
    for (const el of qsa("[data-setting]", root)) {
      const key = el.dataset.setting;
      const v = settings?.[key];
      if (el.type === "checkbox") el.checked = !!v;
      else if (el.type === "number") el.value = v == null ? "" : String(v);
      else el.value = v == null ? "" : String(v);
    }

    const accentText = qs('[data-setting="accent"]', root);
    const accentPicker = qs('[data-setting-color="accent"]', root);
    if (accentPicker) accentPicker.value = normalizeHex(settings?.accent) || normalizeHex(getComputedStyle(document.documentElement).getPropertyValue("--accent")) || "#3a6fda";
    if (accentText) accentText.value = normalizeHex(settings?.accent) || "";
  }

  function initSettingsPage(rootArg) {
    const root = rootArg || qs("[data-settings-page]");
    if (!root) return;
    if (boundRoots.has(root)) return;
    boundRoots.add(root);

    qs('[data-action="save-now"]', root)?.addEventListener("click", () => saveNow());

    const startupSelect = qs('[data-setting="workspace_default_route"]', root);
    buildStartupOptions(startupSelect);

    const accentText = qs('[data-setting="accent"]', root);
    const accentPicker = qs('[data-setting-color="accent"]', root);
    const accentReset = qs('[data-action="accent-reset"]', root);

    const onAccent = (val, { fromPicker } = {}) => {
      const hex = normalizeHex(val);
      if (accentText && (fromPicker || document.activeElement !== accentText)) accentText.value = hex || "";
      if (accentPicker && (!fromPicker || document.activeElement !== accentPicker)) accentPicker.value = hex || accentPicker.value;
      queueSave("accent", hex);
    };

    accentPicker?.addEventListener("input", () => onAccent(accentPicker.value, { fromPicker: true }));
    accentText?.addEventListener("input", () => {
      const hex = normalizeHex(accentText.value);
      if (accentPicker && hex) accentPicker.value = hex;
      queueSave("accent", hex);
    });
    accentReset?.addEventListener("click", () => {
      if (accentText) accentText.value = "";
      queueSave("accent", null);
      const defaultAccent = normalizeHex(getComputedStyle(document.documentElement).getPropertyValue("--accent")) || "#3a6fda";
      if (accentPicker) accentPicker.value = defaultAccent;
    });

    for (const el of qsa("[data-setting]", root)) {
      el.addEventListener(el.type === "checkbox" ? "change" : "input", () => {
        if (el.dataset.setting === "accent") return;
        const { key, value } = readControlValue(el);
        if (!key) return;
        queueSave(key, value);
      });
    }

    qs('[data-action="reset-workspace"]', root)?.addEventListener("click", () => {
      try {
        localStorage.removeItem("scaffold.workspace.v1");
      } catch {
        // ignore
      }
      location.reload();
    });

    qs('[data-action="reset-sidebar"]', root)?.addEventListener("click", () => {
      try {
        localStorage.removeItem("scaffold.sidebar.v1");
      } catch {
        // ignore
      }
      location.reload();
    });

    const jsonArea = qs("[data-settings-json]", root);
    qs('[data-action="export-json"]', root)?.addEventListener("click", () => {
      if (!jsonArea) return;
      jsonArea.value = JSON.stringify(state.settings || {}, null, 2);
      jsonArea.focus();
      jsonArea.select?.();
    });

    qs('[data-action="import-json"]', root)?.addEventListener("click", async () => {
      if (!jsonArea) return;
      let parsed = null;
      try {
        parsed = JSON.parse(String(jsonArea.value || "{}"));
      } catch {
        setStatus("error", "Invalid JSON");
        return;
      }
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        setStatus("error", "Invalid JSON");
        return;
      }
      const next = await savePatch(parsed);
      if (next) {
        applyToControls(root, next);
        updateReadouts(root, next);
      }
    });

    qs('[data-action="reset-settings"]', root)?.addEventListener("click", async () => {
      const clear = {
        theme_preset: null,
        accent: null,
        font_family: null,
        font_size_px: null,
        reduce_motion: null,
        high_contrast: null,
        workspace_default_route: null,
        workspace_max_panels: null,
      };
      const next = await savePatch(clear);
      if (next) {
        applyToControls(root, next);
        updateReadouts(root, next);
      }
    });

    // Initial fill
    applyToControls(root, state.settings);
    updateReadouts(root, state.settings);
    setSaveEnabled(false);

    refreshSettingsInto(root);
  }

  function bootstrap() {
    initNavDefaults();

    const nav = window.__SCAFFOLD_NAVIGATION__;
    if (nav?.user_settings) {
      state.settings = nav.user_settings;
      applySettings(state.settings);
      syncNavFromSettings(state.settings);
    }

    const onReady = () => initSettingsPage();
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => onReady(), { once: true });
    else onReady();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
      const frag = e?.detail?.root;
      if (!frag) return;
      const page = qs("[data-settings-page]", frag);
      if (page) initSettingsPage(page);
    });
  }

  bootstrap();
})();
