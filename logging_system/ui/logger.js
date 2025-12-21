(function () {
  const cfg = (window.__APP_LOGGER__ || {});
  const enabled = cfg.enabled !== false;
  const endpoint = cfg.endpoint || "/api/log/ui";
  const flushIntervalMs = cfg.flushIntervalMs || 5000;
  const maxQueue = cfg.maxQueue || 50;

  if (!enabled) return;

  const queue = [];
  let flushing = false;

  function nowIso() {
    try { return new Date().toISOString(); } catch { return null; }
  }

  function push(ev) {
    try {
      if (queue.length >= maxQueue) queue.shift();
      queue.push(ev);
    } catch { }
  }

  function collectBase(target) {
    const el = target && target.closest ? target.closest("button,a,input,select,textarea,form,[role='button']") : null;
    if (!el) return null;
    if (el.hasAttribute("data-log-ignore")) return null;

    return {
      route: (location && location.pathname) ? location.pathname : null,
      timestamp: nowIso(),
      element_id: el.id || null,
      element_tag: (el.tagName || "").toLowerCase() || null,
      action: el.getAttribute("data-action") || el.getAttribute("data-log-label") || null,
      meta: {
        name: el.getAttribute("name") || null,
      },
    };
  }

  function flush(useBeacon) {
    if (flushing) return;
    if (!queue.length) return;
    flushing = true;

    const batch = queue.splice(0, queue.length);
    const payload = JSON.stringify({ events: batch });

    try {
      if (useBeacon && navigator.sendBeacon) {
        navigator.sendBeacon(endpoint, new Blob([payload], { type: "application/json" }));
        flushing = false;
        return;
      }
    } catch { }

    fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Requested-With": "fetch" },
      body: payload,
      keepalive: true,
    }).catch(() => {}).finally(() => { flushing = false; });
  }

  document.addEventListener("click", function (e) {
    const base = collectBase(e.target);
    if (!base) return;
    push({ type: "ui_event", event: "button_click", ...base });
  }, { capture: true });

  document.addEventListener("submit", function (e) {
    const form = e.target;
    if (!form || !form.closest) return;
    if (form.hasAttribute("data-log-ignore")) return;
    push({
      type: "ui_event",
      event: "form_submit",
      route: (location && location.pathname) ? location.pathname : null,
      timestamp: nowIso(),
      element_id: form.id || null,
      element_tag: "form",
      action: form.getAttribute("data-action") || form.getAttribute("data-log-label") || null,
      meta: { action: form.getAttribute("action") || null, method: (form.getAttribute("method") || "get").toLowerCase() },
    });
  }, { capture: true });

  window.addEventListener("popstate", function () {
    push({ type: "ui_event", event: "navigation", route: (location && location.pathname) ? location.pathname : null, timestamp: nowIso() });
  });

  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") flush(true);
  });

  setInterval(() => flush(false), flushIntervalMs);
})();
