import { GanttModel } from "./gantt_model.js";
import { renderGrid, renderGridHeader } from "./gantt_grid.js";
import { renderTimeline } from "./gantt_timeline.js";
import { bindTimelineInteractions } from "./gantt_interactions.js";
import { formatISODate } from "./gantt_utils.js";

function getContext() {
    const ctxTag = document.querySelector('script[type="application/json"][data-scaffold-context="gantt"]');
    if (ctxTag) {
        try {
            return JSON.parse(ctxTag.textContent || "{}");
        } catch (err) {
            return {};
        }
    }
    return window.GANTT_DATA || {};
}

function buildToast(root) {
    const toast = root.querySelector(".gantt-ms__toast") || document.createElement("div");
    toast.className = "gantt-ms__toast";
    root.appendChild(toast);
    return (message, type = "info") => {
        toast.textContent = message;
        toast.classList.toggle("gantt-ms__toast--error", type === "error");
        toast.classList.add("is-visible");
        clearTimeout(toast._timer);
        toast._timer = setTimeout(() => {
            toast.classList.remove("is-visible");
        }, 3200);
    };
}

function renderSummary(summary) {
    if (!summary) return;
    const ids = {
        total: "summary-total",
        done: "summary-done",
        in_progress: "summary-progress",
        not_started: "summary-not-started",
        delayed: "summary-delayed",
    };
    Object.entries(ids).forEach(([key, id]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = summary[key] ?? 0;
    });
}

function normalizeEditPayload(fieldPayload) {
    const payload = { ...fieldPayload };
    if (payload.percent_complete !== undefined) {
        payload.percent_complete = Number(payload.percent_complete) || 0;
    }
    if (payload.start_date && !payload.end_date) {
        payload.end_date = payload.start_date;
    }
    return payload;
}

function bindZoomButtons(root, onChange) {
    const buttons = root.querySelectorAll(".gantt-ms__zoom-btn");
    buttons.forEach((btn) => {
        btn.addEventListener("click", () => {
            buttons.forEach((b) => b.classList.remove("is-active"));
            btn.classList.add("is-active");
            onChange(btn.dataset.mode || "Week");
        });
    });
}

function syncScroll(gridBody, timelineBody) {
    if (!gridBody || !timelineBody) return;
    let syncing = false;
    const handler = (from, to) => () => {
        if (syncing) return;
        syncing = true;
        to.scrollTop = from.scrollTop;
        syncing = false;
    };
    gridBody.addEventListener("scroll", handler(gridBody, timelineBody));
    timelineBody.addEventListener("scroll", handler(timelineBody, gridBody));
}

function buildAddPayload() {
    const today = formatISODate(new Date());
    return {
        name: "Ny aktivitet",
        start_date: today,
        end_date: today,
        percent_complete: 0,
    };
}

function init() {
    const ctx = getContext();
    const root = document.getElementById("ganttMsRoot");
    if (!root || !ctx.projectId) return;

    const showToast = buildToast(root);
    renderSummary(ctx.summary || {});

    const model = new GanttModel({ projectId: ctx.projectId });
    const gridHeader = root.querySelector("#ganttMsGridHeader");
    const gridBody = root.querySelector("#ganttMsGridBody");
    const timelineHeader = root.querySelector("#ganttMsTimelineHeader");
    const timelineBody = root.querySelector("#ganttMsTimelineBody");
    const timelineCanvas = root.querySelector("#ganttMsTimelineCanvas");
    const timelineGrid = root.querySelector("#ganttMsTimelineGrid");
    const dependencyLayer = root.querySelector("#ganttMsDependencyLayer");
    const addBtn = root.querySelector("#ganttMsAddTask");

    let mode = "Week";
    let layout = null;

    const renderAll = () => {
        const tasks = model.sortByOrder();
        if (model.summary) {
            renderSummary(model.summary);
        }
        renderGridHeader(gridHeader);
        renderGrid({
            container: gridBody,
            tasks,
            onEdit: async (task, fieldPayload) => {
                try {
                    const payload = normalizeEditPayload(fieldPayload);
                    if (payload.predecessors) {
                        await model.updatePredecessors(task.id, payload.predecessors);
                    } else {
                        await model.updateTask(task.id, payload);
                    }
                    renderAll();
                } catch (err) {
                    showToast(err.message || "Kunde inte uppdatera aktiviteten", "error");
                }
            },
            onDelete: async (task) => {
                if (!window.confirm("Ta bort aktiviteten?")) return;
                try {
                    await model.deleteTask(task.id);
                    renderAll();
                } catch (err) {
                    showToast(err.message || "Kunde inte ta bort aktiviteten", "error");
                }
            },
            onCreate: async () => {
                try {
                    const task = await model.createTask(buildAddPayload());
                    if (task) showToast("Aktivitet skapad.");
                    renderAll();
                } catch (err) {
                    showToast(err.message || "Kunde inte skapa aktivitet", "error");
                }
            },
            onReorder: async (order) => {
                try {
                    await model.reorderTasks(order);
                    renderAll();
                } catch (err) {
                    showToast(err.message || "Kunde inte spara ordningen", "error");
                }
            },
        });

        layout = renderTimeline({
            headerEl: timelineHeader,
            bodyEl: timelineBody,
            canvasEl: timelineCanvas,
            gridLinesEl: timelineGrid,
            dependencyLayer,
            tasks,
            mode,
            rowHeight: 44,
        });

        bindTimelineInteractions({
            canvasEl: timelineCanvas,
            tasks,
            layout,
            onUpdate: async (task, payload) => {
                await model.updateTask(task.id, payload);
                renderAll();
            },
            showToast,
        });
    };

    const load = async () => {
        try {
            await model.loadTasks();
            renderAll();
        } catch (err) {
            showToast(err.message || "Kunde inte ladda aktiviteter", "error");
        }
    };

    bindZoomButtons(root, (nextMode) => {
        mode = nextMode;
        renderAll();
    });

    if (addBtn) {
        addBtn.addEventListener("click", async () => {
            try {
                const task = await model.createTask(buildAddPayload());
                if (task) showToast("Aktivitet skapad.");
                renderAll();
            } catch (err) {
                showToast(err.message || "Kunde inte skapa aktivitet", "error");
            }
        });
    }

    syncScroll(gridBody, timelineBody);
    load();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
} else {
    init();
}
