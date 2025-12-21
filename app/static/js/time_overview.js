(() => {
    let state = window.TIME_OVERVIEW || {};
    let entries = state.entries || [];

    const formatDate = (d) => {
        const yr = d.getFullYear();
        const mo = String(d.getMonth() + 1).padStart(2, "0");
        const da = String(d.getDate()).padStart(2, "0");
        return `${yr}-${mo}-${da}`;
    };

    const initCalendar = () => {
        const container = document.getElementById("timeCalendar");
        if (!container) return;

        const titleEl = document.getElementById("timeCalendarTitle");
        const gridEl = document.getElementById("timeCalendarGrid");
        const weekdaysEl = document.getElementById("timeCalendarWeekdays");
        const selectedEl = document.getElementById("timeCalendarSelected");
        const prevBtn = container.querySelector("[data-cal-prev]");
        const nextBtn = container.querySelector("[data-cal-next]");
        const todayBtn = container.querySelector("[data-cal-today]");

        const hasEntry = new Set(entries.map((e) => e.entry_date));
        const weekdayLabels = ["M", "T", "O", "T", "F", "L", "S"];
        weekdaysEl.innerHTML = weekdayLabels.map((d) => `<span>${d}</span>`).join("");

        const parseDate = (val) => {
            const d = val ? new Date(val) : new Date();
            if (Number.isNaN(d.getTime())) return new Date();
            return d;
        };

        let current = new Date();
        current.setDate(1);
        let selectedDate = new Date();

        const setSelectedText = (d) => {
            if (selectedEl) selectedEl.textContent = `Valt datum: ${formatDate(d)}`;
        };

        const render = () => {
            if (titleEl) {
                const months = ["Jan", "Feb", "Mar", "Apr", "Maj", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dec"];
                titleEl.textContent = `${months[current.getMonth()]} ${current.getFullYear()}`;
            }

            const today = new Date();
            today.setHours(0, 0, 0, 0);

            const firstDay = new Date(current);
            const startWeekday = (firstDay.getDay() + 6) % 7; // Monday=0
            const daysInMonth = new Date(current.getFullYear(), current.getMonth() + 1, 0).getDate();

            gridEl.innerHTML = "";

            const prevMonthDays = startWeekday;
            const prevMonthDate = new Date(current.getFullYear(), current.getMonth(), 0);
            const prevMonthTotal = prevMonthDate.getDate();

            const createDay = (dayNum, dateObj, muted) => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "logbook-calendar__day";
                if (muted) btn.classList.add("logbook-calendar__day--muted");
                if (formatDate(dateObj) === formatDate(today)) btn.classList.add("logbook-calendar__day--today");
                if (formatDate(dateObj) === formatDate(selectedDate)) btn.classList.add("logbook-calendar__day--selected");
                if (hasEntry.has(formatDate(dateObj))) btn.classList.add("logbook-calendar__day--has-entry");
                btn.textContent = String(dayNum);
                btn.addEventListener("click", () => {
                    selectedDate = new Date(dateObj);
                    setSelectedText(selectedDate);
                    render();
                });
                return btn;
            };

            for (let i = prevMonthDays; i > 0; i--) {
                const dayNum = prevMonthTotal - i + 1;
                const dateObj = new Date(current.getFullYear(), current.getMonth() - 1, dayNum);
                gridEl.appendChild(createDay(dayNum, dateObj, true));
            }

            for (let d = 1; d <= daysInMonth; d++) {
                const dateObj = new Date(current.getFullYear(), current.getMonth(), d);
                gridEl.appendChild(createDay(d, dateObj, false));
            }

            const cells = gridEl.children.length;
            const remainder = cells % 7;
            if (remainder !== 0) {
                const extra = 7 - remainder;
                for (let d = 1; d <= extra; d++) {
                    const dateObj = new Date(current.getFullYear(), current.getMonth() + 1, d);
                    gridEl.appendChild(createDay(d, dateObj, true));
                }
            }

            setSelectedText(selectedDate);
        };

        prevBtn?.addEventListener("click", () => {
            current.setMonth(current.getMonth() - 1);
            render();
        });
        nextBtn?.addEventListener("click", () => {
            current.setMonth(current.getMonth() + 1);
            render();
        });
        todayBtn?.addEventListener("click", () => {
            const today = new Date();
            today.setHours(0, 0, 0, 0);
            current = new Date(today.getFullYear(), today.getMonth(), 1);
            selectedDate = new Date(today);
            setSelectedText(selectedDate);
            render();
        });

        render();
    };

    function initTimeOverview(root = document) {
        const ctx = window.ScaffoldContext?.readContext(root, "time_overview", null);
        if (ctx) {
            state = ctx;
            entries = ctx.entries || [];
        }
        initCalendar();
    }

    const boot = () => initTimeOverview(document);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.addEventListener("scaffold:fragmentLoaded", (e) => {
        const root = e?.detail?.root;
        if (!root || !root.querySelector) return;
        if (!root.querySelector('script[data-scaffold-context=\"time_overview\"]')) return;
        initTimeOverview(root);
    });
})();
