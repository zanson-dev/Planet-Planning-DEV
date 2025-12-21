(() => {
    let state = window.PROJECT_DETAIL_DATA || {};
    let projectId = state.projectId;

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

    const setClientCreateNotice = (msg) => {
        const el = document.getElementById("clientCreateNotice");
        if (!el) return;
        if (!msg) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = msg;
    };

    const closeClientCreateModal = () => {
        document.getElementById("clientCreateModal")?.classList.add("modal--hidden");
        setClientCreateNotice();
    };

    const loadAreas = async () => {
        const select = document.getElementById("clientAreaSelect");
        if (!select) return;

        const current = select.value || "";
        select.innerHTML = "";

        const emptyOpt = document.createElement("option");
        emptyOpt.value = "";
        emptyOpt.textContent = "-";
        select.appendChild(emptyOpt);

        try {
            const res = await fetch("/api/area/");
            const data = await readJsonSafe(res);
            if (!res.ok) {
                throw new Error(data?.error || data?.message || "Failed to load areas");
            }

            const areas = Array.isArray(data) ? data : [];
            areas.sort((a, b) => (a?.area_name || "").localeCompare((b?.area_name || ""), "sv"));

            for (const area of areas) {
                const opt = document.createElement("option");
                opt.value = area.area_id;
                opt.textContent = area.area_name;
                select.appendChild(opt);
            }

            if (current) select.value = current;
        } catch (err) {
            console.error("Failed to load areas", err);
            const errOpt = document.createElement("option");
            errOpt.value = "";
            errOpt.textContent = "(Kunde inte ladda områden)";
            errOpt.disabled = true;
            select.appendChild(errOpt);
        }
    };

    const openClientCreateModal = async () => {
        const modal = document.getElementById("clientCreateModal");
        if (!modal) return;
        modal.classList.remove("modal--hidden");
        document.getElementById("clientCreateForm")?.reset();
        setClientCreateNotice();
        await loadAreas();
    };

    const loadClients = async (preferredId = null) => {
        const select = document.getElementById("projectClientSelect");
        if (!select) return;

        const desiredId = preferredId ?? select.value ?? (state.clientId != null ? String(state.clientId) : "");

        select.innerHTML = "";
        const noneOpt = document.createElement("option");
        noneOpt.value = "";
        noneOpt.textContent = "Ingen kund";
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
                emptyOpt.textContent = "(Inga kunder ännu)";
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
            errOpt.textContent = "(Kunde inte ladda kunder)";
            errOpt.disabled = true;
            select.appendChild(errOpt);
        }
    };

    const handleClientCreate = () => {
        const createBtn = document.getElementById("clientCreateBtn");
        const closeBtn = document.getElementById("clientCreateCloseBtn");
        const cancelBtn = document.getElementById("clientCreateCancelBtn");
        const modal = document.getElementById("clientCreateModal");
        const form = document.getElementById("clientCreateForm");

        createBtn?.addEventListener("click", openClientCreateModal);
        closeBtn?.addEventListener("click", closeClientCreateModal);
        cancelBtn?.addEventListener("click", closeClientCreateModal);
        modal?.addEventListener("click", (e) => {
            if (e.target === modal) closeClientCreateModal();
        });

        if (!form) return;

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setClientCreateNotice();

            const fullname = (form.fullname?.value || "").trim();
            const emailAddress = (form.email_address?.value || "").trim();
            const phoneNumber = (form.phone_number?.value || "").trim();
            const status = (form.status?.value || "").trim();
            const clientType = (form.client_type?.value || "").trim();
            const companyName = (form.company_name?.value || "").trim();
            const companyStatus = (form.company_status?.value || "").trim();
            const areaIdRaw = (form.area_id?.value || "").trim();
            const contactName = (form.contact_name?.value || "").trim();
            const contactEmail = (form.contact_email?.value || "").trim();
            const contactPhone = (form.contact_phone?.value || "").trim();
            const notes = (form.notes?.value || "").trim();

            if (!fullname || !emailAddress) {
                setClientCreateNotice("Namn och e-post krävs.");
                return;
            }

            let areaId = null;
            if (areaIdRaw) {
                const parsed = Number(areaIdRaw);
                if (!Number.isFinite(parsed)) {
                    setClientCreateNotice("Område måste vara ett nummer.");
                    return;
                }
                areaId = parsed;
            }

            const createPayload = {
                fullname,
                email_address: emailAddress,
                phone_number: phoneNumber || null,
                status: status || null,
                client_type: clientType || null,
                company_name: companyName || null,
                company_status: companyStatus || null,
                area_id: areaId,
                contact_name: contactName || null,
                contact_email: contactEmail || null,
                contact_phone: contactPhone || null,
                notes: notes || null,
                create_date: new Date().toISOString(),
            };

            try {
                const res = await fetch("/api/clients/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(createPayload),
                });
                const data = await readJsonSafe(res);
                if (!res.ok) {
                    setClientCreateNotice(data?.error || data?.message || "Kunde inte skapa kund.");
                    return;
                }

                const newId = data?.client_id;
                await loadClients(newId != null ? String(newId) : null);
                closeClientCreateModal();
            } catch (err) {
                console.error("Failed to create client", err);
                setClientCreateNotice("Ett fel uppstod.");
            }
        });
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
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload),
                });
                const data = await readJsonSafe(res);
                if (!res.ok) {
                    setNotice(data?.message || data?.error || "Kunde inte spara.");
                    return;
                }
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
                const res = await fetch(`/project/${projectId}/deviation/toggle`, { method: "POST" });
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
        handleClientCreate();
        handleDeviationToggle();
    }

    const boot = () => initProjectDetails(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"project_details\"]')) return;
        initProjectDetails(root);
    });
})();
