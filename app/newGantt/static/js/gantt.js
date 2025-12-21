/**
 * GANTT – unified table + chart
 * - Läser data från window.GANTT_DATA.tasks
 * - Renderar grid + bars (Dag/Vecka/Manad)
 * - Scrollsync mellan tabell & chart
 * - Collapse/expand grupper
 * - Drag & drop av bars + event "gantt:taskMoved"
 */

(function () {
    "use strict";

    function $(selector, root = document) {
        return root.querySelector(selector);
    }

    function $all(selector, root = document) {
        return Array.from(root.querySelectorAll(selector));
    }

    const MS_PER_DAY = 24 * 60 * 60 * 1000;

    class GanttController {
        constructor(root, data) {
            this.root = root;
            this.data = data || {};
            this.mode = "Day";

            this.tableBody = $(".gantt-body-table", root);
            this.chartBody = $(".gantt-body-chart", root);
            this.headerChart = $(".gantt-header-chart", root);

            this.tasksRaw = (this.data.tasks || []).slice();
            this.tasks = this._normalizeTasks(this.tasksRaw);

            this._cacheRows();
            this._setupScrollSync();
            this._setupGroups();
            this._setupModes();

            this.rebuild();
        }

        /* ---------- Data / date helpers ---------- */

        _normalizeTasks(raw) {
            return raw
                .map((t) => {
                    const startStr = t.start || t.start_date || t.startDate;
                    const endStr = t.end || t.end_date || t.endDate;

                    if (!startStr || !endStr) return null;

                    const start = new Date(startStr);
                    const end = new Date(endStr);
                    if (isNaN(start) || isNaN(end)) return null;

                    return {
                        id: String(t.id),
                        name: t.name || t.title || "",
                        start: this._startOfDay(start),
                        end: this._startOfDay(end),
                        color: t.color || null,
                        progress:
                            typeof t.progress === "number"
                                ? t.progress
                                : t.progress_pct || 0,
                        assignee: t.assignee || "",
                        skipWeekends: !!t.skip_weekends,
                        dependencies: t.dependencies || "",
                        raw: t,
                    };
                })
                .filter(Boolean);
        }

        _startOfDay(d) {
            const x = new Date(d);
            x.setHours(0, 0, 0, 0);
            return x;
        }

        _computeDateRange() {
            if (!this.tasks.length) {
                const today = this._startOfDay(new Date());
                return { start: today, end: today };
            }

            let min = null;
            let max = null;
            this.tasks.forEach((t) => {
                if (!min || t.start < min) min = t.start;
                if (!max || t.end > max) max = t.end;
            });

            const start = this._startOfDay(new Date(min));
            const end = this._startOfDay(new Date(max));

            // lite marginal i båda ändar
            start.setDate(start.getDate() - 2);
            end.setDate(end.getDate() + 2);

            return { start, end };
        }

        _getPxPerDay() {
            switch (this.mode) {
                case "Week":
                    return 8;
                case "Month":
                    return 4;
                case "Day":
                default:
                    return 24;
            }
        }

        _getISOWeek(date) {
            const tmp = new Date(date.getTime());
            tmp.setHours(0, 0, 0, 0);
            tmp.setDate(tmp.getDate() + 3 - ((tmp.getDay() + 6) % 7));
            const week1 = new Date(tmp.getFullYear(), 0, 4);
            return (
                1 +
                Math.round(
                    ((tmp - week1) / MS_PER_DAY -
                        3 +
                        ((week1.getDay() + 6) % 7)) /
                        7
                )
            );
        }

        /* ---------- Cache row elements ---------- */

        _cacheRows() {
            this.taskRowMap = new Map();
            $all(".gantt-task-row", this.chartBody).forEach((row) => {
                const id = row.dataset.taskId;
                if (id != null) {
                    this.taskRowMap.set(String(id), row);
                }
            });
        }

        /* ---------- Public API ---------- */

        rebuild() {
            this._range = this._computeDateRange();
            this._buildTimeline();
            this._renderBars();
            this._setupDragAndDrop();
        }

        updateTasks(rawTasks) {
            this.tasksRaw = (rawTasks || []).slice();
            this.tasks = this._normalizeTasks(this.tasksRaw);
            this.rebuild();
        }

        /* ---------- Timeline + grid rendering ---------- */

        _buildTimeline() {
            if (!this.headerChart || !this.chartBody) return;

            const range = this._range;
            const pxPerDay = (this.pxPerDay = this._getPxPerDay());

            const days =
                Math.round((range.end - range.start) / MS_PER_DAY) + 1;
            const totalWidth = days * pxPerDay;
            this.timelineWidth = totalWidth;

            // Header
            this.headerChart.innerHTML = "";
            const headerRow = document.createElement("div");
            headerRow.className = "gantt-header-timeline";

            let cur = new Date(range.start);
            for (let i = 0; i < days; i++) {
                const cell = document.createElement("div");
                cell.className = "gantt-header-cell";
                cell.style.width = pxPerDay + "px";

                if (this.mode === "Day") {
                    const day = String(cur.getDate()).padStart(2, "0");
                    const month = String(cur.getMonth() + 1).padStart(2, "0");
                    cell.textContent = `${day}/${month}`;
                } else if (this.mode === "Week") {
                    cell.textContent = "v" + this._getISOWeek(cur);
                } else {
                    const months = [
                        "Jan",
                        "Feb",
                        "Mar",
                        "Apr",
                        "Maj",
                        "Jun",
                        "Jul",
                        "Aug",
                        "Sep",
                        "Okt",
                        "Nov",
                        "Dec",
                    ];
                    cell.textContent = months[cur.getMonth()];
                }

                headerRow.appendChild(cell);
                cur = new Date(cur.getTime() + MS_PER_DAY);
            }

            this.headerChart.appendChild(headerRow);

            // Grid per row
            $all(".gantt-task-row", this.chartBody).forEach((row) => {
                row.innerHTML = "";
                row.style.width = totalWidth + "px";

                let d = new Date(range.start);
                for (let i = 0; i < days; i++) {
                    const cell = document.createElement("div");
                    cell.className = "gantt-grid-cell";
                    cell.style.left = i * pxPerDay + "px";
                    cell.style.width = pxPerDay + "px";

                    const dow = d.getDay(); // 0 söndag, 6 lördag
                    if (dow === 0 || dow === 6) {
                        cell.classList.add("gantt-weekend");
                    }

                    row.appendChild(cell);
                    d = new Date(d.getTime() + MS_PER_DAY);
                }
            });
        }

        _renderBars() {
            if (!this.tasks.length) return;

            const range = this._range;
            const pxPerDay = this.pxPerDay;

            // Ta bort ev. gamla bars
            $all(".gantt-bar", this.chartBody).forEach((b) => b.remove());

            this.tasks.forEach((task) => {
                const row = this.taskRowMap.get(task.id);
                if (!row) return;

                const startIndex = Math.round(
                    (task.start - range.start) / MS_PER_DAY
                );
                const endIndex = Math.round(
                    (task.end - range.start) / MS_PER_DAY
                );
                const durationDays = Math.max(
                    1,
                    endIndex - startIndex + 1
                );

                const left = startIndex * pxPerDay;
                const width = durationDays * pxPerDay;

                const bar = document.createElement("div");
                bar.className = "gantt-bar";
                bar.dataset.taskId = task.id;
                bar.style.left = left + "px";
                bar.style.width = width + "px";

                if (task.color) {
                    bar.style.backgroundColor = task.color;
                }

                // Progress-overlay
                if (
                    typeof task.progress === "number" &&
                    task.progress > 0 &&
                    task.progress <= 100
                ) {
                    const p = document.createElement("div");
                    p.className = "gantt-bar-progress";
                    p.style.width = task.progress + "%";
                    bar.appendChild(p);
                }

                row.appendChild(bar);
            });
        }

        /* ---------- Scroll sync ---------- */

        _setupScrollSync() {
            if (!this.tableBody || !this.chartBody) return;

            let syncing = false;

            const syncFromTable = () => {
                if (syncing) return;
                syncing = true;
                this.chartBody.scrollTop = this.tableBody.scrollTop;
                setTimeout(() => (syncing = false), 10);
            };

            const syncFromChart = () => {
                if (syncing) return;
                syncing = true;
                this.tableBody.scrollTop = this.chartBody.scrollTop;
                setTimeout(() => (syncing = false), 10);
            };

            this.tableBody.addEventListener("scroll", syncFromTable);
            this.chartBody.addEventListener("scroll", syncFromChart);
        }

        /* ---------- Grupper (Planeringsfas etc.) ---------- */

        _setupGroups() {
            const headers = $all(".gantt-category-header", this.root);
            if (!headers.length) return;

            headers.forEach((header) => {
                header.addEventListener("click", () => {
                    const groupId = header.parentElement.dataset.group;
                    if (!groupId) return;

                    const isOpen = header.classList.toggle("open");

                    const leftGroup = header.closest(".gantt-category");
                    if (leftGroup) {
                        leftGroup.classList.toggle(
                            "gantt-group-collapsed",
                            !isOpen
                        );
                    }

                    const rightGroup = $(
                        `.gantt-body-chart .gantt-category[data-group="${groupId}"]`,
                        this.root
                    );
                    if (rightGroup) {
                        rightGroup.classList.toggle(
                            "gantt-group-collapsed",
                            !isOpen
                        );
                    }
                });
            });
        }

        /* ---------- Mode-knappar (Dag/Vecka/Manad) ---------- */

        _setupModes() {
            const buttons = $all(".gantt-mode-btn");
            if (!buttons.length) return;

            buttons.forEach((btn) => {
                btn.addEventListener("click", () => {
                    const mode = btn.dataset.mode;
                    if (!mode || mode === this.mode) return;

                    this.mode = mode;
                    buttons.forEach((b) => b.classList.remove("active"));
                    btn.classList.add("active");

                    this.rebuild();

                    const event = new CustomEvent("gantt:modeChanged", {
                        detail: { mode },
                    });
                    document.dispatchEvent(event);
                });
            });
        }

        /* ---------- Drag & drop av bars ---------- */

        _setupDragAndDrop() {
            const bars = $all(".gantt-bar", this.chartBody);
            if (!bars.length) return;

            let activeBar = null;
            let startX = 0;
            let startLeft = 0;
            let activeTask = null;

            const onMouseMove = (e) => {
                if (!activeBar) return;
                const dx = e.clientX - startX;
                activeBar.style.left = startLeft + dx + "px";
            };

            const onMouseUp = () => {
                if (!activeBar || !activeTask) {
                    cleanup();
                    return;
                }

                const finalLeft = parseFloat(activeBar.style.left) || 0;
                const pixelDelta = finalLeft - startLeft;
                const deltaDays = this.pxPerDay
                    ? Math.round(pixelDelta / this.pxPerDay)
                    : 0;

                if (deltaDays !== 0) {
                    // uppdatera i minnet
                    activeTask.start = this._startOfDay(
                        new Date(activeTask.start.getTime() + deltaDays * MS_PER_DAY)
                    );
                    activeTask.end = this._startOfDay(
                        new Date(activeTask.end.getTime() + deltaDays * MS_PER_DAY)
                    );

                    // meddela omvärlden
                    const event = new CustomEvent("gantt:taskMoved", {
                        detail: {
                            taskId: activeTask.id,
                            deltaDays,
                        },
                    });
                    document.dispatchEvent(event);
                }

                cleanup();
                // rita om för att säkra alignment
                this.rebuild();
            };

            const cleanup = () => {
                document.removeEventListener("mousemove", onMouseMove);
                document.removeEventListener("mouseup", onMouseUp);
                activeBar = null;
                activeTask = null;
            };

            bars.forEach((bar) => {
                bar.addEventListener("mousedown", (e) => {
                    e.preventDefault();
                    const taskId = bar.dataset.taskId;
                    const task = this.tasks.find((t) => t.id === taskId);
                    if (!task) return;

                    activeBar = bar;
                    activeTask = task;
                    startX = e.clientX;

                    const left = parseFloat(bar.style.left);
                    if (isNaN(left)) {
                        const rowRect =
                            bar.parentElement.getBoundingClientRect();
                        const barRect = bar.getBoundingClientRect();
                        startLeft = barRect.left - rowRect.left;
                        bar.style.left = startLeft + "px";
                    } else {
                        startLeft = left;
                    }

                    document.addEventListener("mousemove", onMouseMove);
                    document.addEventListener("mouseup", onMouseUp);
                });
            });
        }
    }

    // Auto-init
    document.addEventListener("DOMContentLoaded", () => {
        const wrapper = $(".gantt-wrapper");
        if (!wrapper) return;

        const data = window.GANTT_DATA || {};
        const controller = new GanttController(wrapper, data);

        // gör åtkomligt globalt om du vill anropa controller.updateTasks(...)
        window.ganttController = controller;
    });
})();
