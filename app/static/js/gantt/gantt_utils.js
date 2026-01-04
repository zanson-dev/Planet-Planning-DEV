export const MS_PER_DAY = 24 * 60 * 60 * 1000;

export function parseISODate(value) {
    if (!value) return null;
    if (value instanceof Date) return value;
    if (typeof value === "string") {
        const cleaned = value.trim().slice(0, 10);
        const parsed = new Date(`${cleaned}T00:00:00`);
        return Number.isNaN(parsed.getTime()) ? null : parsed;
    }
    const parsed = new Date(value);
    return Number.isNaN(parsed.getTime()) ? null : parsed;
}

export function formatISODate(value) {
    const date = parseISODate(value);
    return date ? date.toISOString().slice(0, 10) : "";
}

export function addDays(date, days) {
    const base = parseISODate(date);
    if (!base) return null;
    const next = new Date(base);
    next.setDate(next.getDate() + Number(days || 0));
    return next;
}

export function diffDays(start, end) {
    const s = parseISODate(start);
    const e = parseISODate(end);
    if (!s || !e) return 0;
    return Math.round((e - s) / MS_PER_DAY);
}

export function clamp(value, min, max) {
    return Math.max(min, Math.min(max, value));
}

export function startOfWeek(date) {
    const d = parseISODate(date);
    if (!d) return null;
    const day = d.getDay();
    const diff = d.getDate() - day + (day === 0 ? -6 : 1);
    const monday = new Date(d);
    monday.setDate(diff);
    return monday;
}

export function weekNumber(date) {
    const d = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
    const dayNum = d.getUTCDay() || 7;
    d.setUTCDate(d.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    return Math.ceil(((d - yearStart) / 86400000 + 1) / 7);
}

export function monthLabel(date) {
    return date.toLocaleDateString("sv-SE", { month: "short", year: "numeric" });
}

export function dayLabel(date) {
    return date.toLocaleDateString("sv-SE", { day: "2-digit", month: "short" });
}

