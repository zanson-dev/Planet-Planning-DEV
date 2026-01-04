import { formatISODate, addDays, diffDays, clamp } from "./gantt_utils.js";

const FIELDS = [
    { key: "name", label: "Aktivitet", type: "text" },
    { key: "start_date", label: "Start", type: "date" },
    { key: "end_date", label: "Slut", type: "date" },
    { key: "duration_days", label: "Varaktighet", type: "number" },
    { key: "percent_complete", label: "% klart", type: "number" },
    { key: "assigned_to", label: "Ansvarig", type: "text" },
    { key: "predecessors", label: "Föregångare", type: "text" },
];

function buildCell(field, task) {
    const cell = document.createElement("div");
    cell.className = "gantt-ms__grid-cell";
    const input = document.createElement("input");
    input.dataset.field = field.key;
    input.type = field.type;
    input.spellcheck = false;

    if (field.key === "predecessors") {
        input.value = (task.predecessors || []).join(", ");
    } else if (field.key === "duration_days") {
        input.value = task.duration_days ?? "";
        input.min = "1";
    } else if (field.key === "percent_complete") {
        input.value = task.percent_complete ?? 0;
        input.min = "0";
        input.max = "100";
    } else if (field.key === "start_date" || field.key === "end_date") {
        input.value = formatISODate(task[field.key]);
    } else {
        input.value = task[field.key] || "";
    }

    if (task.is_subheader || task.type === "category") {
        if (field.key !== "name") {
            input.disabled = true;
        }
    }

    cell.appendChild(input);
    return cell;
}

export function renderGrid({
    container,
    tasks,
    onEdit,
    onDelete,
    onCreate,
    onReorder,
}) {
    if (!container) return;
    container.innerHTML = "";

    const list = document.createElement("div");
    list.className = "gantt-ms__grid-list";

    let dragSource = null;

    tasks.forEach((task, index) => {
        const row = document.createElement("div");
        row.className = "gantt-ms__grid-row";
        if (task.is_subheader || task.type === "category") {
            row.classList.add("gantt-ms__grid-row--group");
        }
        row.dataset.taskId = task.id;
        row.dataset.index = String(index);
        row.draggable = true;

        const dragHandle = document.createElement("button");
        dragHandle.type = "button";
        dragHandle.className = "gantt-ms__drag-handle";
        dragHandle.title = "Dra för att sortera";
        dragHandle.textContent = "⋮⋮";
        row.appendChild(dragHandle);

        const indexCell = document.createElement("div");
        indexCell.className = "gantt-ms__grid-cell gantt-ms__grid-cell--index";
        indexCell.textContent = String(index + 1);
        row.appendChild(indexCell);

        FIELDS.forEach((field) => {
            row.appendChild(buildCell(field, task));
        });

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "gantt-ms__delete";
        deleteBtn.title = "Ta bort";
        deleteBtn.textContent = "×";
        deleteBtn.addEventListener("click", () => onDelete(task));
        row.appendChild(deleteBtn);

        row.addEventListener("dragstart", (event) => {
            if (!event.target.classList.contains("gantt-ms__drag-handle")) {
                event.preventDefault();
                return;
            }
            dragSource = row;
            row.classList.add("is-dragging");
            event.dataTransfer.effectAllowed = "move";
        });

        row.addEventListener("dragover", (event) => {
            event.preventDefault();
            if (!dragSource || dragSource === row) return;
            const rows = Array.from(list.children).filter((el) => el.classList.contains("gantt-ms__grid-row"));
            const sourceIndex = rows.indexOf(dragSource);
            const targetIndex = rows.indexOf(row);
            if (sourceIndex < targetIndex) {
                list.insertBefore(dragSource, row.nextSibling);
            } else {
                list.insertBefore(dragSource, row);
            }
        });

        row.addEventListener("dragend", () => {
            if (!dragSource) return;
            dragSource.classList.remove("is-dragging");
            dragSource = null;
            const ordered = Array.from(list.querySelectorAll(".gantt-ms__grid-row")).map((el) => el.dataset.taskId);
            onReorder(ordered);
        });

        row.querySelectorAll("input").forEach((input) => {
            input.addEventListener("keydown", (event) => {
                if (event.key === "Enter") {
                    event.preventDefault();
                    input.blur();
                }
            });

            input.addEventListener("change", () => {
                const field = input.dataset.field;
                if (!field) return;
                const value = input.value.trim();
                if (field === "duration_days") {
                    const days = clamp(parseInt(value || "0", 10) || 0, 1, 3650);
                    const startDate = task.start_date || formatISODate(new Date());
                    const newEnd = addDays(startDate, days - 1);
                    onEdit(task, {
                        start_date: startDate,
                        end_date: formatISODate(newEnd),
                    });
                    return;
                }
                if (field === "percent_complete") {
                    onEdit(task, { percent_complete: clamp(parseInt(value || "0", 10) || 0, 0, 100) });
                    return;
                }
                if (field === "predecessors") {
                    const preds = value
                        .split(",")
                        .map((p) => p.trim())
                        .filter(Boolean)
                        .map((p) => parseInt(p, 10))
                        .filter((p) => !Number.isNaN(p));
                    onEdit(task, { predecessors: preds });
                    return;
                }
                if (field === "start_date" || field === "end_date") {
                    const startDate = field === "start_date" ? value : task.start_date;
                    const endDate = field === "end_date" ? value : task.end_date;
                    if (diffDays(startDate, endDate) < 0) return;
                    onEdit(task, { start_date: startDate, end_date: endDate });
                    return;
                }
                onEdit(task, { [field]: value });
            });
        });

        list.appendChild(row);
    });

    container.appendChild(list);

    const addButton = container.querySelector(".gantt-ms__add-btn");
    if (addButton) {
        addButton.onclick = () => onCreate();
    }
}

export function renderGridHeader(container) {
    if (!container) return;
    container.innerHTML = "";
    const header = document.createElement("div");
    header.className = "gantt-ms__grid-header";

    const handle = document.createElement("div");
    handle.className = "gantt-ms__grid-cell gantt-ms__grid-cell--handle";
    header.appendChild(handle);

    const index = document.createElement("div");
    index.className = "gantt-ms__grid-cell gantt-ms__grid-cell--index";
    index.textContent = "#";
    header.appendChild(index);

    FIELDS.forEach((field) => {
        const cell = document.createElement("div");
        cell.className = "gantt-ms__grid-cell";
        cell.textContent = field.label;
        header.appendChild(cell);
    });

    const deleteCell = document.createElement("div");
    deleteCell.className = "gantt-ms__grid-cell gantt-ms__grid-cell--actions";
    header.appendChild(deleteCell);

    container.appendChild(header);
}
