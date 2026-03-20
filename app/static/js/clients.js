(() => {
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    function readContext(root = document) {
        const el = root.querySelector('script[type="application/json"][data-scaffold-context="clients_inline"]');
        if (!el) return { companies: [] };
        try {
            const parsed = JSON.parse(el.textContent || "{}");
            return {
                companies: Array.isArray(parsed.companies) ? parsed.companies : [],
            };
        } catch {
            return { companies: [] };
        }
    }

    function initResizableColumns(root = document) {
        const table = root.querySelector(".client-table");
        if (!table) return;
        if (table.dataset.resizeBound === "1") return;
        table.dataset.resizeBound = "1";

        const headers = Array.from(table.querySelectorAll("thead th"));
        if (!headers.length) return;

        headers.forEach((th) => {
            const w = Math.max(90, Math.round(th.getBoundingClientRect().width));
            th.style.width = `${w}px`;
            th.style.minWidth = `${w}px`;
        });

        headers.forEach((th) => {
            const grip = document.createElement("span");
            grip.className = "client-col-resizer";
            grip.setAttribute("aria-hidden", "true");
            th.appendChild(grip);

            const onPointerDown = (e) => {
                e.preventDefault();
                e.stopPropagation();
                table.classList.add("client-table--resizing");

                const startX = e.clientX;
                const startWidth = th.getBoundingClientRect().width;
                const minWidth = 90;

                const onMove = (ev) => {
                    const delta = ev.clientX - startX;
                    const next = Math.max(minWidth, Math.round(startWidth + delta));
                    th.style.width = `${next}px`;
                    th.style.minWidth = `${next}px`;
                };

                const onUp = () => {
                    table.classList.remove("client-table--resizing");
                    window.removeEventListener("pointermove", onMove);
                    window.removeEventListener("pointerup", onUp);
                };

                window.addEventListener("pointermove", onMove);
                window.addEventListener("pointerup", onUp);
            };

            grip.addEventListener("pointerdown", onPointerDown);
        });
    }

    function buildSelect(field, value, ctx) {
        const select = document.createElement("select");
        const addOption = (val, label) => {
            const opt = document.createElement("option");
            opt.value = val;
            opt.textContent = label;
            if (String(value ?? "") === String(val)) opt.selected = true;
            select.appendChild(opt);
        };

        if (field === "status") {
            addOption("", "-");
            addOption("active", "active");
            addOption("inactive", "inactive");
            return select;
        }

        if (field === "company_id") {
            addOption("", "-");
            for (const c of ctx.companies || []) {
                addOption(String(c.company_id ?? ""), c.company_name || "-");
            }
            return select;
        }

        return null;
    }

    function isNotesField(field) {
        return field === "notes";
    }

    function matchEditorTypography(editor, cell) {
        if (!editor || !cell) return;
        const s = window.getComputedStyle(cell);
        editor.style.fontFamily = s.fontFamily;
        editor.style.fontSize = s.fontSize;
        editor.style.fontWeight = s.fontWeight;
        editor.style.lineHeight = s.lineHeight;
        editor.style.letterSpacing = s.letterSpacing;
        editor.style.color = s.color;
    }

    async function saveCell(clientId, field, editorValue) {
        const res = await fetch(`/clients/${clientId}/inline-update`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-Requested-With": "fetch",
                "X-CSRF-Token": csrfToken(),
            },
            body: JSON.stringify({ field, value: editorValue }),
        });
        const data = await res.json().catch(() => null);
        if (!res.ok || !data || data.status !== "success") {
            throw new Error(data?.message || "Kunde inte spara");
        }
        return data;
    }

    function closeAllInlineEditors(root = document) {
        const table = root.querySelector(".client-table");
        if (!table) return;
        const activeCells = table.querySelectorAll("td[data-field]");
        activeCells.forEach((td) => {
            const editor = td.querySelector("input,textarea,select");
            if (!editor) return;
            const original = td.dataset.inlineOriginal || "-";
            td.textContent = original;
            delete td.dataset.inlineOriginal;
        });
    }

    function initInlineCustomers(root = document) {
        const table = root.querySelector(".client-table");
        if (!table) return;
        if (table.dataset.inlineBound === "1") return;
        table.dataset.inlineBound = "1";

        const ctx = readContext(root);

        table.addEventListener("dblclick", (e) => {
            const td = e.target.closest("td[data-field]");
            if (!td) return;
            if (td.querySelector("input,textarea,select")) return;

            const tr = td.closest("tr[data-client-id]");
            if (!tr) return;
            const clientId = tr.dataset.clientId;
            const field = td.dataset.field;
            if (!clientId || !field) return;

            const originalText = (td.textContent || "").trim();
            const originalValue = td.dataset.value ?? (originalText === "-" ? "" : originalText);
            td.dataset.inlineOriginal = originalText || "-";

            let editor = buildSelect(field, originalValue, ctx);
            if (!editor) {
                if (isNotesField(field)) {
                    editor = document.createElement("textarea");
                    editor.rows = 2;
                } else {
                    editor = document.createElement("input");
                    editor.type = field.includes("email") ? "email" : "text";
                }
                editor.value = originalValue || "";
            }

            editor.style.width = "100%";
            matchEditorTypography(editor, td);
            td.textContent = "";
            td.appendChild(editor);
            editor.focus();
            if (editor.select) editor.select();

            const cancel = () => {
                td.textContent = originalText || "-";
                delete td.dataset.inlineOriginal;
            };

            const commit = async () => {
                const val = editor.value;
                try {
                    const out = await saveCell(clientId, field, val);
                    td.dataset.value = out.value == null ? "" : String(out.value);
                    td.textContent = out.display || "-";
                    delete td.dataset.inlineOriginal;
                } catch (err) {
                    console.error(err);
                    td.textContent = originalText || "-";
                    delete td.dataset.inlineOriginal;
                }
            };

            editor.addEventListener("keydown", (ev) => {
                if (ev.key === "Escape") {
                    ev.preventDefault();
                    cancel();
                    return;
                }
                if (ev.key === "Enter" && (!isNotesField(field) || !ev.shiftKey)) {
                    ev.preventDefault();
                    commit();
                }
            });
        });
    }

    function initCreateRow(root = document) {
        const triggerRow = root.querySelector("#clientCreateTriggerRow");
        const toggleBtn = root.querySelector("#clientCreateToggle");
        const formRow = root.querySelector("#clientCreateFormRow");
        if (!triggerRow || !toggleBtn || !formRow) return;
        if (triggerRow.dataset.bound === "1") return;
        triggerRow.dataset.bound = "1";

        const toggleForm = () => {
            const isHidden = formRow.hasAttribute("hidden");
            if (isHidden) formRow.removeAttribute("hidden");
            else formRow.setAttribute("hidden", "hidden");
        };

        triggerRow.addEventListener("click", () => toggleForm());
        toggleBtn.addEventListener("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            toggleForm();
        });

        root.addEventListener("keydown", (e) => {
            if (e.key !== "Escape") return;
            if (!formRow.hasAttribute("hidden")) formRow.setAttribute("hidden", "hidden");
        });
    }

    function initGlobalEsc(root = document) {
        if (root.dataset.clientEscBound === "1") return;
        root.dataset.clientEscBound = "1";
        root.addEventListener("keydown", (e) => {
            if (e.key !== "Escape") return;
            closeAllInlineEditors(root);
        });
    }

    function init(root = document) {
        initGlobalEsc(root);
        initCreateRow(root);
        initResizableColumns(root);
        initInlineCustomers(root);
    }

    const boot = () => init(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector(".client-table")) return;
        init(root);
    });
})();
