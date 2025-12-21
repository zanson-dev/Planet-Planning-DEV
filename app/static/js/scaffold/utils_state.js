(() => {
  "use strict";

  const textEncoder = new TextEncoder();
  const textDecoder = new TextDecoder();

  function toBase64(bytes) {
    let binary = "";
    const chunkSize = 0x8000;
    for (let i = 0; i < bytes.length; i += chunkSize) {
      const chunk = bytes.subarray(i, i + chunkSize);
      binary += String.fromCharCode.apply(null, chunk);
    }
    return btoa(binary);
  }

  function fromBase64(base64) {
    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }

  function base64UrlEncodeJson(obj) {
    const json = JSON.stringify(obj);
    const bytes = textEncoder.encode(json);
    return toBase64(bytes).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
  }

  function base64UrlDecodeJson(str) {
    const base64 = str.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((str.length + 3) % 4);
    const bytes = fromBase64(base64);
    const json = textDecoder.decode(bytes);
    return JSON.parse(json);
  }

  function safeJsonParse(text, fallback) {
    try {
      return JSON.parse(text);
    } catch {
      return fallback;
    }
  }

  function storageGetJson(key, fallback) {
    const raw = localStorage.getItem(key);
    if (!raw) return fallback;
    return safeJsonParse(raw, fallback);
  }

  function storageSetJson(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  }

  function clamp(n, min, max) {
    return Math.max(min, Math.min(max, n));
  }

  function debounce(fn, waitMs) {
    let t = null;
    return (...args) => {
      if (t) clearTimeout(t);
      t = setTimeout(() => fn(...args), waitMs);
    };
  }

  function uid(prefix = "id") {
    return `${prefix}_${Math.random().toString(16).slice(2)}_${Date.now().toString(16)}`;
  }

  function qs(sel, root = document) {
    return root.querySelector(sel);
  }

  function qsa(sel, root = document) {
    return Array.from(root.querySelectorAll(sel));
  }

  function isSameOriginUrl(urlStr) {
    try {
      const url = new URL(urlStr, window.location.href);
      return url.origin === window.location.origin;
    } catch {
      return false;
    }
  }

  window.ScaffoldUtils = {
    base64UrlEncodeJson,
    base64UrlDecodeJson,
    storageGetJson,
    storageSetJson,
    clamp,
    debounce,
    uid,
    qs,
    qsa,
    isSameOriginUrl,
  };

  function readContext(root, name, fallback = {}) {
    const r = root && root.querySelector ? root : document;
    const sel = `script[type="application/json"][data-scaffold-context="${CSS.escape(name)}"]`;
    const el = r.querySelector(sel) || document.querySelector(sel);
    if (!el) return fallback;
    try {
      return JSON.parse(el.textContent || "{}");
    } catch {
      return fallback;
    }
  }

  window.ScaffoldContext = { readContext };
})();
