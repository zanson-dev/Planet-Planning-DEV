(() => {
    let state = window.PROJECT_ISSUE_DATA || {};
    let projectId = state.projectId;
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (msg) => {
        const el = document.getElementById("issueNotice");
        if (!el) return;
        if (!msg) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = msg;
    };

    const ensureDate = (input) => {
        if (input && !input.value) {
            input.value = new Date().toISOString().slice(0, 10);
        }
    };

    const handleForm = () => {
        const form = document.getElementById("issueForm");
        if (!form || !projectId) return;
        ensureDate(form.issue_date);

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice();
            const payload = {
                issue_title: form.issue_title.value,
                issue_date: form.issue_date.value,
                issue_status: form.issue_status.value,
                issue_description: form.issue_description.value,
            };
            if (!payload.issue_title) {
                setNotice("Titel kravs.");
                return;
            }
            try {
                const res = await fetch(`/project/${projectId}/issues/data`, {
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
        document.querySelectorAll("[data-issue-delete]").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const id = btn.getAttribute("data-issue-delete");
                if (!id || !projectId) return;
                if (!confirm("Ta bort issue?")) return;
                try {
                    const res = await fetch(`/project/${projectId}/issues/${id}`, {
                        method: "DELETE",
                        headers: { "X-CSRF-Token": csrfToken() },
                    });
                    if (res.ok) {
                        const row = document.querySelector(`[data-issue="${id}"]`);
                        row?.remove();
                    }
                } catch (err) {
                    console.error(err);
                }
            });
        });
    };

    function initProjectIssues(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_issues", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
        }
        handleForm();
        handleDeletes();
    }

    const boot = () => initProjectIssues(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_issues\"]')) return;
        initProjectIssues(root);
    });
})();
