(() => {
  "use strict";

  const Ctx = window.ScaffoldContext;
  const Renderers = window.WidgetRenderers;
  const Data = window.WidgetData;

  const dashboard = Ctx.readContext(document, "dashboard", {});
  const widgets = Ctx.readContext(document, "widgets", []);
  const displayRoute = Ctx.readContext(document, "display-route", {});
  const grid = document.getElementById("kioskGrid");
  const timeEl = document.getElementById("kioskTime");

  if (!grid) return;

  function updateTime() {
    if (!timeEl) return;
    const now = new Date();
    timeEl.textContent = now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function applyPosition(card, pos) {
    if (!pos) return;
    const x = (pos.x || 0) + 1;
    const y = (pos.y || 0) + 1;
    const w = pos.w || 3;
    const h = pos.h || 2;
    card.style.gridColumn = `${x} / span ${w}`;
    card.style.gridRow = `${y} / span ${h}`;
  }

  function refreshWidget(widget, card, staleWhileRevalidate) {
    Data.loadWidget(widget, dashboard.dashboard_id, {
      context: { view: "kiosk" },
      staleWhileRevalidate,
      displaySlug: displayRoute.route_slug,
    })
      .then((payload) => Renderers.renderWidget(card, payload, widget))
      .catch(() => {
        const body = card.querySelector(".widget-card__body");
        if (body) body.innerHTML = `<div class="widget-card__placeholder">No data</div>`;
      });
  }

  function showHint() {
    const hint = document.createElement("div");
    hint.className = "kiosk__hint";
    hint.textContent = "Press ESC to exit kiosk";
    document.body.appendChild(hint);
    setTimeout(() => hint.remove(), 3000);
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (confirm("Exit kiosk mode?")) {
        window.history.back();
      }
    }
  });

  updateTime();
  setInterval(updateTime, 30000);
  widgets.forEach((widget) => {
    const card = grid.querySelector(`[data-widget-id='${widget.widget_id}']`);
    if (!card) return;
    applyPosition(card, widget.position);
    refreshWidget(widget, card, false);
    const refreshMs = Math.max(10, Number(widget.refresh_seconds || 60)) * 1000;
    setInterval(() => refreshWidget(widget, card, true), refreshMs);
  });
  showHint();

  // TODO: add rotation between dashboards when display_routes.rotation_seconds is set.
})();
