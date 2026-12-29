/**
 * Nano AI Plant Assistant — Progressive Web App Service Worker
 *
 * Caching Policy:
 * - Caches ONLY essential static app-shell assets for fast, reliable loading.
 * - NEVER caches private user data, /api/* responses, /uploads/* images,
 *   /predict AI inference responses, or authenticated requests.
 * - Never fakes AI disease detection offline — returns honest HTTP 503 JSON when offline.
 */

const CACHE_NAME = "nano-ai-shell-v6";
const APP_SHELL_ASSETS = [
  "/",
  "/manifest.json",
  "/css/styles.css",
  "/js/api.js",
  "/js/charts.js",
  "/js/map.js",
  "/js/app.js",
  "/js/pwa.js",
  "/assets/hero-reference.jpg",
  "/icons/icon-192.png",
  "/icons/icon-512.png",
  "/icons/icon-maskable-192.png",
  "/icons/icon-maskable-512.png",
  "/icons/apple-touch-icon.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL_ASSETS))
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith("nano-ai-shell-") && key !== CACHE_NAME)
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

// Allow the page to trigger immediate activation of an updated Service Worker
self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

function isPrivateOrDynamicRequest(url, request) {
  if (request.method !== "GET") return true;
  if (request.headers.get("Authorization")) return true;
  const path = url.pathname;
  return (
    path.startsWith("/predict") ||
    path.startsWith("/api/") ||
    path.startsWith("/uploads/") ||
    path.startsWith("/health") ||
    path.startsWith("/docs") ||
    path.startsWith("/openapi.json")
  );
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  let url;
  try {
    url = new URL(request.url);
  } catch {
    return;
  }

  // Only handle same-origin requests — leave external APIs (Open-Meteo, Leaflet tiles, Fonts) untouched
  if (url.origin !== self.location.origin) {
    return;
  }

  // Never cache AI predictions, uploads, health checks, or private user API responses
  if (isPrivateOrDynamicRequest(url, request)) {
    event.respondWith(
      fetch(request).catch(() => {
        if (url.pathname.startsWith("/predict")) {
          return new Response(
            JSON.stringify({
              detail:
                "You are currently offline. Real AI leaf disease detection requires an active internet connection.",
            }),
            { status: 503, headers: { "Content-Type": "application/json" } }
          );
        }
        return new Response(
          JSON.stringify({
            detail: "Network unavailable. Reconnect to the internet to access live data.",
          }),
          { status: 503, headers: { "Content-Type": "application/json" } }
        );
      })
    );
    return;
  }

  // HTML navigations: Network-first, fall back to cached app shell when offline
  if (request.mode === "navigate" || (request.headers.get("accept") || "").includes("text/html")) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put("/", copy));
          }
          return response;
        })
        .catch(() => caches.match("/"))
    );
    return;
  }

  // Static app-shell assets: Cache-first with background refresh
  event.respondWith(
    caches.match(request).then((cached) => {
      const networkFetch = fetch(request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => cached);

      return cached || networkFetch;
    })
  );
});
