import { parseISODate, addDays, diffDays, dayLabel, monthLabel, weekNumber } from "./gantt_utils.js";

function calculateRange(tasks) {
    const dates = tasks
        .map((task) => [parseISODate(task.start_date), parseISODate(task.end_date)])
        .flat()
        .filter(Boolean);
    if (!dates.length) {
        const today = new Date();
        return { start: today, end: addDays(today, 30) };
    }
    const min = new Date(Math.min(...dates.map((d) => d.getTime())));
    const max = new Date(Math.max(...dates.map((d) => d.getTime())));
    return { start: min, end: max };
}

function getDayWidth(mode) {
    if (mode === "Day") return 34;
    if (mode === "Week") return 16;
    return 6;
}

function buildMonthSegments(start, end, dayWidth) {
    const segments = [];
    let cursor = new Date(start);
    cursor.setDate(1);
    while (cursor <= end) {
        const year = cursor.getFullYear();
        const month = cursor.getMonth();
        const nextMonth = new Date(year, month + 1, 1);
        const segmentEnd = new Date(Math.min(nextMonth.getTime(), end.getTime()));
        const days = diffDays(cursor, segmentEnd) + 1;
        segments.push({
            label: monthLabel(cursor),
            width: days * dayWidth,
            start: new Date(cursor),
            end: new Date(segmentEnd),
        });
        cursor = nextMonth;
    }
    return segments;
}

function buildWeekSegments(start, end, dayWidth) {
    const segments = [];
    let cursor = new Date(start);
    while (cursor <= end) {
        const segmentStart = new Date(cursor);
        const segmentEnd = addDays(segmentStart, 6);
        const label = `V${weekNumber(segmentStart)}`;
        segments.push({
            label,
            width: 7 * dayWidth,
            start: segmentStart,
            end: segmentEnd,
        });
        cursor = addDays(cursor, 7);
    }
    return segments;
}

function buildDaySegments(start, end, dayWidth) {
    const segments = [];
    let cursor = new Date(start);
    while (cursor <= end) {
        segments.push({
            label: dayLabel(cursor),
            width: dayWidth,
            start: new Date(cursor),
        });
        cursor = addDays(cursor, 1);
    }
    return segments;
}

function createHeaderRow(segments, className) {
    const row = document.createElement("div");
    row.className = className;
    segments.forEach((segment) => {
        const cell = document.createElement("div");
        cell.className = "gantt-ms__timeline-cell";
        cell.style.width = `${segment.width}px`;
        cell.textContent = segment.label;
        row.appendChild(cell);
    });
    return row;
}

function createGridLines(container, totalDays, dayWidth) {
    container.innerHTML = "";
    for (let i = 0; i <= totalDays; i += 1) {
        const line = document.createElement("div");
        line.className = "gantt-ms__grid-line";
        line.style.left = `${i * dayWidth}px`;
        container.appendChild(line);
    }
}

function renderBars({
    canvas,
    tasks,
    rangeStart,
    dayWidth,
    rowHeight,
}) {
    const bars = [];
    tasks.forEach((task, index) => {
        const start = parseISODate(task.start_date);
        const end = parseISODate(task.end_date);
        if (!start || !end) return;
        const offsetDays = diffDays(rangeStart, start);
        const length = diffDays(start, end) + 1;
        const bar = document.createElement("div");
        bar.className = "gantt-ms__bar";
        if (task.is_subheader || task.type === "category") {
            bar.classList.add("gantt-ms__bar--group");
        }
        bar.dataset.taskId = task.id;
        bar.style.left = `${offsetDays * dayWidth}px`;
        bar.style.top = `${index * rowHeight + 8}px`;
        bar.style.width = `${Math.max(1, length) * dayWidth}px`;
        bar.style.background = task.color || "#3b82f6";

        const progress = document.createElement("div");
        progress.className = "gantt-ms__bar-progress";
        progress.style.width = `${task.percent_complete || 0}%`;
        bar.appendChild(progress);

        const label = document.createElement("span");
        label.className = "gantt-ms__bar-label";
        label.textContent = task.name;
        bar.appendChild(label);

        const handleStart = document.createElement("div");
        handleStart.className = "gantt-ms__bar-handle gantt-ms__bar-handle--start";
        bar.appendChild(handleStart);

        const handleEnd = document.createElement("div");
        handleEnd.className = "gantt-ms__bar-handle gantt-ms__bar-handle--end";
        bar.appendChild(handleEnd);

        canvas.appendChild(bar);
        bars.push({
            id: task.id,
            startX: offsetDays * dayWidth,
            endX: (offsetDays + Math.max(1, length)) * dayWidth,
            y: index * rowHeight + rowHeight / 2,
        });
    });
    return bars;
}

function renderDependencies(layer, bars, tasks) {
    layer.innerHTML = "";
    const barMap = new Map(bars.map((bar) => [String(bar.id), bar]));
    tasks.forEach((task) => {
        const deps = task.predecessors || [];
        deps.forEach((depId) => {
            const from = barMap.get(String(depId));
            const to = barMap.get(String(task.id));
            if (!from || !to) return;
            const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
            const startX = from.endX;
            const startY = from.y;
            const endX = to.startX;
            const endY = to.y;
            const midX = startX + 12;
            const d = `M ${startX} ${startY} L ${midX} ${startY} L ${midX} ${endY} L ${endX} ${endY}`;
            path.setAttribute("d", d);
            path.setAttribute("fill", "none");
            path.setAttribute("stroke", "rgba(255,255,255,0.35)");
            path.setAttribute("stroke-width", "1.5");
            layer.appendChild(path);
        });
    });
}

export function renderTimeline({
    headerEl,
    bodyEl,
    canvasEl,
    gridLinesEl,
    dependencyLayer,
    tasks,
    mode,
    rowHeight,
}) {
    const { start, end } = calculateRange(tasks);
    const dayWidth = getDayWidth(mode);
    const padding = mode === "Day" ? 7 : mode === "Week" ? 14 : 30;
    const rangeStart = addDays(start, -padding);
    const rangeEnd = addDays(end, padding);
    const totalDays = diffDays(rangeStart, rangeEnd) + 1;
    const totalWidth = totalDays * dayWidth;

    headerEl.innerHTML = "";
    bodyEl.scrollLeft = bodyEl.scrollLeft;
    canvasEl.style.width = `${totalWidth}px`;
    canvasEl.style.height = `${tasks.length * rowHeight}px`;

    const monthSegments = buildMonthSegments(rangeStart, rangeEnd, dayWidth);
    const monthRow = createHeaderRow(monthSegments, "gantt-ms__timeline-header-row");
    headerEl.appendChild(monthRow);

    if (mode !== "Month") {
        const segments = mode === "Week"
            ? buildWeekSegments(rangeStart, rangeEnd, dayWidth)
            : buildDaySegments(rangeStart, rangeEnd, dayWidth);
        headerEl.appendChild(createHeaderRow(segments, "gantt-ms__timeline-header-row gantt-ms__timeline-header-row--secondary"));
    }

    createGridLines(gridLinesEl, totalDays, dayWidth);

    canvasEl.querySelectorAll(".gantt-ms__bar").forEach((bar) => bar.remove());
    const bars = renderBars({ canvas: canvasEl, tasks, rangeStart, dayWidth, rowHeight });
    dependencyLayer.setAttribute("width", String(totalWidth));
    dependencyLayer.setAttribute("height", String(tasks.length * rowHeight));
    renderDependencies(dependencyLayer, bars, tasks);

    const today = parseISODate(new Date());
    if (today) {
        const todayLine = canvasEl.querySelector(".gantt-ms__today-line") || document.createElement("div");
        todayLine.className = "gantt-ms__today-line";
        const todayOffset = diffDays(rangeStart, today) * dayWidth;
        todayLine.style.left = `${todayOffset}px`;
        if (!todayLine.parentElement) {
            canvasEl.appendChild(todayLine);
        }
    }

    return {
        rangeStart,
        rangeEnd,
        dayWidth,
        rowHeight,
        totalWidth,
    };
}
