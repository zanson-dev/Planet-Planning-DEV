// Prevent double-loading in case the script is included twice
if (window.__MODAL_PROJECT_LOADED__) {
    // Already initialized
} else {
    window.__MODAL_PROJECT_LOADED__ = true;

function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
}

// ------------------------------
// CREATE MODAL
// ------------------------------
function openProjectCreateModal() {
    const modal = document.getElementById("projectCreateModal");
    modal?.classList.remove("modal--hidden");
    const colorInput = modal?.querySelector('input[name="color"]');
    if (colorInput && !colorInput.value) {
        colorInput.value = "#4880ff";
    }
}

function closeProjectCreateModal() {
    document.getElementById("projectCreateModal").classList.add("modal--hidden");
}

// ------------------------------
// EDIT (VIEW/EDIT/DELETE) MODAL
// ------------------------------
function openProjectEditModal(project) {
    if (!project) return;

    const modal = document.getElementById("projectEditModal");
    modal.querySelector("#edit_id").value = project.id ?? "";
    modal.querySelector("#edit_name").value = project.name ?? "";
    modal.querySelector("#edit_description").value = project.description || "";
    modal.querySelector("#edit_start").value = project.start || project.start_date || "";
    modal.querySelector("#edit_end").value = project.end || project.end_date || "";
    const colorVal = (project.color || "").trim();
    const safeColor = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(colorVal) ? colorVal : "#4880ff";
    modal.querySelector("#edit_color").value = safeColor;
    modal.querySelector("#modal-project-name").innerText = project.name || "";

    // Render info tab
    const infoBox = modal.querySelector("#project-info-summary");
    if (infoBox) {
        const lines = [
            `Namn: ${project.name || "—"}`,
            `Beskrivning: ${project.description || "—"}`,
            `Startdatum: ${project.start_date || project.start || "—"}`,
            `Slutdatum: ${project.end_date || project.end || "—"}`
        ];
        infoBox.innerText = lines.join("\n");
    }

    // Render raw details as separate read-only fields
    const detailsList = modal.querySelector("#project-details-list");
    if (detailsList) {
        detailsList.innerHTML = "";
        const payload = project.raw || project;
        const toTitle = (key) => key.replace(/_/g, " ").replace(/\b\w/g, (m) => m.toUpperCase());
        Object.entries(payload || {}).forEach(([k, v]) => {
            const row = document.createElement("div");
            row.className = "project-detail-row";
            const label = document.createElement("label");
            label.className = "project-edit__label";
            label.textContent = toTitle(k);
            const input = document.createElement("input");
            input.className = "project-edit__input project-edit__input--readonly";
            input.value = v ?? "—";
            input.readOnly = true;
            row.appendChild(label);
            row.appendChild(input);
            detailsList.appendChild(row);
        });
    }

    modal.classList.remove("modal--hidden");
    switchProjectTab("info");
}

function switchProjectTab(tabName) {
    const modal = document.getElementById("projectEditModal");
    modal.querySelectorAll(".project-tab").forEach(btn => {
        const isActive = btn.getAttribute("data-tab") === tabName;
        btn.classList.toggle("active", isActive);
    });
    modal.querySelectorAll(".project-tabpanel").forEach(panel => {
        const isMatch = panel.getAttribute("data-tabpanel") === tabName;
        panel.hidden = !isMatch;
    });
}

function closeProjectEditModal() {
    document.getElementById("projectEditModal").classList.add("modal--hidden");
}

// ------------------------------
// AJAX: CREATE PROJECT
// ------------------------------
async function submitProjectForm() {
    const form = document.getElementById("projectForm");

    const data = {
        name: form.name.value,
        description: form.description.value,
        start: form.start_date.value,
        end: form.end_date.value,
        color: form.color.value
    };

    const response = await fetch("/project/create", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrfToken()
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();
    console.log("Projekt skapat:", result);

    closeProjectCreateModal();
}

// ------------------------------
// AJAX: UPDATE PROJECT
// ------------------------------
async function submitEditProject() {

    const id = document.getElementById("edit_id").value;

    const payload = {
        name: document.getElementById("edit_name").value,
        description: document.getElementById("edit_description").value,
        start: document.getElementById("edit_start").value,
        end: document.getElementById("edit_end").value,
        color: document.getElementById("edit_color").value,
    };

    const res = await fetch(`/project/${id}/update`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrfToken()
        },
        body: JSON.stringify(payload)
    });

    const data = await res.json();

    if (data.status === "success") {

        updateProjectInList(data.project);
        closeProjectEditModal();
    }
}

// ------------------------------
// AJAX: DELETE PROJECT
// ------------------------------
async function deleteProject(id) {
    if (!confirm("Vill du ta bort projektet?")) return;

    try {
        const res = await fetch(`/project/${id}/delete`, {
            method: "POST",
            headers: { "X-CSRF-Token": csrfToken() }
        });
        const data = await res.json();

        if (res.ok && data.status === "success") {
            removeProjectFromList(id);
            closeProjectEditModal();
            return;
        }
        alert(data.message || "Kunde inte ta bort projektet.");
    } catch (err) {
        console.error("Delete failed", err);
        alert("Kunde inte ta bort projektet.");
    }
}

function addProjectToList(p) {
    const list = document.getElementById("projectList");
    if (!list) return;

    const html = `
        <li class="project-card" id="proj-${p.id}">
            <h3>${p.name}</h3>
            <button class="btn btn--small btn--icon" title="Redigera" aria-label="Redigera" onclick='openProjectEditModal(${JSON.stringify(p)})'>
                <svg class="hi-icon" aria-hidden="true"><use href="#hi-edit"></use></svg>
                <span class="sr-only">Redigera</span>
            </button>
            <button class="btn btn--danger btn--small btn--icon" title="Ta bort" aria-label="Ta bort" onclick="deleteProject(${p.id})">
                <svg class="hi-icon" aria-hidden="true"><use href="#hi-delete"></use></svg>
                <span class="sr-only">Ta bort</span>
            </button>
        </li>
    `;

    list.insertAdjacentHTML("beforeend", html);
}

function updateProjectInList(p) {
    const row = document.getElementById(`proj-${p.id}`);
    if (!row) {
        if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
        else window.location.reload();
        return;
    }

    row.setAttribute("data-project", JSON.stringify(p));

    const nameBtn = row.querySelector(".project-table__name .link-button");
    if (nameBtn) {
        nameBtn.innerText = p.name || "";
    }

    const descCell = row.querySelector(".project-table__description");
    if (descCell) {
        if (p.description) {
            const text = p.description.length > 140 ? `${p.description.slice(0, 140)}...` : p.description;
            descCell.textContent = text;
        } else {
            descCell.innerHTML = '<span class="muted">Ingen beskrivning</span>';
        }
    }

    const startCell = row.querySelector(".project-table__start");
    if (startCell) {
        startCell.textContent = p.start_date || p.create_date || "-";
    }

    const endCell = row.querySelector(".project-table__end");
    if (endCell) {
        endCell.textContent = p.end_date || p.update_date || "-";
    }
}

function removeProjectFromList(pid) {
    const row = document.getElementById("proj-" + pid);
    if (row) {
        row.remove();
    } else {
        // fallback: reload so UI stays in sync
        if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
        else window.location.reload();
    }
}

// ------------------------------
// FILTER PROJECTS
// ------------------------------
function filterProjects() {
    const term = (document.getElementById("projectFilter")?.value || "").toLowerCase();
    const rows = document.querySelectorAll(".project-table tbody tr");

    rows.forEach((row) => {
        const text = row.innerText.toLowerCase();
        row.style.display = text.includes(term) ? "" : "none";
    });
}

// ------------------------------
// ACTION BAR SELECTION + BUTTONS
// ------------------------------
var selectedProject = window.selectedProject || null;
var projectContextMenuRef = window.projectContextMenuRef || null;
var selectedHasBudget = window.selectedHasBudget || false;
window.selectedProject = selectedProject;
window.projectContextMenuRef = projectContextMenuRef;
window.selectedHasBudget = selectedHasBudget;

function getProjectRow(pid) {
    return document.getElementById(`proj-${pid}`);
}

function updateProjectActionButtons() {
    const hasSelection = !!(selectedProject && selectedProject.id !== undefined && selectedProject.id !== null);
    const hasBudget = hasSelection && selectedHasBudget;
    ["projectActionOpen", "projectActionTime", "projectActionDiary", "projectActionBudget", "projectActionDelete"].forEach((id) => {
        const btn = document.getElementById(id);
        if (btn) btn.disabled = !hasSelection;
    });
    ["projectActionSchedule", "projectActionCost"].forEach((id) => {
        const btn = document.getElementById(id);
        if (btn) btn.disabled = !hasBudget;
    });

    // context menu buttons
    const menu = document.getElementById("projectContextMenu");
    if (menu) {
        const setDisabled = (sel, disabled) => {
            const btn = menu.querySelector(sel);
            if (btn) btn.disabled = disabled;
        };
        const disableAll = !hasSelection;
        setDisabled('button[data-action="open"]', disableAll);
        setDisabled('button[data-action="time"]', disableAll);
        setDisabled('button[data-action="diary"]', disableAll);
        setDisabled('button[data-action="schedule"]', disableAll || !hasBudget);
        setDisabled('button[data-action="budget"]', disableAll);
        setDisabled('button[data-action="cost"]', disableAll || !hasBudget);
        setDisabled('button[data-action="delete"]', disableAll);
        setDisabled('button[data-action="ppp_summarize"]', disableAll);
        setDisabled('button[data-action="ppp_risks"]', disableAll);
        setDisabled('button[data-action="ppp_checklist"]', disableAll);
    }
}

function selectProject(project) {
    if (!project || project.id === undefined || project.id === null) return;
    const raw = (project.raw && typeof project.raw === "object") ? project.raw : {};
    selectedProject = { ...project, raw };
    const budgetId = project.budget_id || raw.budget_id;
    selectedHasBudget = !!budgetId;
    document.querySelectorAll(".project-row--selected").forEach((el) => el.classList.remove("project-row--selected"));
    const row = getProjectRow(project.id);
    if (row) row.classList.add("project-row--selected");
    const radio = document.querySelector(`input[name="projectSelect"][value="${project.id}"]`);
    if (radio) radio.checked = true;
    updateProjectActionButtons();
}

function selectProjectRow(pid) {
    const row = getProjectRow(pid);
    if (!row) return;
    const data = row.getAttribute("data-project");
    if (data) {
        try {
            const parsed = JSON.parse(data);
            selectProject(parsed);
            return;
        } catch (e) {
            // ignore parse errors
        }
    }
    updateProjectActionButtons();
}

function ensureProjectSelected() {
    if (selectedProject && selectedProject.id !== undefined && selectedProject.id !== null) return true;
    alert("Select a project first.");
    return false;
}

function projectActionOpenEdit() {
    if (!ensureProjectSelected()) return;
    const url = `/project/${selectedProject.id}/details`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionSchedule() {
    if (!ensureProjectSelected()) return;
    if (!selectedHasBudget) {
        alert("Tidsplan kraver budget.");
        return;
    }
    const url = `/project/${selectedProject.id}/schedule`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionTime() {
    if (!ensureProjectSelected()) return;
    const url = `/project/${selectedProject.id}/time`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionDiary() {
    if (!ensureProjectSelected()) return;
    const url = `/project/${selectedProject.id}/diary`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionBudget() {
    if (!ensureProjectSelected()) return;
    const url = `/project/${selectedProject.id}/budget`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionCost() {
    if (!ensureProjectSelected()) return;
    if (!selectedHasBudget) {
        alert("Kostnadskalkyl kraver budget.");
        return;
    }
    const url = `/project/${selectedProject.id}/cost-estimate`;
    if (window.ScaffoldNav?.go) window.ScaffoldNav.go(url, { replaceActive: true, focus: true });
    else window.location.href = url;
}

function projectActionDelete() {
    if (!ensureProjectSelected()) return;
    deleteProject(selectedProject.id);
}

function showProjectContextMenu(event, project) {
    event.preventDefault();
    if (project) {
        selectProject(project);
    }
    const menu = document.getElementById("projectContextMenu");
    projectContextMenuRef = menu;
    if (!menu) return false;
    menu.style.left = `${event.pageX}px`;
    menu.style.top = `${event.pageY}px`;
    menu.hidden = false;
    return false;
}

function hideProjectContextMenu() {
    const menu = projectContextMenuRef || document.getElementById("projectContextMenu");
    if (menu) {
        menu.hidden = true;
    }
}

function sendProjectContextActionToPPP(command, message) {
    if (!ensureProjectSelected()) return;
    const detail = {
        command: String(command || "").trim(),
        message: String(message || "").trim(),
        context: {
            page: `/project/${selectedProject.id}/details`,
            ui_context: {
                project_id: selectedProject.id,
                projectId: selectedProject.id,
                project_name: selectedProject.name || "",
                source_view: "project_list_context_menu",
            },
        },
    };
    window.dispatchEvent(new CustomEvent("ppp:context-action", { detail }));
}

function projectContextAction(action) {
    if (!ensureProjectSelected()) {
        hideProjectContextMenu();
        return;
    }
    hideProjectContextMenu();
    switch (action) {
        case "open":
            projectActionOpenEdit();
            break;
        case "schedule":
            projectActionSchedule();
            break;
        case "time":
            projectActionTime();
            break;
        case "diary":
            projectActionDiary();
            break;
        case "budget":
            projectActionBudget();
            break;
        case "cost":
            projectActionCost();
            break;
        case "delete":
            projectActionDelete();
            break;
        case "ppp_summarize":
            sendProjectContextActionToPPP(
                "summarize_project",
                `Summarize project ${selectedProject.name || selectedProject.id} from a PM perspective.`
            );
            break;
        case "ppp_risks":
            sendProjectContextActionToPPP(
                "surface_project_risks",
                `Identify the top project risks for ${selectedProject.name || selectedProject.id}.`
            );
            break;
        case "ppp_checklist":
            sendProjectContextActionToPPP(
                "prepare_project_checklist",
                `Prepare a practical next-step checklist for ${selectedProject.name || selectedProject.id}.`
            );
            break;
        default:
            break;
    }
}

document.addEventListener("click", (e) => {
    const menu = projectContextMenuRef || document.getElementById("projectContextMenu");
    if (menu && !menu.hidden && !menu.contains(e.target)) {
        menu.hidden = true;
    }
});

document.addEventListener("DOMContentLoaded", updateProjectActionButtons);
window.addEventListener("scaffold:fragmentLoaded", (e) => {
    const root = e?.detail?.root;
    if (root && root.querySelector && root.querySelector("#projectFilter")) {
        updateProjectActionButtons();
    }
});

} // end modal project guard
