(function () {
  function initCostEstimate(root) {
    if (!root || !root.querySelector) return;
    if (!root.querySelector(".ce-section")) return;
    if (root.dataset && root.dataset.ceToggleBound === "1") return;
    if (root.dataset) root.dataset.ceToggleBound = "1";

    let collapseState = {};
    try {
      collapseState = JSON.parse(localStorage.getItem("ceCollapseState") || "{}");
    } catch (e) {
      collapseState = {};
    }

    function setCollapsed(body, btn, collapsed) {
      if (!body || !btn) return;
      body.classList.toggle("is-collapsed", collapsed);
      btn.setAttribute("aria-expanded", (!collapsed).toString());
      const label = collapsed ? "Visa poster" : "Dolj poster";
      btn.setAttribute("aria-label", label);
      btn.title = label;
      btn.innerHTML = (
        '<svg class="hi-icon hi-icon--sm" aria-hidden="true"><use href="#hi-' +
        (collapsed ? "arrow-down" : "arrow-up") +
        '"></use></svg><span class="sr-only">' +
        label +
        "</span>"
      );
    }

    function applySavedState() {
      root.querySelectorAll(".ce-toggle").forEach(function (btn) {
        const targetId = btn.dataset.target;
        const body = targetId ? root.querySelector("#" + CSS.escape(targetId)) : null;
        if (!body) return;
        const collapsed = collapseState[targetId] !== undefined ? collapseState[targetId] : true;
        setCollapsed(body, btn, collapsed);
      });
    }

    function applyRemainingStyles() {
      root.querySelectorAll("[data-remaining]").forEach(function (el) {
        const remaining = parseFloat(el.getAttribute("data-remaining") || "0");
        const section = el.closest(".ce-section");
        if (!section) return;
        section.classList.remove("ce-section--over", "ce-section--zero");
        if (remaining < 0) {
          section.classList.add("ce-section--over");
        } else if (remaining === 0) {
          section.classList.add("ce-section--zero");
        }
      });
    }

    root.addEventListener("click", function (e) {
      const btn = e.target.closest(".ce-toggle");
      if (btn && root.contains(btn)) {
        const targetId = btn.dataset.target;
        const body = targetId ? root.querySelector("#" + CSS.escape(targetId)) : null;
        if (!body) return;
        const isCollapsed = !body.classList.contains("is-collapsed");
        setCollapsed(body, btn, isCollapsed);
        collapseState[targetId] = isCollapsed;
        localStorage.setItem("ceCollapseState", JSON.stringify(collapseState));
        return;
      }

      const header = e.target.closest(".ce-section__header");
      if (header && root.contains(header)) {
        if (e.target.closest("button")) return;
        const targetId = header.dataset.target;
        const body = targetId ? root.querySelector("#" + CSS.escape(targetId)) : null;
        const headerBtn = header.querySelector(".ce-toggle");
        if (!body || !headerBtn) return;
        const isCollapsed = !body.classList.contains("is-collapsed");
        setCollapsed(body, headerBtn, isCollapsed);
        collapseState[targetId] = isCollapsed;
        localStorage.setItem("ceCollapseState", JSON.stringify(collapseState));
      }
    });

    applySavedState();
    applyRemainingStyles();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      initCostEstimate(document);
    });
  } else {
    initCostEstimate(document);
  }

  window.addEventListener("scaffold:fragmentLoaded", function (e) {
    const root = e && e.detail ? e.detail.root : null;
    if (root) initCostEstimate(root);
  });
})();
