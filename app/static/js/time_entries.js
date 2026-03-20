(() => {
    let state = window.TIME_DATA || {};
    let entries = state.entries || [];
    const PROJECT_STORAGE_KEY = "timeProjectId";
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (msg) => {
        const el = document.getElementById("timeNotice");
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

    const populateTasks = async (projectId) => {
        const taskSelect = document.getElementById("time-task");
        if (!taskSelect) return;
        taskSelect.innerHTML = `<option value="">Ingen koppling</option>`;
        if (!projectId) return;
        try {
            const res = await fetch(`/project/${projectId}/schedule/tasks`);
            const data = await res.json();
            const tasks = data.tasks || [];
            tasks.forEach((t) => {
                const opt = document.createElement("option");
                opt.value = t.id;
                opt.textContent = t.name;
                taskSelect.appendChild(opt);
            });
        } catch (err) {
            console.error("tasks load failed", err);
        }
    };

    const populateDeviations = async (projectId) => {
        const deviationSelect = document.getElementById("time-deviation");
        if (!deviationSelect) return;
        deviationSelect.innerHTML = `<option value="">Ingen avvikelse</option>`;
        if (!projectId) return;
        try {
            const res = await fetch(`/project/${projectId}/deviations/data`);
            const data = await res.json();
            const deviations = data.deviations || [];
            deviations.forEach((d) => {
                const opt = document.createElement("option");
                opt.value = d.deviation_id;
                opt.textContent = d.title;
                deviationSelect.appendChild(opt);
            });
        } catch (err) {
            console.error("deviations load failed", err);
        }
    };

    const handleForm = () => {
        const form = document.getElementById("globalTimeForm");
        if (!form) return;
        ensureDate(form.entry_date);

        const projectSelect = document.getElementById("time-project");
        if (projectSelect) {
            const savedProject = localStorage.getItem(PROJECT_STORAGE_KEY);
            if (savedProject && [...projectSelect.options].some((o) => o.value === savedProject)) {
                projectSelect.value = savedProject;
                populateTasks(savedProject);
                populateDeviations(savedProject);
            }
            projectSelect.addEventListener("change", (e) => {
                const val = e.target.value;
                if (val) {
                    localStorage.setItem(PROJECT_STORAGE_KEY, val);
                } else {
                    localStorage.removeItem(PROJECT_STORAGE_KEY);
                }
                populateTasks(val);
                populateDeviations(val);
            });
        }

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice();

            if (!form.project_id.value) {
                setNotice("Valj projekt for att spara tid.");
                return;
            }

            const payload = {
                project_id: form.project_id.value,
                entry_date: form.entry_date.value,
                hours: form.hours.value,
                task_id: form.task_id.value,
                deviation_id: form.deviation_id?.value,
                notes: form.notes.value,
            };

            try {
            const res = await fetch("/time-entries", {
                method: "POST",
                headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                body: JSON.stringify(payload),
            });
                const data = await res.json();
                if (!res.ok) {
                    setNotice(data.message || "Kunde inte spara tiden.");
                    return;
                }
                window.location.reload();
            } catch (err) {
                console.error(err);
                setNotice("Ett fel uppstod.");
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
                    const res = await fetch(`/time-entries/${entryId}`, {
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

    const initCalendar = () => {
        const container = document.getElementById("timeCalendar");
        if (!container) return;
        const titleEl = document.getElementById("timeCalendarTitle");
        const gridEl = document.getElementById("timeCalendarGrid");
        const weekdaysEl = document.getElementById("timeCalendarWeekdays");
        const selectedEl = document.getElementById("timeCalendarSelected");
        const prevBtn = container.querySelector("[data-cal-prev]");
        const nextBtn = container.querySelector("[data-cal-next]");
        const todayBtn = container.querySelector("[data-cal-today]");

        const hasEntry = new Set(entries.map((e) => e.entry_date));
        const weekdayLabels = ["M", "T", "O", "T", "F", "L", "S"];
        weekdaysEl.innerHTML = weekdayLabels.map((d) => `<span>${d}</span>`).join("");

        const parseDate = (val) => {
            const d = val ? new Date(val) : new Date();
            if (Number.isNaN(d.getTime())) return new Date();
            return d;
        };

        let current = new Date();
        current.setDate(1);
        let selectedDate = parseDate(document.querySelector('input[name="entry_date"]')?.value);

        const formatDate = (d) => {
            const yr = d.getFullYear();
            const mo = String(d.getMonth() + 1).padStart(2, "0");
            const da = String(d.getDate()).padStart(2, "0");
            return `${yr}-${mo}-${da}`;
        };

        const setSelectedText = (d) => {
            if (selectedEl) selectedEl.textContent = `Valt datum: ${formatDate(d)}`;
        };

        const render = () => {
            if (titleEl) {
                const months = ["Jan", "Feb", "Mar", "Apr", "Maj", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dec"];
                titleEl.textContent = `${months[current.getMonth()]} ${current.getFullYear()}`;
            }

            const today = new Date();
            today.setHours(0, 0, 0, 0);

            const firstDay = new Date(current);
            const startWeekday = (firstDay.getDay() + 6) % 7; // Monday=0
            const daysInMonth = new Date(current.getFullYear(), current.getMonth() + 1, 0).getDate();

            gridEl.innerHTML = "";

            const prevMonthDays = startWeekday;
            const prevMonthDate = new Date(current.getFullYear(), current.getMonth(), 0);
            const prevMonthTotal = prevMonthDate.getDate();

            const createDay = (dayNum, dateObj, muted) => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "logbook-calendar__day";
                if (muted) btn.classList.add("logbook-calendar__day--muted");
                if (formatDate(dateObj) === formatDate(today)) btn.classList.add("logbook-calendar__day--today");
                if (formatDate(dateObj) === formatDate(selectedDate)) btn.classList.add("logbook-calendar__day--selected");
                if (hasEntry.has(formatDate(dateObj))) btn.classList.add("logbook-calendar__day--has-entry");
                btn.textContent = String(dayNum);
                btn.addEventListener("click", () => {
                    selectedDate = new Date(dateObj);
                    const input = document.querySelector('input[name="entry_date"]');
                    if (input) input.value = formatDate(selectedDate);
                    setSelectedText(selectedDate);
                    render();
                });
                return btn;
            };

            for (let i = prevMonthDays; i > 0; i--) {
                const dayNum = prevMonthTotal - i + 1;
                const dateObj = new Date(current.getFullYear(), current.getMonth() - 1, dayNum);
                gridEl.appendChild(createDay(dayNum, dateObj, true));
            }

            for (let d = 1; d <= daysInMonth; d++) {
                const dateObj = new Date(current.getFullYear(), current.getMonth(), d);
                gridEl.appendChild(createDay(d, dateObj, false));
            }

            const cells = gridEl.children.length;
            const remainder = cells % 7;
            if (remainder !== 0) {
                const extra = 7 - remainder;
                for (let d = 1; d <= extra; d++) {
                    const dateObj = new Date(current.getFullYear(), current.getMonth() + 1, d);
                    gridEl.appendChild(createDay(d, dateObj, true));
                }
            }

            setSelectedText(selectedDate);
        };

        prevBtn?.addEventListener("click", () => {
            current.setMonth(current.getMonth() - 1);
            render();
        });
        nextBtn?.addEventListener("click", () => {
            current.setMonth(current.getMonth() + 1);
            render();
        });
        todayBtn?.addEventListener("click", () => {
            const today = new Date();
            today.setHours(0, 0, 0, 0);
            current = new Date(today.getFullYear(), today.getMonth(), 1);
            selectedDate = new Date(today);
            const input = document.querySelector('input[name="entry_date"]');
            if (input) input.value = formatDate(selectedDate);
            setSelectedText(selectedDate);
            render();
        });

        render();
    };

    function initTimeEntries(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "time_entries", null);
        if (ctx) {
            state = ctx;
            entries = ctx.entries || [];
        }
        handleForm();
        handleDeletes();
        initCalendar();
    }

    const boot = () => initTimeEntries(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"time_entries\"]')) return;
        initTimeEntries(root);
    });
})();
