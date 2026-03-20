import { formatISODate, parseISODate, diffDays, clamp } from "./gantt_utils.js";

function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
}

export class GanttModel {
    constructor({ projectId, baseUrl = "/api/gantt" }) {
        this.projectId = projectId;
        this.baseUrl = baseUrl;
        this.tasks = [];
        this.summary = null;
    }

    async _request(path, options = {}) {
        const method = String(options.method || "GET").toUpperCase();
        const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
        if (method !== "GET" && method !== "HEAD") {
            const token = csrfToken();
            if (token && !headers["X-CSRF-Token"]) headers["X-CSRF-Token"] = token;
        }
        const res = await fetch(path, {
            headers,
            ...options,
        });
        const contentType = res.headers.get("content-type") || "";
        const json = await res.json().catch(() => null);
        const redirectedToLogin = res.redirected && res.url.includes("/auth/login");
        if (redirectedToLogin) {
            throw new Error("Du maste logga in igen.");
        }
        if (!contentType.includes("application/json") || !json) {
            throw new Error("Ogiltigt svar fran servern.");
        }
        if (!res.ok || json.success === false) {
            const message = (json.errors && json.errors[0]) || json.message || "Okant fel";
            throw new Error(message);
        }
        if (json.success !== true) {
            throw new Error("Okant serversvar.");
        }
        return json.data || {};
    }

    _normalizeTask(task) {
        if (!task) return null;
        const startDate = formatISODate(task.start_date || task.start || new Date());
        const endDate = formatISODate(task.end_date || task.end || startDate);
        const duration = task.duration_days ?? diffDays(startDate, endDate) + 1;
        const percent = clamp(Number(task.percent_complete ?? task.progress ?? 0), 0, 100);
        return {
            id: task.id,
            project_id: task.project_id ?? this.projectId,
            name: task.name || "Ny aktivitet",
            description: task.description || "",
            start_date: startDate,
            end_date: endDate,
            duration_days: duration,
            percent_complete: percent,
            assigned_to: task.assigned_to || task.assignee || "",
            predecessors: Array.isArray(task.predecessors) ? task.predecessors : [],
            sort_order: task.sort_order ?? 0,
            color: task.color || "#3b82f6",
            status: task.status || "planned",
            type: task.type || "task",
            is_subheader: Boolean(task.is_subheader),
            updated_at: task.updated_at || null,
        };
    }

    async loadTasks() {
        const data = await this._request(`${this.baseUrl}/project/${this.projectId}/tasks`);
        const tasks = (data.tasks || []).map((t) => this._normalizeTask(t)).filter(Boolean);
        this.tasks = tasks;
        if (data.summary) this.summary = data.summary;
        return tasks;
    }

    async createTask(payload) {
        const data = await this._request(`${this.baseUrl}/project/${this.projectId}/tasks`, {
            method: "POST",
            body: JSON.stringify(payload),
        });
        if (!data.task) {
            throw new Error("Saknar aktivitet i svar.");
        }
        const task = this._normalizeTask(data.task);
        if (task) {
            this.tasks = [...this.tasks, task];
        }
        if (data.summary) this.summary = data.summary;
        return task;
    }

    async updateTask(taskId, payload) {
        const data = await this._request(`${this.baseUrl}/task/${taskId}`, {
            method: "PUT",
            body: JSON.stringify(payload),
        });
        const task = this._normalizeTask(data.task);
        if (task) {
            this.tasks = this.tasks.map((t) => (String(t.id) === String(task.id) ? task : t));
        }
        if (data.summary) this.summary = data.summary;
        return task;
    }

    async deleteTask(taskId) {
        const data = await this._request(`${this.baseUrl}/task/${taskId}`, { method: "DELETE" });
        this.tasks = this.tasks.filter((t) => String(t.id) !== String(taskId));
        if (data.summary) this.summary = data.summary;
    }

    async reorderTasks(order) {
        const data = await this._request(`${this.baseUrl}/project/${this.projectId}/reorder`, {
            method: "POST",
            body: JSON.stringify({ order }),
        });
        const tasks = (data.tasks || []).map((t) => this._normalizeTask(t)).filter(Boolean);
        this.tasks = tasks;
        if (data.summary) this.summary = data.summary;
        return tasks;
    }

    async updatePredecessors(taskId, predecessors) {
        const data = await this._request(`${this.baseUrl}/task/${taskId}/predecessors`, {
            method: "PUT",
            body: JSON.stringify({ predecessors }),
        });
        const task = this._normalizeTask(data.task);
        if (task) {
            this.tasks = this.tasks.map((t) => (String(t.id) === String(task.id) ? task : t));
        }
        if (data.summary) this.summary = data.summary;
        return task;
    }

    updateLocalDates(taskId, startDate, endDate) {
        this.tasks = this.tasks.map((task) => {
            if (String(task.id) !== String(taskId)) return task;
            return {
                ...task,
                start_date: formatISODate(startDate),
                end_date: formatISODate(endDate),
                duration_days: diffDays(startDate, endDate) + 1,
            };
        });
    }

    getTask(taskId) {
        return this.tasks.find((task) => String(task.id) === String(taskId));
    }

    sortByOrder() {
        this.tasks = [...this.tasks].sort((a, b) => (a.sort_order ?? 0) - (b.sort_order ?? 0));
        return this.tasks;
    }
}
