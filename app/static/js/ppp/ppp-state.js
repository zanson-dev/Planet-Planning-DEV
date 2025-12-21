(() => {
  "use strict";

  const STORAGE_KEY = "ppp_state_v1";
  const MAX_MESSAGES = 50;

  function _safeParse(raw, fallback) {
    try {
      return JSON.parse(raw);
    } catch {
      return fallback;
    }
  }

  function loadState() {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return { open: false, messages: [], suggestions: [] };
    }
    const state = _safeParse(raw, { open: false, messages: [], suggestions: [] });
    state.open = Boolean(state.open);
    state.messages = Array.isArray(state.messages) ? state.messages.slice(-MAX_MESSAGES) : [];
    state.suggestions = Array.isArray(state.suggestions) ? state.suggestions : [];
    return state;
  }

  function saveState(state) {
    const payload = {
      open: Boolean(state.open),
      messages: Array.isArray(state.messages) ? state.messages.slice(-MAX_MESSAGES) : [],
      suggestions: Array.isArray(state.suggestions) ? state.suggestions : [],
    };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
  }

  function addMessage(state, message) {
    const next = loadState();
    next.open = Boolean(state.open);
    next.suggestions = Array.isArray(state.suggestions) ? state.suggestions : [];
    next.messages = (next.messages || []).concat([message]).slice(-MAX_MESSAGES);
    saveState(next);
    return next;
  }

  function setOpen(state, open) {
    const next = loadState();
    next.messages = state.messages || next.messages;
    next.suggestions = state.suggestions || next.suggestions;
    next.open = Boolean(open);
    saveState(next);
    return next;
  }

  function setSuggestions(state, suggestions) {
    const next = loadState();
    next.open = state.open;
    next.messages = state.messages || [];
    next.suggestions = Array.isArray(suggestions) ? suggestions : [];
    saveState(next);
    return next;
  }

  window.PPPState = {
    loadState,
    saveState,
    addMessage,
    setOpen,
    setSuggestions,
  };
})();
