(() => {
  "use strict";

  const TYPE_MAP = {
    kpi_number: "number",
    kpi_trend: "line",
    table: "table",
    project_status_summary: "progress",
    task_activity_feed: "text",
    gantt_health: "progress",
    announcement: "text",
    clock_focus: "text",
  };

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function formatNumber(value) {
    if (typeof value !== "number") return value;
    try {
      return new Intl.NumberFormat().format(value);
    } catch {
      return value;
    }
  }

  function renderNumber(body, data, options) {
    const value = data.value ?? 0;
    const delta = data.delta ?? 0;
    const showDelta = options?.show_delta !== false;
    const prefix = options?.prefix || "";
    const suffix = options?.suffix || "";
    const display = data.value_display || `${prefix}${formatNumber(value)}${suffix}`;
    const deltaDisplay =
      data.delta_display || `${delta >= 0 ? "+" : ""}${formatNumber(delta)}`;
    body.innerHTML = `
      <div class="widget-card__value">${escapeHtml(display)}</div>
      ${
        showDelta
          ? `<div class="widget-card__delta ${delta >= 0 ? "widget-card__delta--up" : "widget-card__delta--down"}">
            ${escapeHtml(deltaDisplay)}
          </div>`
          : ""
      }
    `;
  }

  function renderLine(body, data) {
    const series = data.series || [];
    const values = series.map((p) => Number(p.value || 0));
    const max = Math.max(1, ...values);
    const points = values
      .map((v, i) => `${(i / Math.max(1, values.length - 1)) * 100},${100 - (v / max) * 100}`)
      .join(" ");
    const avg = data.avg;
    body.innerHTML = `
      <svg class="widget-card__sparkline" viewBox="0 0 100 100" preserveAspectRatio="none">
        <polyline fill="none" stroke="var(--accent)" stroke-width="2" points="${points}"></polyline>
      </svg>
      ${avg != null ? `<div class="widget-card__delta">Avg ${escapeHtml(formatNumber(avg))}</div>` : ""}
    `;
  }

  function renderTable(body, data) {
    const cols = data.columns || [];
    const rows = data.rows || [];
    const head = cols.map((c) => `<th>${escapeHtml(c)}</th>`).join("");
    const bodyRows = rows
      .map((r) => {
        const cells = cols.map((c) => `<td>${escapeHtml(r[c] ?? "")}</td>`).join("");
        return `<tr>${cells}</tr>`;
      })
      .join("");
    body.innerHTML = `
      <table class="widget-card__table">
        <thead><tr>${head}</tr></thead>
        <tbody>${bodyRows}</tbody>
      </table>
    `;
  }

  function renderProgress(body, data) {
    const entries = Object.entries(data || {});
    const total = entries.reduce((sum, [, value]) => sum + Number(value || 0), 0);
    body.innerHTML = entries
      .map(([label, value]) => {
        const pct = total ? Math.min(100, Math.max(0, (Number(value) || 0) / total * 100)) : 0;
        return `
          <div class="widget-card__progress-row">
            <span>${escapeHtml(label)}</span>
            <span>${escapeHtml(value)}</span>
          </div>
          <div class="widget-card__progress-bar"><span style="width:${pct}%"></span></div>
        `;
      })
      .join("");
  }

  function renderText(body, data) {
    const text = data.text || "";
    const safe = escapeHtml(text).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    const lines = safe.split("\n");
    const listLines = lines.filter((l) => l.trim().startsWith("- "));
    if (listLines.length) {
      const items = listLines.map((l) => `<li>${l.replace(/^- /, "")}</li>`).join("");
      body.innerHTML = `<ul class="widget-card__list">${items}</ul>`;
      return;
    }
    body.innerHTML = `<div class="widget-card__text">${lines.join("<br>")}</div>`;
  }

  function renderFeed(body, data) {
    const items = data.items || [];
    const html = items
      .map((item) => {
        const label = item.summary || item.action || "Update";
        return `<li><strong>${escapeHtml(label)}</strong> <span>${escapeHtml(item.timestamp || "")}</span></li>`;
      })
      .join("");
    body.innerHTML = `<ul class="widget-card__list">${html}</ul>`;
  }

  function renderClock(body, data) {
    const raw = data.now || "";
    const now = raw ? new Date(raw).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "";
    const focus = data.focus || [];
    const items = focus.map((f) => `<li><strong>${escapeHtml(f.name)}</strong></li>`).join("");
    body.innerHTML = `
      <div class="widget-card__value">${escapeHtml(now)}</div>
      <ul class="widget-card__list">${items}</ul>
    `;
  }

  const renderers = {
    number: renderNumber,
    line: renderLine,
    table: renderTable,
    progress: renderProgress,
    text: renderText,
    feed: renderFeed,
    clock: renderClock,
  };

  function renderWidget(widgetEl, payload, widget) {
    if (!widgetEl || !payload) return;
    const widgetType = widgetEl.dataset.widgetType || "";
    const hint = TYPE_MAP[widgetType] || "text";
    const body = widgetEl.querySelector(".widget-card__body");
    if (!body) return;
    const options = widget?.options || {};
    if (widgetType === "task_activity_feed") {
      renderFeed(body, payload.data || {});
    } else if (widgetType === "clock_focus") {
      renderClock(body, payload.data || {});
    } else {
      const fn = renderers[hint] || renderers.text;
      fn(body, payload.data || {}, options);
    }
    const footer = widgetEl.querySelector(".widget-card__updated");
    if (footer && payload.generated_at) {
      footer.textContent = `Updated ${payload.generated_at}`;
    }
  }

  window.WidgetRenderers = {
    renderWidget,
  };
})();
