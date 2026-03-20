(() => {
    let state = window.LOGBOOK_DATA || {};
    let projectId = state.projectId;
    const csrfToken = () => {
        const el = document.querySelector('meta[name="csrf-token"]');
        return el ? (el.getAttribute("content") || "") : "";
    };

    const setNotice = (id, message) => {
        const el = document.getElementById(id);
        if (!el) return;
        if (!message) {
            el.hidden = true;
            el.textContent = "";
            return;
        }
        el.hidden = false;
        el.textContent = message;
    };

    const ensureDateValue = (input) => {
        if (input && !input.value) {
            input.value = new Date().toISOString().slice(0, 10);
        }
    };

    let currentEntryId = null;
    let calendarRender = null;
    let diaryFormRef = null;
    let diaryDateInputRef = null;
    let diaryMap = {};
    const rebuildDiaryMap = () => {
        diaryMap = (state.diaryEntries || []).reduce((acc, entry) => {
            if (entry && entry.entry_date) acc[entry.entry_date] = entry;
            return acc;
        }, {}) || {};
    };
    rebuildDiaryMap();

    const handleDiaryForm = () => {
        const form = document.getElementById("diaryForm");
        if (!form || !projectId) return;
        diaryFormRef = form;
        const dateInput = form.querySelector('input[name="entry_date"]');
        diaryDateInputRef = dateInput;
        ensureDateValue(dateInput);

        const calendar = initCalendar(dateInput, form);
        calendarRender = calendar?.render || null;

        // Preload fields if selected date already has an entry
        const initialEntry = diaryMap[dateInput.value];
        if (initialEntry) {
            currentEntryId = initialEntry.id;
            form.headline.value = initialEntry.headline || "";
            form.crew_count.value = initialEntry.crew_count ?? "";
            form.progress_notes.value = initialEntry.progress_notes || "";
            form.safety_notes.value = initialEntry.safety_notes || "";
            form.blockers.value = initialEntry.blockers || "";
            renderImageList(initialEntry.images || []);
        } else {
            renderImageList([]);
        }

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setNotice("diaryNotice");
            const payload = {
                entry_date: form.entry_date.value,
                headline: form.headline.value,
                crew_count: form.crew_count.value,
                progress_notes: form.progress_notes.value,
                safety_notes: form.safety_notes.value,
                blockers: form.blockers.value,
            };

            try {
                const isUpdate = !!currentEntryId;
                const url = isUpdate ? `/project/diary/${currentEntryId}` : `/project/${projectId}/diary`;
                const method = isUpdate ? "PUT" : "POST";
                const res = await fetch(url, {
                    method,
                    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken() },
                    body: JSON.stringify(payload),
                });
                const data = await res.json();
                if (!res.ok) {
                    setNotice("diaryNotice", data.message || "Kunde inte spara anteckningen.");
                    return;
                }
                const entryId = data.entry?.id || currentEntryId;
                await uploadImages(entryId);
                if (window.ScaffoldNav?.refresh) window.ScaffoldNav.refresh();
                else window.location.reload();
            } catch (err) {
                console.error(err);
                setNotice("diaryNotice", "Ett fel uppstod vid sparande.");
            }
        });
    };

    const initCalendar = (dateInput, form) => {
        const container = document.getElementById("diaryCalendar");
        if (!container || !dateInput) return null;
        const titleEl = document.getElementById("diaryCalendarTitle");
        const gridEl = document.getElementById("diaryCalendarGrid");
        const weekdaysEl = document.getElementById("diaryCalendarWeekdays");
        const selectedEl = document.getElementById("diaryCalendarSelected");
        const prevBtn = container.querySelector("[data-cal-prev]");
        const nextBtn = container.querySelector("[data-cal-next]");
        const todayBtn = container.querySelector("[data-cal-today]");

        const weekdayLabels = ["M", "T", "O", "T", "F", "L", "S"];
        weekdaysEl.innerHTML = weekdayLabels.map((d) => `<span>${d}</span>`).join("");

        const parseDate = (val) => {
            const d = val ? new Date(val) : new Date();
            if (Number.isNaN(d.getTime())) return new Date();
            return d;
        };

        let current = parseDate(dateInput.value);
        current.setDate(1);

        const formatDate = (d) => {
            const yr = d.getFullYear();
            const mo = String(d.getMonth() + 1).padStart(2, "0");
            const da = String(d.getDate()).padStart(2, "0");
            return `${yr}-${mo}-${da}`;
        };

        const setSelectedText = (d) => {
            selectedEl.textContent = `Valt datum: ${formatDate(d)}`;
        };

        const render = () => {
            if (titleEl) {
                const months = ["Jan", "Feb", "Mar", "Apr", "Maj", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dec"];
                titleEl.textContent = `${months[current.getMonth()]} ${current.getFullYear()}`;
            }

            const selectedDate = parseDate(dateInput.value);
            const today = new Date();
            today.setHours(0, 0, 0, 0);

            const firstDay = new Date(current);
            const startWeekday = (firstDay.getDay() + 6) % 7; // Monday=0
            const daysInMonth = new Date(current.getFullYear(), current.getMonth() + 1, 0).getDate();

            gridEl.innerHTML = "";

            // previous month's trailing days for grid alignment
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
                if (diaryMap[formatDate(dateObj)]) btn.classList.add("logbook-calendar__day--has-entry");
                btn.textContent = String(dayNum);
                btn.addEventListener("click", () => {
                    dateInput.value = formatDate(dateObj);
                    setSelectedText(dateObj);
                    const entry = diaryMap[formatDate(dateObj)];
                    if (entry) {
                        currentEntryId = entry.id;
                        form.headline.value = entry.headline || "";
                        form.crew_count.value = entry.crew_count ?? "";
                        form.progress_notes.value = entry.progress_notes || "";
                        form.safety_notes.value = entry.safety_notes || "";
                        form.blockers.value = entry.blockers || "";
                        renderImageList(entry.images || []);
                    } else {
                        currentEntryId = null;
                        form.headline.value = "";
                        form.crew_count.value = "";
                        form.progress_notes.value = "";
                        form.safety_notes.value = "";
                        form.blockers.value = "";
                        renderImageList([]);
                    }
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

            // fill grid to full weeks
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
            dateInput.value = formatDate(today);
            setSelectedText(today);
            const entry = diaryMap[formatDate(today)];
            if (entry) {
                currentEntryId = entry.id;
                form.headline.value = entry.headline || "";
                form.crew_count.value = entry.crew_count ?? "";
                form.progress_notes.value = entry.progress_notes || "";
                form.safety_notes.value = entry.safety_notes || "";
                form.blockers.value = entry.blockers || "";
                renderImageList(entry.images || []);
            } else {
                currentEntryId = null;
                form.headline.value = "";
                form.crew_count.value = "";
                form.progress_notes.value = "";
                form.safety_notes.value = "";
                form.blockers.value = "";
                renderImageList([]);
            }
            render();
        });

        render();
        return { render };
    };

        const handleDeletes = () => {
            document.querySelectorAll("[data-diary-delete]").forEach((btn) => {
                btn.addEventListener("click", async () => {
                    const diaryId = btn.getAttribute("data-diary-delete");
                    if (!diaryId) return;
                    if (!confirm("Ta bort dagboksnoteringen?")) return;
                    try {
                        const res = await fetch(`/project/diary/${diaryId}`, {
                            method: "DELETE",
                            headers: { "X-CSRF-Token": csrfToken() },
                        });
                        if (res.ok) {
                            const row = document.querySelector(`[data-diary="${diaryId}"]`);
                            const entryDate = row?.getAttribute("data-entry-date");
                            if (entryDate && diaryMap[entryDate]) {
                                delete diaryMap[entryDate];
                            }
                            if (entryDate && diaryDateInputRef && diaryDateInputRef.value === entryDate) {
                                currentEntryId = null;
                                if (diaryFormRef) {
                                    diaryFormRef.headline.value = "";
                                    diaryFormRef.crew_count.value = "";
                                    diaryFormRef.progress_notes.value = "";
                                    diaryFormRef.safety_notes.value = "";
                                    diaryFormRef.blockers.value = "";
                                }
                                renderImageList([]);
                            }
                            calendarRender?.();
                            row?.remove();
                        }
                    } catch (err) {
                        console.error(err);
                    }
                });
        });
    };

    const uploadImages = async (diaryId) => {
        const input = document.getElementById("diary-images");
        if (!input || !input.files || !input.files.length || !diaryId) return;
        const fd = new FormData();
        Array.from(input.files).forEach((file) => fd.append("images", file));
        try {
            await fetch(`/project/diary/${diaryId}/images`, {
                method: "POST",
                headers: { "X-CSRF-Token": csrfToken() },
                body: fd,
            });
        } catch (err) {
            console.error(err);
        }
    };

    const renderImageList = (images) => {
        const list = document.getElementById("diary-image-list");
        if (!list) return;
        list.innerHTML = "";
        images.forEach((img) => {
            const wrap = document.createElement("div");
            wrap.className = "diary-image-thumb";
            const tag = document.createElement("img");
            tag.src = img.url;
            tag.alt = "Diary image";
            wrap.appendChild(tag);
            const del = document.createElement("button");
            del.type = "button";
            del.className = "btn btn--danger btn--ghost btn--small btn--icon";
            del.title = "Ta bort bild";
            del.setAttribute("aria-label", "Ta bort bild");
            del.innerHTML = `
                <svg class="hi-icon hi-icon--xs" aria-hidden="true"><use href="#hi-delete"></use></svg>
                <span class="sr-only">Ta bort bild</span>
            `;
            del.addEventListener("click", () => deleteImage(img.id, wrap));
            wrap.appendChild(del);
            list.appendChild(wrap);
        });
    };

    const deleteImage = async (imageId, node) => {
        if (!imageId) return;
        try {
            const res = await fetch(`/project/diary/image/${imageId}`, {
                method: "DELETE",
                headers: { "X-CSRF-Token": csrfToken() },
            });
            if (res.ok) {
                node?.remove();
            }
        } catch (err) {
            console.error(err);
        }
    };

    const initCarousels = () => {
        document.querySelectorAll("[data-diary-carousel]").forEach((wrap) => {
            const imgs = wrap.querySelectorAll(".diary-carousel__img");
            if (!imgs.length) return;
            let idx = 0;
            const show = (i) => {
                imgs.forEach((img, n) => img.classList.toggle("active", n === i));
            };
            show(idx);
            const prev = wrap.querySelector("[data-carousel-prev]");
            const next = wrap.querySelector("[data-carousel-next]");
            prev?.addEventListener("click", () => {
                idx = (idx - 1 + imgs.length) % imgs.length;
                show(idx);
            });
            next?.addEventListener("click", () => {
                idx = (idx + 1) % imgs.length;
                show(idx);
            });
        });
    };

        function initProjectDiary(root = document) {
            const ctx = window.ScaffoldContext?.readContext(root, "project_diary", null);
            if (ctx) {
                state = ctx;
                projectId = ctx.projectId;
                rebuildDiaryMap();
            }
            handleDiaryForm();
            handleDeletes();
            initCarousels();
        }

        const boot = () => initProjectDiary(document);
        if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
        else boot();

        window.addEventListener("scaffold:fragmentLoaded", (e) => {
            const root = e?.detail?.root;
            if (!root || !root.querySelector) return;
            if (!root.querySelector('script[data-scaffold-context=\"project_diary\"]')) return;
            initProjectDiary(root);
        });
    })();
