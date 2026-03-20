(() => {
    let state = window.PROJECT_DETAIL_DATA || {};
    let projectId = state.projectId;

    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const readJsonSafe = async (res) => {
        try {
            return await res.json();
        } catch {
            return null;
        }
    };

    const setNotice = (msg) => {
        const el = document.getElementById("projectNotice");
        if (!el) return;
        if (!msg) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = msg;
    };

    const loadClients = async (preferredId = null) => {
        const select = document.getElementById("projectClientSelect");
        if (!select) return;

        const preferred = preferredId != null && preferredId !== "" ? String(preferredId) : "";
        const current = (select.value || "").trim();
        const stateClient = state.clientId != null && state.clientId !== "" ? String(state.clientId) : "";
        const desiredId = preferred || current || stateClient;

        select.innerHTML = "";
        const noneOpt = document.createElement("option");
        noneOpt.value = "";
        noneOpt.textContent = "Ingen klient";
        select.appendChild(noneOpt);

        try {
            const res = await fetch("/api/clients/");
            const data = await readJsonSafe(res);
            if (!res.ok) {
                throw new Error(data?.error || data?.message || "Failed to load clients");
            }

            const clients = Array.isArray(data) ? data : [];
            clients.sort((a, b) => (a?.fullname || "").localeCompare((b?.fullname || ""), "sv"));

            if (!clients.length) {
                const emptyOpt = document.createElement("option");
                emptyOpt.value = "";
                emptyOpt.textContent = "(Inga klienter ännu)";
                emptyOpt.disabled = true;
                select.appendChild(emptyOpt);
            } else {
                for (const client of clients) {
                    const opt = document.createElement("option");
                    opt.value = client.client_id;
                    const name = (client.fullname || "").trim() || "(Namnlös)";
                    const extra = (client.company_name || "").trim() || (client.email_address || "").trim();
                    opt.textContent = extra ? `${name} (${extra})` : name;
                    select.appendChild(opt);
                }
            }

            if (desiredId) select.value = desiredId;
        } catch (err) {
            console.error("Failed to load clients", err);
            const errOpt = document.createElement("option");
            errOpt.value = "";
            errOpt.textContent = "(Kunde inte ladda klienter)";
            errOpt.disabled = true;
            select.appendChild(errOpt);
        }
    };

    const handleForm = () => {
        const form = document.getElementById("projectDetailForm");
        if (!form || !projectId) return;

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice();

            const payload = {
                name: form.name.value,
                description: form.description.value,
                color: form.color.value,
            };

            if (form.client_id) {
                payload.client_id = form.client_id.value || null;
            }

            try {
                const res = await fetch(`/project/${projectId}/update`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": csrfToken(),
                    },
                    body: JSON.stringify(payload),
                });
                const data = await readJsonSafe(res);
                if (!res.ok) {
                    setNotice(data?.message || data?.error || "Kunde inte spara.");
                    return;
                }
                state.clientId = payload.client_id;
                setNotice("Sparat!");
            } catch (err) {
                console.error(err);
                setNotice("Ett fel uppstod.");
            }
        });
    };

    const handleDeviationToggle = () => {
        const btn = document.getElementById("deviationToggle");
        if (!btn || !projectId) return;

        const setToggleLabel = (isMarked) => {
            const label = isMarked ? "Avmarkera avvikelse" : "Markera avvikelse";
            btn.dataset.marked = isMarked ? "1" : "0";
            btn.setAttribute("aria-label", label);
            btn.title = label;
            const sr = btn.querySelector(".sr-only");
            if (sr) sr.textContent = label;
        };

        setToggleLabel(btn.dataset.marked === "1");

        btn.addEventListener("click", async () => {
            try {
                const res = await fetch(`/project/${projectId}/deviation/toggle`, {
                    method: "POST",
                    headers: { "X-CSRF-Token": csrfToken() },
                });
                const data = await readJsonSafe(res);
                if (res.ok && data?.status === "success") {
                    setToggleLabel(!!data.diviation_exist);
                }
            } catch (err) {
                console.error(err);
            }
        });
    };

    function initProjectDetails(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "project_details", null);
        if (ctx) {
            state = ctx;
            projectId = ctx.projectId;
        }
        handleForm();
        loadClients();
        handleDeviationToggle();
    }

    const boot = () => initProjectDetails(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context="project_details"]')) return;
        initProjectDetails(root);
    });
})();
