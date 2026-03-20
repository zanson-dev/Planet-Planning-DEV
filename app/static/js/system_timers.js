(() => {
    const selectAll = (root, sel) => Array.from(root.querySelectorAll(sel));
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const getRowState = (row) => {
        const allDay = row.querySelector('input[name="all_day"]')?.checked || false;
        const windowStart = row.querySelector('input[name="window_start"]')?.value || "";
        const windowEnd = row.querySelector('input[name="window_end"]')?.value || "";
        const isEnabled = row.querySelector('input[name="is_enabled"]')?.checked || false;
        const days = selectAll(row, 'input[name="days"]:checked').map((el) => parseInt(el.value, 10));
        return { allDay, windowStart, windowEnd, isEnabled, days };
    };

    const setRowState = (row, state) => {
        const allDayInput = row.querySelector('input[name="all_day"]');
        const startInput = row.querySelector('input[name="window_start"]');
        const endInput = row.querySelector('input[name="window_end"]');
        const enabledInput = row.querySelector('input[name="is_enabled"]');
        if (allDayInput) allDayInput.checked = !!state.allDay;
        if (startInput) startInput.value = state.windowStart || "";
        if (endInput) endInput.value = state.windowEnd || "";
        if (enabledInput) enabledInput.checked = !!state.isEnabled;
        selectAll(row, 'input[name="days"]').forEach((el) => {
            el.checked = (state.days || []).includes(parseInt(el.value, 10));
        });
        toggleTimeInputs(row, !!state.allDay);
    };

    const toggleTimeInputs = (row, allDay) => {
        selectAll(row, 'input[name="window_start"], input[name="window_end"]').forEach((el) => {
            el.disabled = allDay;
        });
    };

    const setDirty = (row, dirty) => {
        row.dataset.dirty = dirty ? "true" : "false";
        const saveBtn = row.querySelector("[data-save]");
        if (saveBtn) saveBtn.disabled = !dirty;
    };

    const setNote = (row, msg, isError = false) => {
        const noteEl = row.querySelector("[data-row-note]");
        if (!noteEl) return;
        noteEl.textContent = msg || "";
        noteEl.style.color = isError ? "#fbbf24" : "#9ca3af";
    };

    const updateStatus = (row, timer) => {
        const statusEl = row.querySelector("[data-status-text]");
        if (!statusEl || !timer) return;
        if (!timer.is_enabled) {
            statusEl.textContent = "Disabled";
            return;
        }
        statusEl.textContent = timer.allowed_now ? "Allowed now" : "Outside window";
    };

    const initRow = (row) => {
        const initialState = getRowState(row);
        row.dataset.initial = JSON.stringify(initialState);
        setDirty(row, false);

        const allDayInput = row.querySelector('input[name="all_day"]');
        allDayInput?.addEventListener("change", () => {
            toggleTimeInputs(row, allDayInput.checked);
            setDirty(row, true);
        });

        selectAll(row, "input, select").forEach((el) => {
            el.addEventListener("change", () => setDirty(row, true));
        });

        row.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNote(row, "");
            const jobKey = row.dataset.jobKey;
            if (!jobKey) return;

            const state = getRowState(row);
            if (!state.allDay) {
                if (!state.windowStart || !state.windowEnd) {
                    setNote(row, "Set both start and end times.", true);
                    return;
                }
            }

            const payload = {
                all_day: state.allDay,
                window_start: state.windowStart,
                window_end: state.windowEnd,
                is_enabled: state.isEnabled,
                days: state.days,
            };

            try {
                const res = await fetch(`/system/api/timers/${encodeURIComponent(jobKey)}`, {
                    method: "PATCH",
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify(payload),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNote(row, data.message || "Failed to save.", true);
                    return;
                }
                setNote(row, "Saved.");
                setDirty(row, false);
                if (data.timer) {
                    setRowState(row, {
                        allDay: !data.timer.window_start && !data.timer.window_end,
                        windowStart: data.timer.window_start || "",
                        windowEnd: data.timer.window_end || "",
                        isEnabled: !!data.timer.is_enabled,
                        days: data.timer.days_list || [],
                    });
                    updateStatus(row, data.timer);
                    row.dataset.initial = JSON.stringify(getRowState(row));
                }
            } catch (err) {
                console.error(err);
                setNote(row, "Failed to save.", true);
            }
        });

        row.querySelector("[data-reset]")?.addEventListener("click", () => {
            const raw = row.dataset.initial;
            if (!raw) return;
            try {
                const state = JSON.parse(raw);
                setRowState(row, state);
                setDirty(row, false);
                setNote(row, "");
            } catch (err) {
                console.error(err);
            }
        });
    };

    const init = (root) => {
        const host = root.querySelector("[data-system-timers]");
        if (!host) return;
        selectAll(host, ".system-timers-row").forEach(initRow);
        host.querySelector("[data-refresh]")?.addEventListener("click", () => {
            window.location.reload();
        });
    };

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        init(e.detail?.root || document);
    });

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => init(document));
    } else {
        init(document);
    }
})();
