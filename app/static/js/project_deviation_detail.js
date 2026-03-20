(() => {
    let state = window.DEVIATION_DETAIL || {};
    let projectId = state.projectId;
    let deviationId = state.deviationId;
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (msg) => {
        const el = document.getElementById("deviationNoteNotice");
        if (!el) return;
        if (!msg) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = msg;
    };

    const noteContainer = () => document.getElementById("deviationNotes");

    const createNoteElement = (note) => {
        const wrap = document.createElement("div");
        wrap.className = "logbook-note";
        wrap.setAttribute("data-note-id", note.note_id);

        const meta = document.createElement("div");
        meta.className = "logbook-note__meta";
        const dateSpan = document.createElement("span");
        dateSpan.textContent = note.created_at ? note.created_at.split(" ")[0] : "";
        const userSpan = document.createElement("span");
        userSpan.textContent = note.creator_name || "Okänd";
        meta.append(dateSpan, userSpan);

        const text = document.createElement("div");
        text.className = "logbook-note__text";
        text.textContent = note.note || "";

        const actions = document.createElement("div");
        actions.className = "logbook-table__actions";
        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn btn--ghost btn--danger btn--small btn--icon logbook-note__delete";
        delBtn.setAttribute("data-note-delete", note.note_id);
        delBtn.title = "Ta bort";
        delBtn.setAttribute("aria-label", "Ta bort");
        delBtn.innerHTML = `
            <svg class="hi-icon" aria-hidden="true"><use href="#hi-delete"></use></svg>
            <span class="sr-only">Ta bort</span>
        `;
        actions.appendChild(delBtn);

        wrap.append(meta, text, actions);
        return wrap;
    };

    const removeEmptyState = () => {
        const container = noteContainer();
        if (!container) return;
        container.querySelectorAll(".logbook__empty").forEach((n) => n.remove());
    };

    const handleForm = () => {
        const form = document.getElementById("deviationNoteForm");
        if (!form || !projectId || !deviationId) return;

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice();
            const note = form.note.value.trim();
            if (!note) {
                setNotice("Ange en anteckning.");
                return;
            }
            try {
                const res = await fetch(`/project/${projectId}/deviations/${deviationId}/notes`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify({ note }),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNotice(data.message || "Kunde inte spara anteckningen.");
                    return;
                }
                if (data.note) {
                    removeEmptyState();
                    const container = noteContainer();
                    if (container) {
                        container.prepend(createNoteElement(data.note));
                    }
                }
                form.reset();
                setNotice("Sparat!");
            } catch (err) {
                console.error(err);
                setNotice("Ett fel uppstod.");
            }
        });
    };

    const handleDeletes = () => {
        const container = noteContainer();
        if (!container || !projectId || !deviationId) return;
        container.addEventListener("click", async (e) => {
            const btn = e.target.closest("[data-note-delete]");
            if (!btn) return;
            const noteId = btn.getAttribute("data-note-delete");
            if (!noteId) return;
            if (!confirm("Ta bort anteckningen?")) return;
            try {
                const res = await fetch(`/project/${projectId}/deviations/${deviationId}/notes/${noteId}`, {
                    method: "DELETE",
                    headers: { "X-CSRF-Token": csrfToken() },
                });
                if (res.ok) {
                    btn.closest("[data-note-id]")?.remove();
                }
            } catch (err) {
                console.error(err);
            }
        });
    };

    function initDeviationDetail(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_deviation_detail", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
            deviationId = ctx.deviationId;
        }
        handleForm();
        handleDeletes();
    }

    const boot = () => initDeviationDetail(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_deviation_detail\"]')) return;
        initDeviationDetail(root);
    });
})();
