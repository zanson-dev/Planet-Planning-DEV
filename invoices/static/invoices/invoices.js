(() => {
  "use strict";

  function flash(msg, kind = "info") {
    const el = document.querySelector("[data-inv-flash]");
    if (!el) return;
    el.hidden = false;
    el.dataset.kind = kind;
    el.textContent = msg;
    window.clearTimeout(flash._t);
    flash._t = window.setTimeout(() => {
      el.hidden = true;
      el.textContent = "";
      el.dataset.kind = "";
    }, 2500);
  }

  function addOutgoingLineRow(table) {
    const tbody = table?.querySelector("tbody");
    if (!tbody) return;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>
        <input class="inv-input" name="line_description" value="">
        <input type="hidden" name="line_source_id" value="">
      </td>
      <td><input class="inv-input" name="line_quantity" value="1"></td>
      <td><input class="inv-input" name="line_unit" value="st"></td>
      <td><input class="inv-input" name="line_unit_price" value="0"></td>
      <td><input class="inv-input" name="line_type" value="manual"></td>
    `;
    tbody.appendChild(tr);
  }

  document.addEventListener("click", (e) => {
    const btn = e.target?.closest?.("[data-inv-add-line]");
    if (!btn) return;
    e.preventDefault();

    const table = document.getElementById("linesTable");
    if (table) addOutgoingLineRow(table);
  });

  async function ajaxSaveOutgoing(form, submitter) {
    const saveBtn =
      (submitter && submitter.matches?.("[data-inv-save-btn]") ? submitter : null) ||
      document.querySelector(`[data-inv-save-btn][form="${CSS.escape(form.id)}"]`) ||
      form.querySelector("[data-inv-save-btn]");
    if (saveBtn) {
      saveBtn.disabled = true;
      saveBtn.dataset.prevTitle = saveBtn.getAttribute("title") || "";
      saveBtn.setAttribute("title", "Saving…");
      saveBtn.setAttribute("aria-busy", "true");
    }
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { "X-Requested-With": "fetch" },
        body: new FormData(form),
      });

      if (!res.ok) {
        const text = await res.text();
        flash(text || `Save failed (${res.status})`, "error");
        return;
      }

      const payload = await res.json();
      if (payload?.status !== "success") {
        flash("Save failed", "error");
        return;
      }

      const pdfUrl = payload?.pdf_url;
      const pdfFrame = document.querySelector("[data-inv-pdf-frame]");
      const openPdfLink = document.querySelector("[data-inv-open-pdf]");
      if (pdfUrl && pdfFrame) {
        const bust = `${pdfUrl}?t=${Date.now()}`;
        pdfFrame.setAttribute("src", bust);
        if (openPdfLink) openPdfLink.setAttribute("href", bust);
      }

      const inv = payload?.invoice || {};
      const versionSelect = document.querySelector("[data-inv-version-select]");
      const openVersion = document.querySelector("[data-inv-open-version]");
      const invoiceId = inv.invoice_id;

      if (versionSelect && Array.isArray(inv.versions) && invoiceId) {
        versionSelect.innerHTML = "";
        for (const v of inv.versions) {
          const opt = document.createElement("option");
          opt.value = `/invoices/files/outgoing/${invoiceId}/version/${v.version}`;
          opt.textContent = `v${v.version} — ${v.created_at}`;
          versionSelect.appendChild(opt);
        }
        if (openVersion && versionSelect.value) openVersion.setAttribute("href", versionSelect.value);
      }

      flash("Saved (new version created)", "success");
    } catch (err) {
      flash("Save failed (network error)", "error");
    } finally {
      if (saveBtn) {
        saveBtn.disabled = false;
        saveBtn.setAttribute("title", saveBtn.dataset.prevTitle || "Save (new version)");
        saveBtn.removeAttribute("aria-busy");
      }
    }
  }

  document.addEventListener("submit", (e) => {
    const form = e.target;
    if (!(form instanceof HTMLFormElement)) return;
    if (!form.matches("[data-inv-ajax-save]")) return;
    e.preventDefault();
    ajaxSaveOutgoing(form, e.submitter);
  });

  document.addEventListener("change", (e) => {
    const sel = e.target?.closest?.("[data-inv-version-select]");
    if (!sel) return;
    const value = sel.value;
    const open = document.querySelector("[data-inv-open-version]");
    if (open && value) open.setAttribute("href", value);

    const pdfFrame = document.querySelector("[data-inv-pdf-frame]");
    if (pdfFrame && value) {
      pdfFrame.setAttribute("src", `${value}?t=${Date.now()}`);
    }
  });

  function parseCostCatMap() {
    const el = document.querySelector("[data-inv-cost-cat-map]");
    if (!el) return {};
    try {
      return JSON.parse(el.textContent || "{}") || {};
    } catch {
      return {};
    }
  }

  function parseProjectDefaultAccount() {
    const el = document.querySelector("[data-inv-project-default-account]");
    if (!el) return null;
    try {
      const obj = JSON.parse(el.textContent || "{}") || {};
      return obj.account_number || null;
    } catch {
      return null;
    }
  }

  function applyDefaultAccountToSplitRows() {
    const wrap = document.querySelector("[data-inv-split-wrap]");
    if (!wrap) return;
    const acct = parseProjectDefaultAccount();
    if (!acct) return;
    wrap.querySelectorAll("tbody tr").forEach((tr) => {
      const catSel = tr.querySelector("[data-inv-split-category]");
      if (catSel && String(catSel.value || "").trim()) return;
      const sel = tr.querySelector("[data-inv-split-account]");
      if (!sel) return;
      if (String(sel.value || "").trim()) return;
      sel.value = acct;
    });
  }

  function recalcIncomingSplit() {
    const wrap = document.querySelector("[data-inv-split-wrap]");
    if (!wrap) return;
    const totalEl = wrap.querySelector("[data-inv-split-total]");
    const diffEl = wrap.querySelector("[data-inv-split-diff]");
    const expectedRaw = wrap.getAttribute("data-inv-split-expected") || "";
    const expected = expectedRaw ? Number(String(expectedRaw).replace(",", ".")) : null;

    let total = 0;
    const inputs = wrap.querySelectorAll("[data-inv-split-amount]");
    inputs.forEach((inp) => {
      const v = String(inp.value || "").trim();
      if (!v) return;
      const n = Number(v.replace(",", "."));
      if (!Number.isFinite(n)) return;
      total += n;
    });

    if (totalEl) totalEl.textContent = total.toFixed(2);
    if (diffEl) {
      if (expected === null || !Number.isFinite(expected)) {
        diffEl.textContent = "n/a";
      } else {
        diffEl.textContent = (total - expected).toFixed(2);
      }
    }
  }

  function addIncomingSplitRow() {
    const table = document.getElementById("incomingSplitTable");
    const wrap = document.querySelector("[data-inv-split-wrap]");
    if (!table || !wrap) return;
    const tbody = table.querySelector("tbody");
    if (!tbody) return;

    const firstRow = tbody.querySelector("tr");
    if (!firstRow) return;

    const tr = firstRow.cloneNode(true);
    tr.querySelectorAll("input").forEach((i) => (i.value = ""));
    tr.querySelectorAll("select").forEach((s) => (s.value = ""));
    tbody.appendChild(tr);
    recalcIncomingSplit();
  }

  document.addEventListener("click", (e) => {
    const addBtn = e.target?.closest?.("[data-inv-add-split]");
    if (addBtn) {
      e.preventDefault();
      addIncomingSplitRow();
      return;
    }

    const rmBtn = e.target?.closest?.("[data-inv-remove-split]");
    if (!rmBtn) return;
    e.preventDefault();
    const tr = rmBtn.closest("tr");
    const tbody = tr?.parentElement;
    if (!tr || !tbody) return;
    if (tbody.querySelectorAll("tr").length <= 1) {
      tr.querySelectorAll("input").forEach((i) => (i.value = ""));
      tr.querySelectorAll("select").forEach((s) => (s.value = ""));
    } else {
      tr.remove();
    }
    recalcIncomingSplit();
  });

  document.addEventListener("input", (e) => {
    if (e.target?.matches?.("[data-inv-split-amount]")) {
      recalcIncomingSplit();
    }
  });

  document.addEventListener("change", (e) => {
    const sel = e.target?.closest?.("[data-inv-split-category]");
    if (!sel) return;
    const row = sel.closest("tr");
    const acct = row?.querySelector?.("[data-inv-split-account]");
    if (!acct) return;

    if (String(acct.value || "").trim()) return;
    const map = parseCostCatMap();
    const key = String(sel.value || "").trim();
    if (!key) return;
    const mapped = map[key] || map[Number(key)] || "";
    if (mapped) acct.value = mapped;
  });

  document.addEventListener("DOMContentLoaded", () => {
    recalcIncomingSplit();
    applyDefaultAccountToSplitRows();
  });
})();
