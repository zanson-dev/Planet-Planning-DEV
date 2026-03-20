(function () {
    const data = window.GANTT_DATA || {};
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };
    const projectId = data.projectId;
    const ganttEl = document.getElementById("gantt");
    const noticeEl = document.getElementById("ganttNotice");
    const taskForm = document.getElementById("ganttTaskForm");
    const resetTaskFormBtn = document.getElementById("resetTaskForm");
    const openTaskFormBtn = document.getElementById("openTaskForm");
    const collapseTaskFormBtn = document.getElementById("collapseTaskForm");
    const taskFormPanel = document.getElementById("taskFormPanel");
    const editModal = document.getElementById("ganttEditModal");
    const editForm = document.getElementById("editTaskForm");
    const editCloseBtn = document.getElementById("ganttEditClose");
    const editCancelBtn = document.getElementById("editTaskCancel");
    const editDeleteBtn = document.getElementById("editTaskDelete");
    const orderNameBox = document.getElementById("orderNameBox");
    const summaryEls = {
        total: document.getElementById("summary-total"),
        done: document.getElementById("summary-done"),
        in_progress: document.getElementById("summary-progress"),
        not_started: document.getElementById("summary-not-started"),
        delayed: document.getElementById("summary-delayed"),
    };

    let tasks = [];
    let currentMode = "Week";
    let ganttInstance = null;
    let noticeTimer = null;
    let barMenuEl = null;
    let barMenuTaskId = null;
    let barMenuBound = false;
    const MODE_STORAGE_KEY = "ganttViewMode";
    const BAR_STYLE_KEY = "ganttBarStyles";
    let barStyles = {};

    // Date helpers
    const MS_PER_DAY = 24 * 60 * 60 * 1000;
    function parseDate(value) {
        if (!value) return null;
        const d = new Date(`${value}T00:00:00`);
        return Number.isNaN(d.getTime()) ? null : d;
    }
    function formatDate(date) {
        if (!(date instanceof Date)) return "";
        return date.toISOString().slice(0, 10);
    }
    function isWeekend(date) {
        const day = date.getDay();
        return day === 0 || day === 6;
    }
    function addDaysWithSkip(startStr, days, skipWeekends) {
        const start = parseDate(startStr);
        let duration = Number(days);
        if (!start || Number.isNaN(duration) || duration <= 0) return "";
        let current = new Date(start);
        let remaining = Math.max(0, Math.floor(duration) - 1);
        while (remaining > 0) {
            current.setDate(current.getDate() + 1);
            if (skipWeekends && isWeekend(current)) {
                continue;
            }
            remaining -= 1;
        }
        return formatDate(current);
    }
    function dayDiffInclusive(startStr, endStr) {
        const s = parseDate(startStr);
        const e = parseDate(endStr);
        if (!s || !e) return "";
        const diff = Math.round((e - s) / MS_PER_DAY) + 1;
        return diff > 0 ? diff : "";
    }

    function normalizeDate(value) {
        if (!value) return "";
        if (typeof value === "string") {
            const trimmed = value.trim();
            const datePart = trimmed.includes(" ") ? trimmed.split(" ")[0] : trimmed;
            if (/^\d{4}-\d{2}-\d{2}$/.test(datePart)) {
                return datePart;
            }
        }
        const d = new Date(value);
        if (Number.isNaN(d.getTime())) return "";
        return d.toISOString().slice(0, 10);
    }

    function normalizeTask(task) {
        if (!task) return {};
        const idVal = task.id;
        const numericId = Number(idVal);
        const safeId = Number.isNaN(numericId) ? String(idVal) : numericId;
        const isSub = Boolean(task.is_subheader) || task.dependencies === "__subheader__";
        const startDate = normalizeDate(task.start) || formatDate(new Date());
        const endDate = normalizeDate(task.end) || startDate;
        return {
            id: safeId,
            project_id: task.project_id,
            name: task.name || "Ny aktivitet",
            start: startDate,
            end: endDate,
            progress: Number.isNaN(Number(task.progress)) ? 0 : Number(task.progress),
            assignee: task.assignee || "",
            dependencies: "",
            notes: task.notes || "",
            color: task.color || "#3b82f6",
            budget_category_id: task.budget_category_id || null,
            isBudget: Boolean(task.is_budget),
            readonly: Boolean(task.is_budget),
            sort_order: task.sort_order,
            duration: isSub ? 1 : dayDiffInclusive(startDate, endDate),
            isSubheader: isSub,
        };
    }

    tasks = (data.tasks || []).map(normalizeTask);

    function formatDateValue(value) {
        if (value instanceof Date) {
            return value.toISOString().slice(0, 10);
        }
        return normalizeDate(value);
    }

    function setNotice(message, type = "info") {
        if (!noticeEl) return;
        noticeEl.textContent = message;
        noticeEl.classList.toggle("gantt-notice--error", type === "error");
        noticeEl.hidden = false;
        if (noticeTimer) {
            clearTimeout(noticeTimer);
        }
        noticeTimer = setTimeout(() => {
            noticeEl.hidden = true;
        }, 3200);
    }

    function renderSummary(summary) {
        if (!summary) return;
        summaryEls.total && (summaryEls.total.textContent = summary.total ?? 0);
        summaryEls.done && (summaryEls.done.textContent = summary.done ?? 0);
        summaryEls.in_progress && (summaryEls.in_progress.textContent = summary.in_progress ?? 0);
        summaryEls.not_started && (summaryEls.not_started.textContent = summary.not_started ?? 0);
        summaryEls.delayed && (summaryEls.delayed.textContent = summary.delayed ?? 0);
    }

    function loadBarStyles() {
        if (typeof localStorage === "undefined") return;
        try {
            const raw = localStorage.getItem(BAR_STYLE_KEY);
            if (!raw) return;
            const parsed = JSON.parse(raw);
            if (parsed && typeof parsed === "object") {
                barStyles = parsed;
            }
        } catch (err) {
            // ignore corrupted styles
        }
    }

    function saveBarStyles() {
        if (typeof localStorage === "undefined") return;
        try {
            localStorage.setItem(BAR_STYLE_KEY, JSON.stringify(barStyles));
        } catch (err) {
            // ignore
        }
    }

    function loadViewMode() {
        const saved = typeof localStorage !== "undefined" ? localStorage.getItem(MODE_STORAGE_KEY) : null;
        if (saved) {
            currentMode = saved;
        }
    }

    function saveViewMode(mode) {
        if (typeof localStorage !== "undefined") {
            localStorage.setItem(MODE_STORAGE_KEY, mode);
        }
    }

    function popupHtml(task) {
        const assignee = task.assignee || "Ingen";
        return `
            <div class="gantt-popup">
                <div class="gantt-popup__title">${task.name}</div>
                <div class="gantt-popup__row">Datum: ${task.start} - ${task.end}</div>
                <div class="gantt-popup__row">Progress: ${Math.round(task.progress)}%</div>
                <div class="gantt-popup__row">Ansvarig: ${assignee}</div>
            </div>
        `;
    }

    function toGanttTask(task, visibleIds) {
        if (!task || !task.start || !task.end) return null;
        const isSub = task.isSubheader || task.dependencies === "__subheader__";
        const depsStr = "";
        return {
            id: task.id,
            name: task.name,
            start: task.start,
            end: task.end,
            progress: isSub ? 0 : task.progress,
            dependencies: depsStr,
            assignee: task.assignee,
            custom_class: `gantt-color-${task.id}`,
        };
    }

    function hexToRgba(hex, alpha = 0.6) {
        if (!hex) return `rgba(59, 130, 246, ${alpha})`; // fallback #3b82f6
        const cleaned = hex.replace("#", "");
        const isShort = cleaned.length === 3;
        const full = isShort
            ? cleaned
                  .split("")
                  .map((c) => c + c)
                  .join("")
            : cleaned.padEnd(6, "0");
        const int = parseInt(full.slice(0, 6), 16);
        const r = (int >> 16) & 255;
        const g = (int >> 8) & 255;
        const b = int & 255;
        return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }

    function applyBarColors() {
        const styleId = "gantt-bar-colors";
        let styleEl = document.getElementById(styleId);
        if (!styleEl) {
            styleEl = document.createElement("style");
            styleEl.id = styleId;
            document.head.appendChild(styleEl);
        }
        styleEl.textContent = tasks
            .map((t) => {
                const bar = t.color || "#3b82f6";
                const progress = hexToRgba(t.color, 0.55);
                return `
.gantt .bar-wrapper.gantt-color-${t.id} .bar { fill: ${bar} !important; stroke: ${bar} !important; }
.gantt .bar.gantt-color-${t.id} { fill: ${bar} !important; stroke: ${bar} !important; }
.gantt .bar-wrapper.gantt-color-${t.id} .bar-progress { fill: ${progress} !important; stroke: ${progress} !important; }
.gantt .bar-progress.gantt-color-${t.id} { fill: ${progress} !important; stroke: ${progress} !important; }
`;
            })
            .join("\n");
    }

    function applySubheaderClasses() {
        if (!ganttEl) return;
        tasks
            .filter((t) => t.isSubheader || t.dependencies === "__subheader__")
            .forEach((t) => {
                const wrapper = ganttEl.querySelector(`.bar-wrapper[data-id="${t.id}"]`);
                if (wrapper) {
                    wrapper.classList.add("gantt-subheader");
                }
            });
    }

    function applyBarStyles() {
        if (!ganttEl) return;
        Object.entries(barStyles).forEach(([id, style]) => {
            const label = ganttEl.querySelector(`.bar-wrapper[data-id="${id}"] .bar-label`);
            const rowInput = document.querySelector(`.gantt-order__item[data-id="${id}"] .gantt-order__name-input`);
            if (label) {
                label.style.fontWeight = style.weight || "";
                label.style.fontStyle = style.italic ? "italic" : "normal";
                label.style.textDecoration = style.underline ? "underline" : "none";
                if (style.align) {
                    label.setAttribute("text-anchor", style.align);
                    if (style.align === "start") {
                        label.setAttribute("x", parseFloat(label.getAttribute("x") || "0") - 14);
                    } else if (style.align === "end") {
                        label.setAttribute("x", parseFloat(label.getAttribute("x") || "0") + 14);
                    } else {
                        label.removeAttribute("x");
                    }
                } else {
                    label.removeAttribute("text-anchor");
                    label.removeAttribute("x");
                }
            }
            if (rowInput) {
                rowInput.style.fontWeight = style.weight || "";
                rowInput.style.fontStyle = style.italic ? "italic" : "normal";
                rowInput.style.textDecoration = style.underline ? "underline" : "none";
                if (style.align === "start") rowInput.style.textAlign = "left";
                else if (style.align === "middle") rowInput.style.textAlign = "center";
                else if (style.align === "end") rowInput.style.textAlign = "right";
                else rowInput.style.textAlign = "";
            }
        });
    }

    function buildParentMap(list) {
        const map = new Map();
        let currentParent = null;
        list.forEach((t) => {
            if (t.isSubheader || t.dependencies === "__subheader__") {
                currentParent = String(t.id);
            } else if (currentParent) {
                map.set(String(t.id), currentParent);
            }
        });
        return map;
    }

    function ensureBarMenu() {
        if (barMenuEl) return barMenuEl;
        const menu = document.createElement("div");
        menu.className = "gantt-bar-menu";
        menu.id = "ganttBarMenu";
        menu.hidden = true;
        menu.setAttribute("draggable", "false");
        menu.innerHTML = `
            <div class="gantt-bar-menu__drag" id="barMenuDragHandle">⋮</div>
            <label class="gantt-bar-menu__row">
                <span>Färg</span>
                <input type="color" id="barMenuColor" value="#3b82f6" />
            </label>
                <label class="gantt-bar-menu__row">
                    <span>Vikt</span>
                    <select id="barMenuWeight">
                        <option value="">Standard</option>
                        <option value="500">Medium</option>
                        <option value="600">Semibold</option>
                        <option value="700">Bold</option>
                    </select>
                </label>
                <label class="gantt-bar-menu__row">
                    <span>Textposition</span>
                    <select id="barMenuAlign">
                        <option value="">Standard</option>
                        <option value="start">Vänster</option>
                        <option value="middle">Mitten</option>
                        <option value="end">Höger</option>
                    </select>
                </label>
                <div class="gantt-bar-menu__row gantt-bar-menu__row--inline">
                    <label><input type="checkbox" id="barMenuItalic" /> Kursiv</label>
                    <label><input type="checkbox" id="barMenuUnderline" /> Understruken</label>
                </div>
                <div class="gantt-bar-menu__actions">
                <button type="button" id="barMenuSave" class="gantt-bar-menu__btn">Spara</button>
                <button type="button" id="barMenuCancel" class="gantt-bar-menu__btn gantt-bar-menu__btn--ghost">Avbryt</button>
            </div>
        `;
        document.body.appendChild(menu);
        const saveBtn = menu.querySelector("#barMenuSave");
        const cancelBtn = menu.querySelector("#barMenuCancel");
        const colorInput = menu.querySelector("#barMenuColor");
        const weightInput = menu.querySelector("#barMenuWeight");
        const italicInput = menu.querySelector("#barMenuItalic");
        const underlineInput = menu.querySelector("#barMenuUnderline");
        const alignInput = menu.querySelector("#barMenuAlign");
        const dragHandle = menu.querySelector("#barMenuDragHandle");
        const hide = () => {
            menu.hidden = true;
            menu.style.display = "none";
            barMenuTaskId = null;
            isDraggingMenu = false;
        };
        saveBtn.addEventListener("click", async () => {
            const id = barMenuTaskId;
            if (!id) return;
            const payload = { color: colorInput.value || "#3b82f6" };
            try {
                await updateTask(id, payload, false);
                barStyles[id] = {
                    weight: weightInput.value || "",
                    italic: !!italicInput.checked,
                    underline: !!underlineInput.checked,
                    align: alignInput.value || "",
                };
                saveBarStyles();
                renderGantt();
                renderOrderList();
            } catch (err) {
                setNotice(err.message || "Misslyckades att spara", "error");
            } finally {
                hide();
            }
        });
        cancelBtn.addEventListener("click", hide);
        document.addEventListener("pointerdown", (e) => {
            if (!menu.hidden && !menu.contains(e.target)) {
                hide();
            }
        });
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && !menu.hidden) {
                hide();
            }
        });
        if (dragHandle) {
            dragHandle.addEventListener("mousedown", startBarMenuDrag);
            dragHandle.addEventListener("touchstart", startBarMenuDrag);
        }
        barMenuEl = menu;
        return menu;
    }

    let isDraggingMenu = false;
    let dragMenuOffset = { x: 0, y: 0 };
    function startBarMenuDrag(e) {
        if (!barMenuEl || barMenuEl.hidden) return;
        e.preventDefault();
        isDraggingMenu = true;
        const rect = barMenuEl.getBoundingClientRect();
        const clientX = e.touches ? e.touches[0].clientX : e.clientX;
        const clientY = e.touches ? e.touches[0].clientY : e.clientY;
        dragMenuOffset = { x: clientX - rect.left, y: clientY - rect.top };
        document.addEventListener("mousemove", moveBarMenu);
        document.addEventListener("mouseup", stopBarMenuDrag);
        document.addEventListener("touchmove", moveBarMenu, { passive: false });
        document.addEventListener("touchend", stopBarMenuDrag);
    }
    function moveBarMenu(e) {
        if (!isDraggingMenu || !barMenuEl) return;
        const clientX = e.touches ? e.touches[0].clientX : e.clientX;
        const clientY = e.touches ? e.touches[0].clientY : e.clientY;
        barMenuEl.style.left = `${clientX - dragMenuOffset.x}px`;
        barMenuEl.style.top = `${clientY - dragMenuOffset.y}px`;
    }
    function stopBarMenuDrag() {
        isDraggingMenu = false;
        document.removeEventListener("mousemove", moveBarMenu);
        document.removeEventListener("mouseup", stopBarMenuDrag);
        document.removeEventListener("touchmove", moveBarMenu);
        document.removeEventListener("touchend", stopBarMenuDrag);
    }

    function showBarMenu(taskId, pageX, pageY) {
        const menu = ensureBarMenu();
        const task = tasks.find((t) => String(t.id) === String(taskId));
        if (!task) return;
        barMenuTaskId = taskId;
        const colorInput = menu.querySelector("#barMenuColor");
        const weightInput = menu.querySelector("#barMenuWeight");
        const italicInput = menu.querySelector("#barMenuItalic");
        const underlineInput = menu.querySelector("#barMenuUnderline");
        const alignInput = menu.querySelector("#barMenuAlign");
        const styles = barStyles[String(taskId)] || {};
        if (colorInput) colorInput.value = task.color || "#3b82f6";
        if (weightInput) weightInput.value = styles.weight || "";
        if (italicInput) italicInput.checked = !!styles.italic;
        if (underlineInput) underlineInput.checked = !!styles.underline;
        if (alignInput) alignInput.value = styles.align || "";
        menu.style.left = `${pageX}px`;
        menu.style.top = `${pageY}px`;
        menu.hidden = false;
        menu.style.display = "grid";
        colorInput && colorInput.focus();
    }

    function bindBarContextMenu() {
        if (!ganttEl || barMenuBound) return;
        ganttEl.addEventListener(
            "contextmenu",
            (e) => {
                const bar = e.target.closest("[data-id]");
                const id = bar ? bar.dataset.id : null;
                if (!id) return;
                e.preventDefault();
                showBarMenu(id, e.pageX, e.pageY);
            },
            true
        );
        barMenuBound = true;
    }

    function getVisibleGanttData() {
        const parentMap = buildParentMap(tasks);
        const visibleTasks = tasks.filter((t) => {
            const parentId = parentMap.get(String(t.id));
            if (parentId && collapsedSubheaders.has(parentId)) return false;
            return true;
        });
        const visibleIds = new Set(visibleTasks.map((t) => String(t.id)));
        const ganttData = visibleTasks.map((t) => toGanttTask(t, visibleIds)).filter(Boolean);
        return ganttData;
    }

    function renderGantt() {
        if (!ganttEl) return;
        const scrollTargets = [ganttEl, ganttEl.querySelector(".gantt-container"), ganttEl.querySelector(".gantt")].filter(Boolean);
        const prevScroll = scrollTargets.map((el) => ({ el, x: el.scrollLeft, y: el.scrollTop }));
        const ganttData = getVisibleGanttData();
        if (!ganttData.length) {
            ganttEl.innerHTML =
                '<div class="gantt-empty">Lagg till minst en aktivitet for att se tidsplanen.</div>';
            ganttInstance = null;
            return;
        }

        ganttEl.innerHTML = "";
        ganttInstance = new Gantt("#gantt", ganttData, {
            view_mode: currentMode,
            date_format: "YYYY-MM-DD",
            draggable: true,
            on_click: () => {},
            on_date_change: (task, start, end) => handleDateChange(task.id, start, end),
            on_progress_change: (task, progress) => handleProgressChange(task.id, progress),
            custom_popup_html: (task) => popupHtml(task),
        });
        applyBarColors();
        applySubheaderClasses();
        stickGanttHeader();
        bindBarContextMenu();
        applyBarStyles();
        const restoreScroll = () => {
            prevScroll.forEach(({ el, x, y }) => {
                el.scrollLeft = x;
                el.scrollTop = y;
            });
        };
        restoreScroll();
        requestAnimationFrame(restoreScroll);
        setTimeout(restoreScroll, 0);
        setTimeout(restoreScroll, 50);
    }

    async function createTask(payload, insertAt = null) {
        const res = await fetch(`/project/${projectId}/schedule/tasks`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
            body: JSON.stringify(payload),
        });
        const json = await res.json();
        if (!res.ok) {
            throw new Error(json.message || "Kunde inte spara aktiviteten");
        }
        const created = normalizeTask(json.task);
        tasks.push(created);
        if (Number.isInteger(insertAt)) {
            const idx = Math.max(0, Math.min(tasks.length - 1, insertAt));
            const pos = tasks.findIndex((x) => x.id === created.id);
            if (pos > -1) {
                const copy = tasks.slice();
                const [row] = copy.splice(pos, 1);
                copy.splice(idx, 0, row);
                tasks = copy;
                const orderIds = tasks.map((t) => String(t.id));
                persistOrder(orderIds).catch((err) => {
                    setNotice(err.message || "Kunde inte spara ordning", "error");
                });
            }
        }
        renderSummary(json.summary);
        renderGantt();
        renderOrderList();
        setNotice("Aktivitet sparad.");
    }

    async function updateTask(id, payload, shouldRender = true) {
        const res = await fetch(`/project/schedule/tasks/${id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
            body: JSON.stringify(payload),
        });
        const json = await res.json();
        if (!res.ok) {
            throw new Error(json.message || "Kunde inte uppdatera aktiviteten");
        }
        const updated = normalizeTask(json.task);
        tasks = tasks.map((t) => (t.id === updated.id ? updated : t));
        if (json.summary) {
            renderSummary(json.summary);
        }
        if (shouldRender) {
            renderGantt();
        }
        return updated;
    }

    async function deleteTask(id) {
        const res = await fetch(`/project/schedule/tasks/${id}`, {
            method: "DELETE",
            headers: { "X-CSRF-Token": csrfToken() },
        });
        const json = await res.json();
        if (!res.ok) {
            throw new Error(json.message || "Kunde inte ta bort aktiviteten");
        }
        tasks = tasks.filter((t) => t.id !== id);
        if (json.summary) {
            renderSummary(json.summary);
        }
        renderGantt();
        setNotice("Aktivitet borttagen.");
    }

    function handleDateChange(id, start, end) {
        const t = tasks.find((x) => String(x.id) === String(id));
        const payload = { start: formatDateValue(start), end: formatDateValue(end) };
        if (t && (t.isSubheader || t.dependencies === "__subheader__")) {
            payload.end = payload.start;
            payload.duration = 1;
        }
        pendingDragUpdate = { id, payload };
        const commit = () => {
            const pending = pendingDragUpdate;
            pendingDragUpdate = null;
            if (!pending) return;
            updateTask(pending.id, pending.payload, false)
                .then(() => {
                    if (ganttInstance) {
                        const scrollTargets = [
                            ganttEl,
                            ganttEl.querySelector(".gantt-container"),
                            ganttEl.querySelector(".gantt"),
                        ].filter(Boolean);
                        const prevScroll = scrollTargets.map((el) => ({
                            el,
                            x: el.scrollLeft,
                            y: el.scrollTop,
                        }));
                        ganttInstance.refresh(getVisibleGanttData());
                        applyBarColors();
                        applySubheaderClasses();
                        applyBarStyles();
                        stickGanttHeader();
                        const restoreScroll = () => {
                            prevScroll.forEach(({ el, x, y }) => {
                                el.scrollLeft = x;
                                el.scrollTop = y;
                            });
                        };
                        restoreScroll();
                        requestAnimationFrame(restoreScroll);
                        setTimeout(restoreScroll, 0);
                        setTimeout(restoreScroll, 50);
                    } else {
                        renderGantt();
                    }
                    renderOrderList();
                })
                .catch((err) => {
                    setNotice(err.message, "error");
                    renderGantt();
                });
        };
        document.addEventListener("mouseup", commit, { once: true });
        document.addEventListener("touchend", commit, { once: true });
    }

    function handleProgressChange(id, progress) {
        const t = tasks.find((x) => String(x.id) === String(id));
        if (t && t.isBudget) {
            setNotice("Budgetrader ar informationsbars och kan inte andras.", "error");
            renderGantt();
            return;
        }
        updateTask(id, { progress }, false)
            .catch((err) => {
                setNotice(err.message, "error");
                renderGantt();
            });
    }

    function openEditModal(taskId) {
        if (!editModal || !editForm) return;
        const task = tasks.find((t) => String(t.id) === String(taskId));
        if (!task) return;
        if (task.isBudget) {
            setNotice("Budgetrader visas endast for referens.", "error");
            return;
        }

        editForm.querySelector("#edit-id").value = task.id;
        editForm.querySelector("#edit-name").value = task.name;
        editForm.querySelector("#edit-start").value = task.start;
        editForm.querySelector("#edit-end").value = task.end;
        const durField = editForm.querySelector("#edit-duration");
        if (durField) {
            durField.value = task.duration || dayDiffInclusive(task.start, task.end) || "";
        }
        const skipField = editForm.querySelector("#edit-skip-weekends");
        if (skipField) {
            skipField.checked = false;
        }
        editForm.querySelector("#edit-progress").value = task.progress;
        editForm.querySelector("#edit-assignee").value = task.assignee;
        editForm.querySelector("#edit-color").value = task.color;
        editForm.querySelector("#edit-dependencies").value = task.dependencies;

        editModal.classList.remove("modal--hidden");
    }

    function closeEditModal() {
        if (!editModal) return;
        editModal.classList.add("modal--hidden");
    }

    function bindCreateForm() {
        if (!taskForm) return;
        const createWrap = document.getElementById("ganttOrderCreate");
        const addBtn = document.getElementById("ganttOrderAddBtn");
        openCreateForm = () => {
            if (!createWrap) return;
            const isHidden = createWrap.hasAttribute("hidden");
            if (isHidden) {
                createWrap.removeAttribute("hidden");
                const nameField = taskForm.querySelector('input[name="name"]');
                nameField && nameField.focus();
                addBtn && (addBtn.textContent = "−");
            }
        };
        if (addBtn && createWrap) {
            addBtn.addEventListener("click", () => {
                const isHidden = createWrap.hasAttribute("hidden");
                if (isHidden) {
                    createWrap.removeAttribute("hidden");
                    const nameField = taskForm.querySelector('input[name="name"]');
                    nameField && nameField.focus();
                    addBtn.textContent = "×";
                } else {
                    createWrap.setAttribute("hidden", "hidden");
                    addBtn.textContent = "+";
                }
            });
        }
        const durationInput = taskForm.querySelector('input[name="duration"]');
        const skipInput = taskForm.querySelector("#create-skip-weekends");
        const startInput = taskForm.querySelector('input[name="start"]');
        const endInput = taskForm.querySelector('input[name="end"]');

        const setDefaultDates = () => {
            const today = formatDate(new Date());
            if (startInput && !startInput.value) startInput.value = today;
            if (endInput && !endInput.value) endInput.value = today;
        };
        setDefaultDates();

        const syncEnd = () => {
            if (!durationInput || !startInput || !endInput) return;
            const startVal = startInput.value;
            const durVal = durationInput.value;
            const skip = !!(skipInput && skipInput.checked);
            if (startVal && durVal) {
                const newEnd = addDaysWithSkip(startVal, durVal, skip);
                if (newEnd) endInput.value = newEnd;
            }
        };
        startInput && startInput.addEventListener("change", syncEnd);
        durationInput && durationInput.addEventListener("input", syncEnd);
        skipInput && skipInput.addEventListener("change", syncEnd);

        taskForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const formData = new FormData(taskForm);
            const startVal = formData.get("start");
            let endVal = formData.get("end");
            const durationVal = formData.get("duration");
            const skip = !!formData.get("skip_weekends");
            if (startVal && durationVal && !endVal) {
                const calcEnd = addDaysWithSkip(startVal, durationVal, skip);
                if (calcEnd) endVal = calcEnd;
            }
            const payload = {
                name: formData.get("name"),
                start: startVal,
                end: endVal || formData.get("end"),
                progress: formData.get("progress"),
                assignee: formData.get("assignee"),
                color: formData.get("color"),
                dependencies: formData.get("dependencies"),
            };
            if (pendingInsertType === "subheader") {
                payload.dependencies = "__subheader__";
                payload.progress = 0;
                payload.assignee = "";
                payload.duration = durationVal || 1;
                if (startVal) {
                    payload.end = startVal;
                }
            }
            try {
                await createTask(payload, pendingInsertIndex);
                taskForm.reset();
                setDefaultDates();
                const colorInput = taskForm.querySelector('input[name="color"]');
                if (colorInput) colorInput.value = "#3b82f6";
                if (createWrap) {
                    createWrap.setAttribute("hidden", "hidden");
                    if (addBtn) addBtn.textContent = "+";
                }
                pendingInsertIndex = null;
                pendingInsertType = "task";
            } catch (err) {
                setNotice(err.message, "error");
            }
        });

        resetTaskFormBtn &&
            resetTaskFormBtn.addEventListener("click", () => {
                taskForm.reset();
                setDefaultDates();
            });

        if (openTaskFormBtn) {
            openTaskFormBtn.addEventListener("click", setDefaultDates);
        }
    }

    function bindEditForm() {
        if (!editForm) return;
        const durationInput = document.getElementById("edit-duration");
        const skipInput = document.getElementById("edit-skip-weekends");
        const startInput = document.getElementById("edit-start");
        const endInput = document.getElementById("edit-end");

        const syncEnd = () => {
            if (!durationInput || !startInput || !endInput) return;
            const startVal = startInput.value;
            const durVal = durationInput.value;
            const skip = !!(skipInput && skipInput.checked);
            if (startVal && durVal) {
                const newEnd = addDaysWithSkip(startVal, durVal, skip);
                if (newEnd) endInput.value = newEnd;
            }
        };
        startInput && startInput.addEventListener("change", syncEnd);
        durationInput && durationInput.addEventListener("input", syncEnd);
        skipInput && skipInput.addEventListener("change", syncEnd);

        editForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const formData = new FormData(editForm);
            const id = formData.get("id");
            const startVal = formData.get("start");
            let endVal = formData.get("end");
            const durationVal = formData.get("duration");
            const skip = !!formData.get("skip_weekends");
            if (startVal && durationVal && !endVal) {
                const calcEnd = addDaysWithSkip(startVal, durationVal, skip);
                if (calcEnd) endVal = calcEnd;
            }
            const payload = {
                name: formData.get("name"),
                start: startVal,
                end: endVal || formData.get("end"),
                progress: formData.get("progress"),
                assignee: formData.get("assignee"),
                color: formData.get("color"),
                dependencies: formData.get("dependencies"),
            };
            try {
                await updateTask(id, payload);
                closeEditModal();
                setNotice("Aktivitet sparad.");
            } catch (err) {
                setNotice(err.message, "error");
            }
        });

        editDeleteBtn &&
            editDeleteBtn.addEventListener("click", async () => {
                const id = editForm.querySelector("#edit-id").value;
                if (!id) return;
                const confirmDelete = window.confirm("Ta bort aktiviteten?");
                if (!confirmDelete) return;
                try {
                    await deleteTask(Number(id));
                    closeEditModal();
                } catch (err) {
                    setNotice(err.message, "error");
                }
            });

        editCloseBtn && editCloseBtn.addEventListener("click", closeEditModal);
        editCancelBtn && editCancelBtn.addEventListener("click", closeEditModal);
    }

    // -----------------------
    // ORDERING
    // -----------------------
    function renderOrderList() {
        const list = document.getElementById("taskOrderList");
        if (!list) return;
        list.innerHTML = "";
        const addInsert = (idx) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "gantt-order__insert";
            btn.dataset.index = idx;
            list.appendChild(btn);
        };
        const parentMap = buildParentMap(tasks);
        const renderTasks = tasks.slice();
        if (draftRow) {
            renderTasks.splice(Math.min(draftRow.index, renderTasks.length), 0, draftRow.task);
        }
        addInsert(0);
        renderTasks.forEach((t, idx) => {
            const li = document.createElement("li");
            li.className = "gantt-order__item";
            const isDraft = Boolean(t.isDraft);
            const isSub = t.isSubheader || t.dependencies === "__subheader__";
            const parentId = parentMap.get(String(t.id));
            if (parentId && collapsedSubheaders.has(parentId)) {
                // skip rendering collapsed children
                addInsert(idx + 1);
                return;
            }
            if (isDraft) li.dataset.draft = "true";
            li.classList.toggle("gantt-order__item--subheader", isSub);
            li.classList.toggle("gantt-order__item--draft", isDraft);
            li.classList.toggle("gantt-order__item--child", !isSub && !!parentId);
            li.setAttribute("draggable", isDraft ? "false" : "true");
            li.dataset.id = t.id;
            const duration = t.duration || "";
            const progress = `${Math.round(t.progress || 0)}%`;
            const assignee = t.assignee || "–";
            const deps = t.dependencies || "";
            if (isSub) {
                li.innerHTML = `
                    <div class="gantt-order__cell gantt-order__cell--subheader" data-col="title">
                        <button type="button" class="gantt-order__collapse" data-subheader="${t.id}" aria-label="Expand/Collapse">${collapsedSubheaders.has(String(t.id)) ? "+" : "−"}</button>
                        <input class="gantt-order__meta-input gantt-order__name-input" data-inline-field="name" value="${t.name || ""}" placeholder="Rubrik" />
                    </div>
                `;
            } else {
                li.innerHTML = `
                    <span class="gantt-order__color-dot" style="background:${t.color || "#3b82f6"}"></span>
                    <div class="gantt-order__cell" data-col="row">${idx + 1}</div>
                    <div class="gantt-order__cell gantt-order__cell--wide" data-col="title">
                        <input class="gantt-order__meta-input gantt-order__name-input" data-inline-field="name" value="${t.name || ""}" />
                    </div>
                    <div class="gantt-order__cell" data-col="start">
                        <input class="gantt-order__meta-input" data-inline-field="start" type="date" value="${t.start || ""}">
                    </div>
                    <div class="gantt-order__cell" data-col="end">
                        <input class="gantt-order__meta-input" data-inline-field="end" type="date" value="${t.end || ""}">
                    </div>
                    <div class="gantt-order__cell" data-col="dur">
                        <input class="gantt-order__meta-input" data-inline-field="duration" type="number" min="1" value="${duration || ""}" placeholder="Days">
                    </div>
                    <div class="gantt-order__cell" data-col="prog">
                        <input class="gantt-order__meta-input" data-inline-field="progress" type="number" min="0" max="100" value="${progress.replace('%','')}" placeholder="%">
                    </div>
                    <div class="gantt-order__cell" data-col="assignee">
                        <input class="gantt-order__meta-input" data-inline-field="assignee" value="${assignee === "–" ? "" : assignee}">
                    </div>
                    <div class="gantt-order__cell" data-col="dep">
                        <input class="gantt-order__meta-input" data-inline-field="dependencies" value="${deps}">
                    </div>
                    <span class="gantt-order__drag">↕</span>
                `;
            }
            list.appendChild(li);
            addInsert(idx + 1);
        });
        bindOrderDrag();
        bindInsertButtons();
        bindCollapseToggles();
        bindDraftHandlers();
        bindInlineEditors();
        applyColumnVisibility();
    }

    function bindOrderDrag() {
        const list = document.getElementById("taskOrderList");
        if (!list) return;
        let dragEl = null;
        list.querySelectorAll(".gantt-order__item").forEach((item) => {
            item.addEventListener("dragstart", (e) => {
                dragEl = item;
                e.dataTransfer.effectAllowed = "move";
            });
            item.addEventListener("dragover", (e) => {
                e.preventDefault();
                const target = e.currentTarget;
                if (dragEl && dragEl !== target) {
                    const items = Array.from(list.children);
                    const dragIdx = items.indexOf(dragEl);
                    const targetIdx = items.indexOf(target);
                    if (dragIdx < targetIdx) {
                        list.insertBefore(dragEl, target.nextSibling);
                    } else {
                        list.insertBefore(dragEl, target);
                    }
                }
            });
            item.addEventListener("dragend", () => {
                dragEl = null;
            });
        });
    }

    async function saveTaskOrder() {
        const list = document.getElementById("taskOrderList");
        if (!list) return;
        const orderedIds = Array.from(list.querySelectorAll(".gantt-order__item")).map((li) => String(li.dataset.id));
        if (draftRow) return;
        persistOrder(orderedIds);
    }


    
    function resetTaskOrderList() {
        renderOrderList();
    }

    function bindViewModes() {
        document.querySelectorAll(".gantt-mode-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                currentMode = btn.dataset.mode || "Day";
                saveViewMode(currentMode);
                document.querySelectorAll(".gantt-mode-btn").forEach((b) => b.classList.remove("active"));
                btn.classList.add("active");
                if (ganttInstance) {
                    ganttInstance.change_view_mode(currentMode);
                } else {
                    renderGantt();
                }
            });
        });
    }

    function bindToggles() {
        if (openTaskFormBtn && taskForm) {
            openTaskFormBtn.addEventListener("click", () => {
                const nameField = taskForm.querySelector('input[name="name"]');
                taskForm.scrollIntoView({ behavior: "smooth", block: "start" });
                if (nameField) {
                    nameField.focus();
                }
            });
        }

        const orderList = document.getElementById("taskOrderList");
        orderList && orderList.addEventListener("dragend", saveTaskOrder);
        orderNameBox && orderNameBox.addEventListener("dragend", saveTaskOrder)
    }

    function bindResizer() {
        const resizer = document.getElementById("ganttResizer");
        const order = document.getElementById("ganttOrder");
        if (!resizer || !order) return;
        const min = 220;
        const max = 840;
        let startX = 0;
        let startW = 0;
        let active = false;

        const onMove = (e) => {
            if (!active) return;
            const delta = e.clientX - startX;
            let next = startW + delta;
            next = Math.max(min, Math.min(max, next));
            order.style.width = `${next}px`;
            order.style.flexBasis = `${next}px`;
        };

        const stop = () => {
            if (!active) return;
            active = false;
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", stop);
            document.body.classList.remove("gantt-resizing");
            saveOrderSettings(order);
        };

        resizer.addEventListener("mousedown", (e) => {
            active = true;
            startX = e.clientX;
            startW = order.getBoundingClientRect().width;
            document.addEventListener("mousemove", onMove);
            document.addEventListener("mouseup", stop);
            document.body.classList.add("gantt-resizing");
            e.preventDefault();
        });
    }

    function bindScrollSync() {
        const list = document.getElementById("taskOrderList");
        const chart = ganttEl;
        const header = document.querySelector(".gantt-order__header");
        const resizer = document.getElementById("ganttResizer");
        if (!list || !chart) return;
        let syncing = false;
        const sync = (from, to) => {
            from.addEventListener("scroll", () => {
                if (syncing) return;
                syncing = true;
                to.scrollTop = from.scrollTop;
                syncing = false;
            });
        };
        sync(list, chart);
        sync(chart, list);

        const bindWheelForward = (el) => {
            if (!el) return;
            el.addEventListener(
                "wheel",
                (e) => {
                    if (!list || !chart) return;
                    let handled = false;
                    if (e.deltaY !== 0) {
                        const nextY = list.scrollTop + e.deltaY;
                        list.scrollTop = nextY;
                        chart.scrollTop = nextY;
                        handled = true;
                    }
                    if (e.deltaX !== 0) {
                        chart.scrollLeft += e.deltaX;
                        handled = true;
                    }
                    if (handled) e.preventDefault();
                },
                { passive: false }
            );
        };
        bindWheelForward(header);
        bindWheelForward(resizer);
    }

    const baseColumnWidths = {
        row: 28,
        title: 260,
        start: 140,
        end: 140,
        dur: 80,
        prog: 80,
        assignee: 140,
        dep: 180,
    };
    let colWidths = { ...baseColumnWidths };
    let activeResizer = null;
    const ORDER_SETTINGS_KEY = "ganttOrderSettings";
    let pendingInsertIndex = null;
    let pendingInsertType = "task"; // "task" | "subheader"
    let insertMenuEl = null;
    let draftRow = null;
    const collapsedSubheaders = new Set();
    let openCreateForm = () => {};

    async function persistOrder(orderIds) {
        const previous = tasks.slice();
        const idToTask = new Map(tasks.map((t) => [String(t.id), t]));
        tasks = orderIds.map((id) => idToTask.get(String(id))).filter(Boolean);
        renderGantt();
        renderOrderList();
        try {
            const res = await fetch(`/project/${projectId}/schedule/reorder`, {
                method: "POST",
                headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                body: JSON.stringify({ order: orderIds }),
            });
            const json = await res.json();
            if (!res.ok) throw new Error(json.message || "Kunde inte spara ordning");
            if (Array.isArray(json.tasks)) {
                tasks = json.tasks.map(normalizeTask);
                renderGantt();
                renderOrderList();
            }
            if (json.summary) {
                renderSummary(json.summary);
            }
            setNotice("Ordning sparad.");
        } catch (err) {
            tasks = previous;
            renderGantt();
            renderOrderList();
            setNotice(err.message || "Kunde inte spara ordning", "error");
        }
    }

    function saveOrderSettings(orderEl) {
        if (!orderEl || typeof localStorage === "undefined") return;
        const hidden = Object.keys(orderEl.dataset || {})
            .filter((k) => orderEl.dataset[k] === "hidden")
            .map((k) => k.replace(/^col/, ""));
        const width = Math.round(orderEl.getBoundingClientRect().width || 0);
        const payload = {
            widths: colWidths,
            hidden,
            orderWidth: width,
        };
        localStorage.setItem(ORDER_SETTINGS_KEY, JSON.stringify(payload));
    }

    function loadOrderSettings() {
        if (typeof localStorage === "undefined") return;
        const raw = localStorage.getItem(ORDER_SETTINGS_KEY);
        if (!raw) return;
        try {
            const stored = JSON.parse(raw);
            if (stored && typeof stored === "object") {
                if (stored.widths) {
                    colWidths = { ...colWidths, ...stored.widths };
                }
                const order = document.getElementById("ganttOrder");
                if (order) {
                    if (Array.isArray(stored.hidden)) {
                        stored.hidden.forEach((k) => {
                            if (k) order.dataset[`col${k}`] = "hidden";
                        });
                    }
                    if (stored.orderWidth) {
                        const next = Math.max(220, Math.min(900, Number(stored.orderWidth)));
                        order.style.width = `${next}px`;
                        order.style.flexBasis = `${next}px`;
                    }
                }
            }
        } catch (err) {
            // ignore corrupt settings
        }
    }

    function applyColumnVisibility() {
        const order = document.getElementById("ganttOrder");
        if (!order) return;
        const headerLabels = order.querySelectorAll(".gantt-order__col-label[data-col]");
        const cells = order.querySelectorAll(".gantt-order__cell[data-col]");
        const toggles = document.querySelectorAll("#ganttOrderToggles button[data-col], .gantt-order__hide[data-col]");

        Object.entries(colWidths).forEach(([key, width]) => {
            const visible = order.dataset[`col${key}`] !== "hidden";
            const val = visible ? `${width}px` : "0px";
            order.style.setProperty(`--col-${key}`, val);
        });

        headerLabels.forEach((lbl) => {
            const key = lbl.dataset.col;
            const hidden = order.dataset[`col${key}`] === "hidden";
            lbl.classList.toggle("gantt-col-hidden", hidden);
        });
        cells.forEach((cell) => {
            const key = cell.dataset.col;
            const hidden = order.dataset[`col${key}`] === "hidden";
            cell.classList.toggle("gantt-col-hidden", hidden);
        });
        toggles.forEach((btn) => {
            const key = btn.dataset.col;
            const hidden = order.dataset[`col${key}`] === "hidden";
            btn.classList.toggle("is-off", hidden);
        });
    }

    function bindColumnToggles() {
        const order = document.getElementById("ganttOrder");
        const menu = document.getElementById("ganttOrderToggles");
        const headerBar = document.querySelector(".gantt-order__columns");
        if (!order) return;
        let menuHideTimer = null;

        const hideMenu = () => {
            if (menu) {
                if (menuHideTimer) {
                    clearTimeout(menuHideTimer);
                    menuHideTimer = null;
                }
                menu.classList.remove("is-open");
                menu.classList.add("is-closing");
                menuHideTimer = setTimeout(() => {
                    menu.setAttribute("hidden", "hidden");
                    menu.style.display = "none";
                    menu.classList.remove("is-closing");
                }, 170);
            }
        };
        const showMenu = (x, y) => {
            if (!menu) return;
            if (menuHideTimer) {
                clearTimeout(menuHideTimer);
                menuHideTimer = null;
            }
            menu.classList.remove("is-closing");
            menu.style.left = `${x}px`;
            menu.style.top = `${y}px`;
            menu.style.display = "grid";
            menu.removeAttribute("hidden");
            requestAnimationFrame(() => {
                menu.classList.add("is-open");
            });
        };

        const buttons = document.querySelectorAll("#ganttOrderToggles button[data-col], .gantt-order__hide[data-col]");
        buttons.forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                e.stopPropagation();
                const key = btn.dataset.col;
                const hidden = order.dataset[`col${key}`] === "hidden";
                order.dataset[`col${key}`] = hidden ? "visible" : "hidden";
                btn.classList.toggle("is-off", !hidden);
                applyColumnVisibility();
                saveOrderSettings(order);
                hideMenu();
            });
        });

        if (menu) {
            if (headerBar) {
                headerBar.addEventListener("contextmenu", (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    hideMenu();
                    showMenu(e.clientX, e.clientY);
                });
            }

            const closeIfOutside = (target) => {
                const insideMenu = menu.contains(target);
                if (!insideMenu) {
                    hideMenu();
                }
            };

            const globalClose = (e) => closeIfOutside(e.target);
            document.addEventListener("click", globalClose, true);
            document.addEventListener("mousedown", globalClose, true);
            document.addEventListener("pointerdown", globalClose, true);
            document.addEventListener("touchstart", globalClose, true);
            document.addEventListener("contextmenu", globalClose, true);

            window.addEventListener("keydown", (e) => {
                if (e.key === "Escape") {
                    hideMenu();
                }
            });
            const scrollCloseTargets = [document.getElementById("taskOrderList"), document.getElementById("gantt")];
            scrollCloseTargets.forEach((el) => {
                if (el) {
                    el.addEventListener("scroll", hideMenu);
                }
            });
        }
    }

    function bindColumnResizers() {
        const order = document.getElementById("ganttOrder");
        if (!order) return;
        document.querySelectorAll(".gantt-order__resize[data-col]").forEach((handle) => {
            handle.addEventListener("mousedown", (e) => {
                const key = handle.dataset.col;
                if (!key) return;
                activeResizer = key;
                document.body.classList.add("gantt-resizing");
                const startX = e.clientX;
                const startWidth = colWidths[key] || baseColumnWidths[key] || 120;
                const move = (ev) => {
                    const delta = ev.clientX - startX;
                    const maxW = Math.min(400, (baseColumnWidths[key] || startWidth) * 2);
                    const next = Math.max(60, Math.min(maxW, startWidth + delta));
                    colWidths[key] = next;
                    applyColumnVisibility();
                    const orderEl = document.getElementById("ganttOrder");
                    saveOrderSettings(orderEl);
                };
                const up = () => {
                    document.removeEventListener("mousemove", move);
                    document.removeEventListener("mouseup", up);
                    document.body.classList.remove("gantt-resizing");
                    activeResizer = null;
                    const orderEl = document.getElementById("ganttOrder");
                    saveOrderSettings(orderEl);
                };
                document.addEventListener("mousemove", move);
                document.addEventListener("mouseup", up);
                e.preventDefault();
            });
            handle.addEventListener("dblclick", (e) => {
                colWidths = { ...baseColumnWidths };
                applyColumnVisibility();
                const orderEl = document.getElementById("ganttOrder");
                saveOrderSettings(orderEl);
                e.preventDefault();
                e.stopPropagation();
            });
        });
    }

    function stickGanttHeader() {
        if (!ganttEl) return;
        const svg = ganttEl.querySelector("svg");
        const header = svg ? svg.querySelector(".grid-header") : null;
        if (!svg || !header) return;
        const base = header.getAttribute("transform") || "";
        header.dataset.baseTransform = base;
        header.style.pointerEvents = "none";
        header.style.willChange = "transform";
        const apply = () => {
            const y = ganttEl.scrollTop || 0;
            header.setAttribute("transform", `${base} translate(0, ${y})`);
        };
        apply();
        if (header.__stickyHandler) {
            ganttEl.removeEventListener("scroll", header.__stickyHandler);
        }
        const handler = () => apply();
        header.__stickyHandler = handler;
        ganttEl.addEventListener("scroll", handler);
    }

    function bindInlineEditors() {
        const inputs = document.querySelectorAll(".gantt-order__meta-input");
        inputs.forEach((input) => {
            input.addEventListener("change", async (e) => {
                const li = input.closest(".gantt-order__item");
                if (li && li.dataset.draft === "true") return;
                const field = input.dataset.inlineField;
                if (!field || !li) return;
                const id = li.dataset.id;
                const task = tasks.find((t) => String(t.id) === String(id));
                if (!task) return;
                let payload = {};
                const val = input.value;
                switch (field) {
                    case "name":
                        payload.name = val;
                        break;
                    case "assignee":
                        payload.assignee = val;
                        break;
                    case "progress":
                        payload.progress = Number(val);
                        break;
                    case "start":
                        payload.start = val || null;
                        break;
                    case "end":
                        payload.end = val || null;
                        break;
                    case "duration":
                        if (task.start && val) {
                            const newEnd = addDaysWithSkip(task.start, val, false);
                            if (newEnd) payload.end = newEnd;
                        }
                        break;
                    case "dependencies":
                        payload.dependencies = "";
                        break;
                    default:
                        break;
                }
                if (Object.keys(payload).length === 0) return;
                try {
                    await updateTask(id, payload);
                    renderGantt();
                    renderOrderList();
                } catch (err) {
                    setNotice(err.message || "Misslyckades att spara", "error");
                }
            });
        });
    }

    function ensureInsertMenu() {
        if (insertMenuEl) return insertMenuEl;
        const menu = document.createElement("div");
        menu.className = "gantt-order__insert-menu";
        menu.id = "ganttInsertMenu";
        menu.hidden = true;
        menu.style.display = "none";
        menu.innerHTML = `
            <button type="button" class="gantt-order__insert-option" data-type="task">Ny rad</button>
            <button type="button" class="gantt-order__insert-option" data-type="subheader">Rubrik (subheader)</button>
        `;
        document.body.appendChild(menu);
        menu.addEventListener("click", (e) => {
            const btn = e.target.closest("[data-type]");
            if (!btn) return;
            pendingInsertType = btn.dataset.type === "subheader" ? "subheader" : "task";
            hideInsertMenu();
            startDraftRow(pendingInsertIndex ?? tasks.length, pendingInsertType);
        });
        document.addEventListener("pointerdown", (e) => {
            if (insertMenuEl && !insertMenuEl.hidden && !insertMenuEl.contains(e.target)) {
                hideInsertMenu();
            }
        });
        document.addEventListener("click", (e) => {
            if (insertMenuEl && !insertMenuEl.hidden && !insertMenuEl.contains(e.target)) {
                hideInsertMenu();
            }
        });
        insertMenuEl = menu;
        return insertMenuEl;
    }

    function showInsertMenu(target, evt) {
        const menu = ensureInsertMenu();
        const rect = target.getBoundingClientRect();
        const pageX = evt && typeof evt.pageX === "number" ? evt.pageX : rect.left + window.scrollX + rect.width * 0.25;
        const rawY = evt && typeof evt.pageY === "number" ? evt.pageY : rect.top + window.scrollY + rect.height * 0.5;
        const pageY = rawY / 1.85;
        menu.style.left = `${pageX}px`;
        menu.style.top = `${pageY}px`;
        menu.hidden = false;
        menu.style.display = "grid";
    }

    function hideInsertMenu() {
        if (insertMenuEl) {
            insertMenuEl.hidden = true;
            insertMenuEl.style.display = "none";
        }
    }

    function startDraftRow(index, type = "task") {
        const today = formatDate(new Date());
        const insertAt = Math.max(0, Math.min(index, tasks.length));
        draftRow = {
            index: insertAt,
            task: {
                id: `draft-${Date.now()}`,
                name: "",
                start: today,
                end: today,
                duration: "",
                progress: 0,
                assignee: "",
                dependencies: type === "subheader" ? "__subheader__" : "",
                color: "#3b82f6",
                isDraft: true,
                isSubheader: type === "subheader",
            },
        };
        hideInsertMenu();
        renderOrderList();
        requestAnimationFrame(() => {
            const draftEl = document.querySelector('.gantt-order__item[data-draft="true"] input');
            draftEl && draftEl.focus();
        });
    }

    function bindInsertButtons() {
        const inserts = document.querySelectorAll(".gantt-order__insert");
        inserts.forEach((btn) => {
            btn.addEventListener("click", (e) => {
                const idx = Number(btn.dataset.index);
                pendingInsertIndex = Number.isNaN(idx) ? null : idx;
                pendingInsertType = "task";
                showInsertMenu(btn, e);
                e.stopPropagation();
            });
        });
    }

    function bindDraftHandlers() {
        document.querySelectorAll('.gantt-order__item[data-draft="true"] .gantt-order__meta-input').forEach((input) => {
            input.addEventListener("keydown", (e) => {
                const li = input.closest(".gantt-order__item");
                if (!li || li.dataset.draft !== "true") return;
                if (e.key === "Enter") {
                    e.preventDefault();
                    commitDraft(li);
                } else if (e.key === "Escape") {
                    e.preventDefault();
                    cancelDraft();
                }
            });
        });
    }

    function bindCollapseToggles() {
        document.querySelectorAll(".gantt-order__collapse").forEach((btn) => {
            btn.addEventListener("click", () => {
                const id = btn.dataset.subheader;
                if (!id) return;
                if (collapsedSubheaders.has(id)) {
                    collapsedSubheaders.delete(id);
                } else {
                    collapsedSubheaders.add(id);
                }
                renderOrderList();
                renderGantt();
            });
        });
    }

    function cancelDraft() {
        draftRow = null;
        renderOrderList();
    }

    async function commitDraft(li) {
        if (!li || li.dataset.draft !== "true") return;
        const getVal = (sel) => (li.querySelector(sel)?.value || "").trim();
        const name = getVal('input[data-inline-field="name"]');
        const startVal = getVal('input[data-inline-field="start"]');
        const endVal = getVal('input[data-inline-field="end"]');
        const durVal = getVal('input[data-inline-field="duration"]');
        const progVal = getVal('input[data-inline-field="progress"]') || 0;
        const assigneeVal = getVal('input[data-inline-field="assignee"]');
        const payload = {
            name,
            start: startVal,
            end: endVal,
            progress: Number(progVal) || 0,
            assignee: assigneeVal,
            color: li.querySelector(".gantt-order__color-dot")?.style.background || "#3b82f6",
            dependencies: "",
        };
        if (draftRow && draftRow.task.isSubheader) {
            payload.dependencies = "__subheader__";
            payload.progress = 0;
            payload.assignee = "";
            payload.duration = 1;
            payload.start = startVal || formatDate(new Date());
            payload.end = payload.start;
        }
        try {
            await createTask(payload, draftRow ? draftRow.index : null);
            draftRow = null;
        } catch (err) {
            setNotice(err.message || "Misslyckades att spara", "error");
        }
    }

    function init() {
        loadViewMode();
        loadOrderSettings();
        renderSummary(data.summary || {});
        renderGantt();
        renderOrderList();
        bindCreateForm();
        bindEditForm();
        bindViewModes();
        // set initial active mode button
        document.querySelectorAll(".gantt-mode-btn").forEach((btn) => {
            btn.classList.toggle("active", btn.dataset.mode === currentMode);
        });
        bindToggles();
        bindScrollSync();
        bindColumnToggles();
        applyColumnVisibility();
        bindColumnResizers();
        bindResizer();
    }

    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
    else init();
})();
