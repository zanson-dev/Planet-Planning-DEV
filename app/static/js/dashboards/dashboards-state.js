(() => {
  "use strict";

  const MAX_UNDO = 20;
  const state = {
    currentDashboard: null,
    widgets: [],
    selectedWidget: null,
    undoStack: [],
    redoStack: [],
    isDirty: false,
  };

  function _cloneWidgets(widgets) {
    return JSON.parse(JSON.stringify(widgets || []));
  }

  function _snapshot() {
    return _cloneWidgets(state.widgets);
  }

  function _pushUndo() {
    state.undoStack.push(_snapshot());
    if (state.undoStack.length > MAX_UNDO) state.undoStack.shift();
    state.redoStack = [];
  }

  function init(dashboard, widgets) {
    state.currentDashboard = dashboard;
    state.widgets = _cloneWidgets(widgets || []);
    state.selectedWidget = null;
    state.undoStack = [];
    state.redoStack = [];
    state.isDirty = false;
  }

  function setDirty(flag) {
    state.isDirty = Boolean(flag);
  }

  function setWidgets(widgets, pushUndo) {
    if (pushUndo) _pushUndo();
    state.widgets = _cloneWidgets(widgets);
    state.isDirty = Boolean(pushUndo) || state.isDirty;
  }

  function addWidget(widget) {
    _pushUndo();
    state.widgets = state.widgets.concat([JSON.parse(JSON.stringify(widget))]);
    state.isDirty = true;
  }

  function updateWidget(widgetId, patch, pushUndo) {
    if (pushUndo) _pushUndo();
    state.widgets = state.widgets.map((w) => {
      if (String(w.widget_id) !== String(widgetId)) return w;
      return Object.assign({}, w, patch);
    });
    state.isDirty = Boolean(pushUndo) || state.isDirty;
  }

  function removeWidget(widgetId) {
    _pushUndo();
    state.widgets = state.widgets.filter((w) => String(w.widget_id) !== String(widgetId));
    state.isDirty = true;
  }

  function selectWidget(widgetId) {
    state.selectedWidget = widgetId ? String(widgetId) : null;
  }

  function undo() {
    if (!state.undoStack.length) return;
    const prev = state.undoStack.pop();
    state.redoStack.push(_snapshot());
    state.widgets = _cloneWidgets(prev);
    state.isDirty = true;
  }

  function redo() {
    if (!state.redoStack.length) return;
    const next = state.redoStack.pop();
    state.undoStack.push(_snapshot());
    state.widgets = _cloneWidgets(next);
    state.isDirty = true;
  }

  function getState() {
    return state;
  }

  window.DashboardState = {
    init,
    setDirty,
    setWidgets,
    addWidget,
    updateWidget,
    removeWidget,
    selectWidget,
    undo,
    redo,
    getState,
  };
})();
