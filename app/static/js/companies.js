(() => {
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    function readContext(root = document) {
        const el = root.querySelector('script[type="application/json"][data-scaffold-context="companies_inline"]');
        if (!el) return { areas: [] };
        try {
            const parsed = JSON.parse(el.textContent || "{}");
            return { areas: Array.isArray(parsed.areas) ? parsed.areas : [] };
        } catch {
            return { areas: [] };
        }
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

    function saveCell(companyId, field, value) {
        return fetch(`/companies/${companyId}/inline-update`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-Requested-With": "fetch",
                "X-CSRF-Token": csrfToken(),
            },
            body: JSON.stringify({ field, value }),
        }).then(async (res) => {
            const data = await res.json().catch(() => null);
            if (!res.ok || !data || data.status !== "success") {
                throw new Error(data?.message || "Kunde inte spara");
            }
            return data;
        });
    }

    function closeAllInlineEditors(root = document) {
        const table = root.querySelector(".companies-table");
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

    function buildEditor(field, original, ctx) {
        if (field === "status" || field === "area_id") {
            const select = document.createElement("select");
            const opts = field === "status" ? ["", "active", "inactive"] : [""];
            for (const o of opts) {
                const opt = document.createElement("option");
                opt.value = o;
                opt.textContent = o || "-";
                if (String(original ?? "") === String(o)) opt.selected = true;
                select.appendChild(opt);
            }
            if (field === "area_id") {
                for (const area of ctx.areas || []) {
                    const opt = document.createElement("option");
                    opt.value = String(area.area_id ?? "");
                    opt.textContent = area.area_name || "-";
                    if (String(original ?? "") === String(opt.value)) opt.selected = true;
                    select.appendChild(opt);
                }
            }
            return select;
        }
        if (field === "notes") {
            const ta = document.createElement("textarea");
            ta.rows = 2;
            ta.value = original || "";
            return ta;
        }
        const input = document.createElement("input");
        input.type = field.includes("email") ? "email" : "text";
        input.value = original || "";
        return input;
    }

    function initInlineCompanies(root = document) {
        const table = root.querySelector(".companies-table");
        if (!table) return;
        if (table.dataset.inlineBound === "1") return;
        table.dataset.inlineBound = "1";
        const ctx = readContext(root);

        table.addEventListener("dblclick", (e) => {
            const td = e.target.closest("td[data-field]");
            if (!td) return;
            if (td.querySelector("input,textarea,select")) return;

            const tr = td.closest("tr[data-company-id]");
            if (!tr) return;
            const companyId = tr.dataset.companyId;
            const field = td.dataset.field;
            if (!companyId || !field) return;

            const originalText = (td.textContent || "").trim();
            const stored = td.dataset.value;
            const originalValue = stored !== undefined ? stored : (originalText === "-" ? "" : originalText);
            td.dataset.inlineOriginal = originalText || "-";
            const editor = buildEditor(field, originalValue, ctx);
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
                try {
                    const out = await saveCell(companyId, field, editor.value);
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
                if (ev.key === "Enter" && (field !== "notes" || !ev.shiftKey)) {
                    ev.preventDefault();
                    commit();
                }
            });
        });
    }

    function initCreateCompanies(root = document) {
        const triggerRow = root.querySelector("#companyCreateTriggerRow");
        const toggleBtn = root.querySelector("#companyCreateToggle");
        const formRow = root.querySelector("#companyCreateFormRow");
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
        if (root.dataset.companyEscBound === "1") return;
        root.dataset.companyEscBound = "1";
        root.addEventListener("keydown", (e) => {
            if (e.key !== "Escape") return;
            closeAllInlineEditors(root);
        });
    }

    function init(root = document) {
        initGlobalEsc(root);
        initCreateCompanies(root);
        initInlineCompanies(root);
    }

    const boot = () => init(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector(".companies-table")) return;
        init(root);
    });
})();
