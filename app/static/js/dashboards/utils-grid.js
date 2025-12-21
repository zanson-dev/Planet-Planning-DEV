(() => {
  "use strict";

  function getGridConfig(gridEl) {
    const styles = getComputedStyle(gridEl);
    const cols = parseInt(styles.getPropertyValue("--grid-cols") || "12", 10);
    const gap = parseFloat(styles.columnGap || "0") || 0;
    const rowHeight = parseFloat(styles.getPropertyValue("--grid-row-height") || "88") || 88;
    const rect = gridEl.getBoundingClientRect();
    const colWidth = (rect.width - gap * (cols - 1)) / cols;
    return { cols, gap, rowHeight, colWidth, rect };
  }

  function clamp(value, min, max) {
    return Math.max(min, Math.min(max, value));
  }

  function normalizePosition(pos, cols) {
    const w = clamp(parseInt(pos.w, 10) || 1, 1, cols);
    const h = clamp(parseInt(pos.h, 10) || 1, 1, 100);
    const x = clamp(parseInt(pos.x, 10) || 0, 0, cols - w);
    const y = clamp(parseInt(pos.y, 10) || 0, 0, 1000);
    return { x, y, w, h };
  }

  function pointToGrid(gridEl, clientX, clientY, size) {
    const cfg = getGridConfig(gridEl);
    const relX = clientX - cfg.rect.left;
    const relY = clientY - cfg.rect.top;
    const fullCol = cfg.colWidth + cfg.gap;
    const x = clamp(Math.floor(relX / fullCol), 0, cfg.cols - 1);
    const y = clamp(Math.floor(relY / cfg.rowHeight), 0, 999);
    const pos = { x, y, w: size.w, h: size.h };
    return normalizePosition(pos, cfg.cols);
  }

  function intersects(a, b) {
    return (
      a.x < b.x + b.w &&
      a.x + a.w > b.x &&
      a.y < b.y + b.h &&
      a.y + a.h > b.y
    );
  }

  function resolveCollisions(widgets, cols) {
    const next = widgets.map((w) => Object.assign({}, w));
    let moved = true;
    while (moved) {
      moved = false;
      next.sort((a, b) => (a.position.y - b.position.y) || (a.position.x - b.position.x));
      for (let i = 0; i < next.length; i++) {
        const a = next[i];
        a.position = normalizePosition(a.position, cols);
        for (let j = i + 1; j < next.length; j++) {
          const b = next[j];
          b.position = normalizePosition(b.position, cols);
          if (intersects(a.position, b.position)) {
            b.position.y = a.position.y + a.position.h;
            moved = true;
          }
        }
      }
    }
    return next;
  }

  function positionStyle(position) {
    const x = position.x + 1;
    const y = position.y + 1;
    return {
      gridColumn: `${x} / span ${position.w}`,
      gridRow: `${y} / span ${position.h}`,
    };
  }

  window.DashboardGridUtils = {
    getGridConfig,
    normalizePosition,
    pointToGrid,
    resolveCollisions,
    positionStyle,
  };
})();
