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
        if (!input) return;
        if (!input.value) {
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
                user_id: form.user_id.value,
                task_id: form.task_id.value,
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

    const handleDiaryForm = () => {
        const form = document.getElementById("diaryForm");
        if (!form || !projectId) return;
        ensureDateValue(form.querySelector('input[name="entry_date"]'));

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice("diaryNotice");
            const payload = {
                entry_date: form.entry_date.value,
                headline: form.headline.value,
                crew_count: form.crew_count.value,
                progress_notes: form.progress_notes.value,
                safety_notes: form.safety_notes.value,
                blockers: form.blockers.value,
            };

            try {
                const res = await fetch(`/project/${projectId}/diary`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify(payload),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNotice("diaryNotice", data.message || "Kunde inte spara anteckningen.");
                    return;
                }
                if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
                else window.location.reload();
            } catch (err) {
                console.error(err);
                setNotice("diaryNotice", "Ett fel uppstod vid sparande.");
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

        document.querySelectorAll("[data-diary-delete]").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const diaryId = btn.getAttribute("data-diary-delete");
                if (!diaryId) return;
                if (!confirm("Ta bort dagboksnoteringen?")) return;
                try {
                    const res = await fetch(`/project/diary/${diaryId}`, {
                        method: "DELETE",
                        headers: { "X-CSRF-Token": csrfToken() },
                    });
                    if (res.ok) {
                        const card = document.querySelector(`[data-diary="${diaryId}"]`);
                        card?.remove();
                    }
                } catch (err) {
                    console.error(err);
                }
            });
        });
    };

    function initProjectLogbook(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_logbook", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
        }
        handleTimeForm();
        handleDiaryForm();
        handleDeletes();
    }

    const boot = () => initProjectLogbook(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_logbook\"]')) return;
        initProjectLogbook(root);
    });
})();
