import { addDays, formatISODate, diffDays } from "./gantt_utils.js";

export function bindTimelineInteractions({
    canvasEl,
    tasks,
    layout,
    onUpdate,
    showToast,
}) {
    if (!canvasEl) return;

    let active = null;
    let tooltip = null;

    const getTask = (id) => tasks.find((t) => String(t.id) === String(id));

    const ensureTooltip = () => {
        if (tooltip) return tooltip;
        tooltip = document.createElement("div");
        tooltip.className = "gantt-ms__tooltip";
        document.body.appendChild(tooltip);
        return tooltip;
    };

    const hideTooltip = () => {
        if (tooltip) tooltip.style.display = "none";
    };

    const showTooltip = (text, x, y) => {
        const el = ensureTooltip();
        el.textContent = text;
        el.style.left = `${x + 12}px`;
        el.style.top = `${y + 12}px`;
        el.style.display = "block";
    };

    const startDrag = (event, mode) => {
        const bar = event.target.closest(".gantt-ms__bar");
        if (!bar) return;
        const task = getTask(bar.dataset.taskId);
        if (!task || task.is_subheader || task.type === "category") return;
        const rect = bar.getBoundingClientRect();
        active = {
            mode,
            task,
            bar,
            startX: event.clientX,
            barStart: rect.left,
            barWidth: rect.width,
            delta: 0,
        };
        document.body.classList.add("gantt-ms--dragging");
    };

    const onMove = (event) => {
        if (!active) return;
        const delta = event.clientX - active.startX;
        const snapped = Math.round(delta / layout.dayWidth) * layout.dayWidth;
        const offsetDays = Math.round(delta / layout.dayWidth);
        let newStart = active.task.start_date;
        let newEnd = active.task.end_date;
        const minWidth = layout.dayWidth;

        if (active.mode === "move") {
            active.bar.style.transform = `translateX(${snapped}px)`;
            newStart = formatISODate(addDays(active.task.start_date, offsetDays));
            newEnd = formatISODate(addDays(active.task.end_date, offsetDays));
        } else if (active.mode === "resize-start") {
            const nextWidth = Math.max(minWidth, active.barWidth - snapped);
            const nextOffset = active.barWidth - nextWidth;
            active.bar.style.transform = `translateX(${nextOffset}px)`;
            active.bar.style.width = `${nextWidth}px`;
            newStart = formatISODate(addDays(active.task.start_date, offsetDays));
            if (diffDays(newStart, newEnd) < 0) {
                newStart = active.task.start_date;
            }
        } else if (active.mode === "resize-end") {
            const nextWidth = Math.max(minWidth, active.barWidth + snapped);
            active.bar.style.width = `${nextWidth}px`;
            newEnd = formatISODate(addDays(active.task.end_date, offsetDays));
            if (diffDays(newStart, newEnd) < 0) {
                newEnd = active.task.end_date;
            }
        }

        const duration = clamp(diffDays(newStart, newEnd) + 1, 1, 3650);
        showTooltip(`${newStart} - ${newEnd} (${duration} dagar)`, event.pageX, event.pageY);
    };

    const onUp = async () => {
        if (!active) return;
        const offsetDays = Math.round((active.delta || 0) / layout.dayWidth);
        let newStart = active.task.start_date;
        let newEnd = active.task.end_date;

        if (active.mode === "move") {
            newStart = formatISODate(addDays(active.task.start_date, offsetDays));
            newEnd = formatISODate(addDays(active.task.end_date, offsetDays));
        } else if (active.mode === "resize-start") {
            newStart = formatISODate(addDays(active.task.start_date, offsetDays));
            if (diffDays(newStart, newEnd) < 0) {
                newStart = active.task.start_date;
            }
        } else if (active.mode === "resize-end") {
            newEnd = formatISODate(addDays(active.task.end_date, offsetDays));
            if (diffDays(newStart, newEnd) < 0) {
                newEnd = active.task.end_date;
            }
        }

        hideTooltip();
        document.body.classList.remove("gantt-ms--dragging");
        const target = active;
        if (active?.bar) {
            active.bar.style.transform = "";
            active.bar.style.width = "";
        }
        active = null;
        if (target) {
            try {
                await onUpdate(target.task, { start_date: newStart, end_date: newEnd });
            } catch (err) {
                if (showToast) showToast(err.message || "Kunde inte uppdatera datum", "error");
            }
        }
        document.removeEventListener("pointermove", onPointerMove);
        document.removeEventListener("pointerup", onPointerUp);
    };

    const onPointerMove = (event) => {
        if (!active) return;
        active.delta = event.clientX - active.startX;
        onMove(event);
    };

    const onPointerUp = () => {
        onUp();
    };

    canvasEl.addEventListener("pointerdown", (event) => {
        const handle = event.target.closest(".gantt-ms__bar-handle");
        if (handle) {
            startDrag(event, handle.classList.contains("gantt-ms__bar-handle--start") ? "resize-start" : "resize-end");
        } else if (event.target.closest(".gantt-ms__bar")) {
            startDrag(event, "move");
        }
        if (active) {
            event.preventDefault();
            document.addEventListener("pointermove", onPointerMove);
            document.addEventListener("pointerup", onPointerUp, { once: true });
        }
    });
}
