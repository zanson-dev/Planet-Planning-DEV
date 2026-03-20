(() => {
    let state = window.LOGBOOK_DATA || {};
    let projectId = state.projectId;
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (id, message) => {
        const el = document.getElementById(id);
        if (!el) return;
        if (!message) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = message;
    };

    const ensureDateValue = (input) => {
        if (input && !input.value) {
            input.value = new Date().toISOString().slice(0, 10);
        }
    };

    const handleTimeForm = () => {
        const form = document.getElementById("timeEntryForm");
        if (!form || !projectId) return;
        ensureDateValue(form.querySelector('input[name="entry_date"]'));

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice("timeEntryNotice");

            const payload = {
                entry_date: form.entry_date.value,
                hours: form.hours.value,
                task_id: form.task_id.value,
                deviation_id: form.deviation_id?.value,
                notes: form.notes.value,
            };

            try {
                const res = await fetch(`/project/${projectId}/time-entries`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify(payload),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNotice("timeEntryNotice", data.message || "Kunde inte spara tiden.");
                    return;
                }
                if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
                else window.location.reload();
            } catch (err) {
                console.error(err);
                setNotice("timeEntryNotice", "Ett fel uppstod vid sparande.");
            }
        });
    };

    const handleDeletes = () => {
        document.querySelectorAll("[data-time-delete]").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const entryId = btn.getAttribute("data-time-delete");
                if (!entryId) return;
                if (!confirm("Ta bort tidregistreringen?")) return;
                try {
                    const res = await fetch(`/project/time-entries/${entryId}`, {
                        method: "DELETE",
                        headers: { "X-CSRF-Token": csrfToken() },
                    });
                    if (res.ok) {
                        const row = document.querySelector(`[data-time-entry="${entryId}"]`);
                        row?.remove();
                    }
                } catch (err) {
                    console.error(err);
                }
            });
        });
    };

    function initProjectTime(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_time", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
        }
        handleTimeForm();
        handleDeletes();
    }

    const boot = () => initProjectTime(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_time\"]')) return;
        initProjectTime(root);
    });
})();
