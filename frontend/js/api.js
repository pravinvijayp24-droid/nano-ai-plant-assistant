/**
 * Nano AI Plant Assistant — REST API Client
 * Uses same origin when served by FastAPI, or http://127.0.0.1:8000 when opened directly.
 */
(function (global) {
  const isHttpServed = window.location.protocol === "http:" || window.location.protocol === "https:";
  const isLocalDevFile =
    !isHttpServed ||
    ((window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") &&
      window.location.port !== "" &&
      window.location.port !== "8080" &&
      window.location.port !== "8000" &&
      window.location.port === "5500");
  // In production (Render, Railway, custom HTTPS domain) and when served by FastAPI,
  // use relative same-origin routes ("") to eliminate CORS issues completely.
  const API_BASE = isLocalDevFile ? "http://127.0.0.1:8080" : "";

  const TOKEN_KEY = "nano_ai_auth_token";

  function getToken() {
    try {
      return localStorage.getItem(TOKEN_KEY) || "";
    } catch {
      return "";
    }
  }

  function setToken(token) {
    try {
      if (token) localStorage.setItem(TOKEN_KEY, token);
      else localStorage.removeItem(TOKEN_KEY);
    } catch {
      // Ignore storage restrictions
    }
  }

  function authHeaders(extra = {}) {
    const token = getToken();
    return token ? { ...extra, Authorization: `Bearer ${token}` } : { ...extra };
  }

  async function requestJson(path, options = {}) {
    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: authHeaders({
        ...(options.body && !(options.body instanceof FormData) ? { "Content-Type": "application/json" } : {}),
        ...(options.headers || {}),
      }),
    });

    let data = null;
    try {
      data = await res.json();
    } catch {
      data = null;
    }

    if (!res.ok) {
      const detail = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
      throw new Error(detail);
    }
    return data;
  }

  function uploadPredict(file, onProgress) {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${API_BASE}/predict`, true);

      const token = getToken();
      if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);

      xhr.upload.addEventListener("progress", (evt) => {
        if (evt.lengthComputable && typeof onProgress === "function") {
          const pct = Math.round((evt.loaded / evt.total) * 100);
          onProgress(pct, pct < 100 ? "Uploading leaf image..." : "Running AI pipeline...");
        }
      });

      xhr.addEventListener("load", () => {
        let parsed = null;
        try {
          parsed = JSON.parse(xhr.responseText);
        } catch {
          parsed = null;
        }
        if (xhr.status >= 200 && xhr.status < 300 && parsed) {
          resolve(parsed);
        } else {
          reject(new Error((parsed && (parsed.detail || parsed.message)) || `Server returned ${xhr.status}`));
        }
      });

      xhr.addEventListener("error", () => {
        const target = API_BASE || window.location.origin;
        reject(new Error(`Could not reach the AI backend API at ${target}. Please check your connection or retry in a moment.`));
      });

      xhr.addEventListener("timeout", () => {
        reject(new Error("Prediction request timed out. Please try a smaller image."));
      });

      xhr.timeout = 90000;
      const form = new FormData();
      form.append("file", file);
      xhr.send(form);
    });
  }

  function resolveImageUrl(path) {
    if (!path) return "";
    if (/^https?:\/\//i.test(path) || path.startsWith("data:") || path.startsWith("blob:")) return path;
    return `${API_BASE}${path}`;
  }

  global.NanoAPI = {
    API_BASE,
    getToken,
    setToken,
    resolveImageUrl,
    health: () => requestJson("/health"),
    reloadModel: () => requestJson("/api/model/reload", { method: "POST" }),
    stats: () => requestJson("/api/stats"),
    plants: (search = "", category = "All") =>
      requestJson(`/api/plants?search=${encodeURIComponent(search)}&category=${encodeURIComponent(category)}`),
    medicines: (search = "", category = "All") =>
      requestJson(`/api/medicines?search=${encodeURIComponent(search)}&category=${encodeURIComponent(category)}`),
    history: (search = "", status = "all") =>
      requestJson(`/api/history?search=${encodeURIComponent(search)}&status=${encodeURIComponent(status)}`),
    historyItem: (id) => requestJson(`/api/history/${id}`),
    deleteHistory: (id) => requestJson(`/api/history/${id}`, { method: "DELETE" }),
    diseaseMap: () => requestJson("/api/disease-map"),
    nearbyShops: (lat, lng, medicine = "", radius = 12000) =>
      requestJson(
        `/api/nearby-shops?lat=${encodeURIComponent(lat)}&lng=${encodeURIComponent(lng)}&radius=${encodeURIComponent(radius)}&medicine=${encodeURIComponent(medicine)}`
      ),
    sensors: () => requestJson("/api/sensors"),
    addSensor: (payload) =>
      requestJson("/api/sensors", { method: "POST", body: JSON.stringify(payload) }),
    logActivity: (action, detail) =>
      requestJson("/api/activity", { method: "POST", body: JSON.stringify({ action, detail }) }).catch(() => null),
    login: (email, password) =>
      requestJson("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
    register: (name, email, password) =>
      requestJson("/api/auth/register", { method: "POST", body: JSON.stringify({ name, email, password }) }),
    resetPassword: (email, new_password) =>
      requestJson("/api/auth/reset-password", { method: "POST", body: JSON.stringify({ email, new_password }) }),
    me: () => requestJson("/api/auth/me"),
    logout: () => requestJson("/api/auth/logout", { method: "POST" }),
    predict: uploadPredict,
  };
})(window);
