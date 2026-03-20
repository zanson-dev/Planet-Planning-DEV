(() => {
  "use strict";

  const cache = new Map();

  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function hashOptions(options) {
    const str = JSON.stringify(options || {});
    let hash = 0;
    for (let i = 0; i < str.length; i++) {
      hash = (hash << 5) - hash + str.charCodeAt(i);
      hash |= 0;
    }
    return String(hash);
  }

  function cacheKey(widget) {
    return `${widget.widget_id}:${hashOptions(widget.options)}:${widget.refresh_seconds || 60}`;
  }

  async function fetchWidget(widget, dashboardId, context, displaySlug) {
    const key = cacheKey(widget);
    const entry = cache.get(key) || {};
    if (entry.controller) {
      try {
        entry.controller.abort();
      } catch {
        // ignore
      }
    }
    const controller = new AbortController();
    cache.set(key, Object.assign(entry, { controller }));
    const res = await fetch("/api/widgets/data", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
      body: JSON.stringify({
        widget_id: widget.widget_id,
        dashboard_id: dashboardId,
        context: context || {},
        display_slug: displaySlug || null,
      }),
      signal: controller.signal,
    });
    const data = await res.json();
    if (!res.ok || data.status !== "success") {
      throw new Error(data.message || "Failed to fetch widget data");
    }
    const payload = {
      data: data.data,
      meta: data.meta,
      generated_at: data.generated_at,
    };
    const ttlMs = Math.max(10, Number(widget.refresh_seconds || 60)) * 1000;
    cache.set(key, {
      payload,
      expiresAt: Date.now() + ttlMs,
      controller: null,
    });
    return payload;
  }

  async function loadWidget(widget, dashboardId, opts) {
    const key = cacheKey(widget);
    const entry = cache.get(key);
    const now = Date.now();
    const staleWhileRevalidate = opts && opts.staleWhileRevalidate;
    if (entry && entry.payload && entry.expiresAt > now) {
      return entry.payload;
    }
    if (entry && entry.payload && staleWhileRevalidate) {
      fetchWidget(widget, dashboardId, opts && opts.context, opts && opts.displaySlug).catch(() => null);
      return entry.payload;
    }
    return fetchWidget(widget, dashboardId, opts && opts.context, opts && opts.displaySlug);
  }

  window.WidgetData = {
    loadWidget,
  };
})();
