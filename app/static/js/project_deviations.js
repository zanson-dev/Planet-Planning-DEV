(() => {
    let state = window.PROJECT_DEVIATION_DATA || {};
    let projectId = state.projectId;
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (msg) => {
        const el = document.getElementById("deviationNotice");
        if (!el) return;
        if (!msg) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = msg;
    };

    const handleForm = () => {
        const form = document.getElementById("deviationForm");
        if (!form || !projectId) return;
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice();
            const payload = {
                title: form.title.value,
                impact: form.impact.value,
                description: form.description.value,
            };
            if (!payload.title) {
                setNotice("Titel krävs.");
                return;
            }
            try {
                const res = await fetch(`/project/${projectId}/deviations/data`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify(payload),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNotice(data.message || "Kunde inte spara.");
                    return;
                }
                if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
                else window.location.reload();
            } catch (err) {
                console.error(err);
                setNotice("Ett fel uppstod.");
            }
        });
    };

    const handleDeletes = () => {
        document.querySelectorAll("[data-deviation-delete]").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const id = btn.getAttribute("data-deviation-delete");
                if (!id || !projectId) return;
                if (!confirm("Ta bort avvikelsen?")) return;
                try {
                    const res = await fetch(`/project/${projectId}/deviations/${id}`, {
                        method: "DELETE",
                        headers: { "X-CSRF-Token": csrfToken() },
                    });
                    if (res.ok) {
                        const row = document.querySelector(`[data-deviation="${id}"]`);
                        row?.remove();
                    }
                } catch (err) {
                    console.error(err);
                }
            });
        });
    };

    function initProjectDeviations(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_deviations", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
        }
        handleForm();
        handleDeletes();
    }

    const boot = () => initProjectDeviations(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_deviations\"]')) return;
        initProjectDeviations(root);
    });
})();
