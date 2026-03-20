(() => {
  "use strict";

  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function init(root) {
    const scope = root || document;
    const openBtn = scope.querySelector("#dashboardsCreateBtn");
    const modal = scope.querySelector("#dashboardCreateModal") || document.getElementById("dashboardCreateModal");
    const form = scope.querySelector("#dashboardCreateForm");
    const search = scope.querySelector("#dashboardsSearch");

    if (!openBtn || !modal || !form) return;
    if (openBtn.dataset.bound) return;
    openBtn.dataset.bound = "1";

    function openModal() {
      modal.classList.remove("modal--hidden");
      modal.setAttribute("aria-hidden", "false");
      const input = modal.querySelector("input");
      if (input) input.focus();
    }

    function closeModal() {
      modal.classList.add("modal--hidden");
      modal.setAttribute("aria-hidden", "true");
    }

    openBtn.addEventListener("click", openModal);
    modal.querySelectorAll("[data-action='cancel'], .modal-close").forEach((btn) => {
      btn.addEventListener("click", closeModal);
    });
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !modal.classList.contains("modal--hidden")) {
        closeModal();
      }
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = form.querySelector("#dashboardName").value.trim();
      const description = form.querySelector("#dashboardDescription").value.trim();
      if (!name) return;
      try {
        const res = await fetch("/api/dashboards", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
          body: JSON.stringify({ name, description }),
        });
        const data = await res.json();
        if (!res.ok || data.status !== "success") {
          alert(data.message || "Failed to create dashboard.");
          return;
        }
        const id = data.dashboard.dashboard_id;
        window.location.href = `/dashboards/${id}/edit`;
      } catch {
        alert("Failed to create dashboard.");
      }
    });

    if (search) {
      search.addEventListener("input", () => {
        const q = search.value.trim().toLowerCase();
        scope.querySelectorAll(".dashboard-card").forEach((card) => {
          const title = (card.querySelector(".dashboard-card__title")?.textContent || "").toLowerCase();
          const subtitle = (card.querySelector(".dashboard-card__subtitle")?.textContent || "").toLowerCase();
          const match = title.includes(q) || subtitle.includes(q);
          card.style.display = match ? "" : "none";
        });
      });
    }
  }

  if (document.readyState !== "loading") {
    init(document);
  } else {
    document.addEventListener("DOMContentLoaded", () => init(document));
  }
  window.addEventListener("scaffold:fragmentLoaded", (e) => init(e.detail?.root));
})();
