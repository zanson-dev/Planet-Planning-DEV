(() => {
  "use strict";

  const Ctx = window.ScaffoldContext;
  const Renderers = window.WidgetRenderers;
  const Data = window.WidgetData;

  function init(root) {
    const scope = root || document;
    const grid = scope.querySelector("#dashboardGrid");
    if (!grid || grid.dataset.bound) return;
    grid.dataset.bound = "1";

    const dashboard = Ctx.readContext(scope, "dashboard", {});
    const widgets = Ctx.readContext(scope, "widgets", []);

    function applyPosition(card, pos) {
      if (!pos) return;
      const x = (pos.x || 0) + 1;
      const y = (pos.y || 0) + 1;
      const w = pos.w || 3;
      const h = pos.h || 2;
      card.style.gridColumn = `${x} / span ${w}`;
      card.style.gridRow = `${y} / span ${h}`;
    }

    widgets.forEach((widget) => {
      const card = grid.querySelector(`[data-widget-id='${widget.widget_id}']`);
      if (!card) return;
      applyPosition(card, widget.position);
      Data.loadWidget(widget, dashboard.dashboard_id, { context: { view: "read" } })
        .then((payload) => Renderers.renderWidget(card, payload, widget))
        .catch(() => {
          const body = card.querySelector(".widget-card__body");
          if (body) body.innerHTML = `<div class="widget-card__placeholder">Failed to load</div>`;
        });
      const refreshMs = Math.max(10, Number(widget.refresh_seconds || 60)) * 1000;
      setInterval(() => {
        Data.loadWidget(widget, dashboard.dashboard_id, { context: { view: "read" }, staleWhileRevalidate: true })
          .then((payload) => Renderers.renderWidget(card, payload, widget))
          .catch(() => null);
      }, refreshMs);
    });
  }

  if (document.readyState !== "loading") {
    init(document);
  } else {
    document.addEventListener("DOMContentLoaded", () => init(document));
  }
  window.addEventListener("scaffold:fragmentLoaded", (e) => init(e.detail?.root));
})();
