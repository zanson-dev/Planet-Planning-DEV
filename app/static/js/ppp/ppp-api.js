(() => {
  "use strict";

  function csrfToken() {
    const el = document.querySelector('meta[name="csrf-token"]');
    return el ? (el.getAttribute("content") || "") : "";
  }

  function _postJson(url, payload, timeoutMs = 15000) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    const token = csrfToken();
    const headers = { "Content-Type": "application/json" };
    if (token) headers["X-CSRF-Token"] = token;
    return fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(payload || {}),
      signal: controller.signal,
    })
      .then((res) => {
        clearTimeout(timer);
        if (!res.ok) {
          return res.json().catch(() => ({})).then((data) => {
            throw new Error(data.error || `PPP request failed (${res.status})`);
          });
        }
        return res.json();
      })
      .catch((err) => {
        clearTimeout(timer);
        throw err;
      });
  }

  function sendMessage(payload) {
    return _postJson("/api/ppp/message", payload);
  }

  function getSuggestions(payload) {
    return _postJson("/api/ppp/suggestions", payload);
  }

  function sendFeedback(payload) {
    return _postJson("/api/ppp/feedback", payload);
  }

  function getRepoWorkflow(timeoutMs = 8000) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    return fetch("/api/ppp/repo-workflow", { signal: controller.signal })
      .then((res) => {
        clearTimeout(timer);
        if (!res.ok) {
          return res.json().catch(() => ({})).then((data) => {
            throw new Error(data.error || `PPP request failed (${res.status})`);
          });
        }
        return res.json();
      })
      .catch((err) => {
        clearTimeout(timer);
        throw err;
      });
  }

  function getStatus(timeoutMs = 8000) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    return fetch("/api/ppp/status", { signal: controller.signal })
      .then((res) => {
        clearTimeout(timer);
        if (!res.ok) {
          return res.json().catch(() => ({})).then((data) => {
            throw new Error(data.error || `PPP request failed (${res.status})`);
          });
        }
        return res.json();
      })
      .catch((err) => {
        clearTimeout(timer);
        throw err;
      });
  }

  window.PPPApi = {
    sendMessage,
    getSuggestions,
    sendFeedback,
    getRepoWorkflow,
    getStatus,
  };
})();
