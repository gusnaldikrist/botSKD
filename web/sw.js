/* Service Worker — botSKD web simulation v1.1
   Static shell: cache-first + background revalidate.
   Data JSON: network-first with bank_hash-keyed cache versioning. */

const CACHE_VERSION = "botskd-v2.0";
const SHELL_CACHE = `botskd-shell-${CACHE_VERSION}`;
const DATA_CACHE_PREFIX = "botskd-data-";
let activeDataCache = `${DATA_CACHE_PREFIX}v1`;
let cacheQueue = Promise.resolve();

const APP_SHELL = [
  "./",
  "./index.html",
  "./css/styles.css",
  "./js/engine.js",
  "./js/storage.js",
  "./js/app.js",
  "./icon.svg",
  "./manifest.webmanifest",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(SHELL_CACHE)
      .then((cache) => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => {
              if (key === SHELL_CACHE) return false;
              if (key.startsWith(DATA_CACHE_PREFIX)) return false;
              return key.startsWith("botskd-");
            })
            .map((key) => caches.delete(key)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("message", (event) => {
  if (event.data === "SKIP_WAITING") self.skipWaiting();
});

async function cacheDataResponse(request, response) {
  if (!response || !response.ok) return;
  try {
    if (request.url.endsWith("/data/web_meta.json")) {
      const meta = await response.clone().json();
      if (meta && typeof meta.bank_hash === "string" && meta.bank_hash) {
        const nextCache = `${DATA_CACHE_PREFIX}${meta.bank_hash}`;
        if (nextCache !== activeDataCache) {
          const oldCache = await caches.open(activeDataCache);
          const oldRequests = await oldCache.keys();
          const newCache = await caches.open(nextCache);
          for (const oldRequest of oldRequests) {
            const oldResponse = await oldCache.match(oldRequest);
            if (oldResponse) await newCache.put(oldRequest, oldResponse);
          }
          activeDataCache = nextCache;
          const allKeys = await caches.keys();
          await Promise.all(
            allKeys
              .filter((key) => key.startsWith(DATA_CACHE_PREFIX) && key !== nextCache)
              .map((key) => caches.delete(key)),
          );
        }
      }
    }
    const cache = await caches.open(activeDataCache);
    await cache.put(request, response.clone());
  } catch (_err) {
    /* cache write is best effort */
  }
}

function enqueueDataCache(request, response) {
  cacheQueue = cacheQueue
    .then(() => cacheDataResponse(request, response))
    .catch(() => {});
  return cacheQueue;
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (url.pathname.includes("/data/")) {
    event.respondWith(
      fetch(request)
        .then(async (response) => {
          await enqueueDataCache(request, response.clone());
          return response;
        })
        .catch(async () => {
          const cached = await caches.match(request, { ignoreSearch: true });
          if (cached) return cached;
          return new Response(JSON.stringify({ error: "offline" }), {
            status: 503,
            headers: { "Content-Type": "application/json" },
          });
        }),
    );
    return;
  }

  event.respondWith(
    caches.match(request).then((cached) => {
      const network = fetch(request)
        .then((response) => {
          if (response && response.ok && response.type === "basic") {
            const copy = response.clone();
            caches.open(SHELL_CACHE).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(async () => {
          if (cached) return cached;
          if (request.mode === "navigate") {
            const fallback = await caches.match("./index.html");
            if (fallback) return fallback;
          }
          return new Response("Offline", { status: 503, statusText: "Offline" });
        });
      return cached || network;
    }),
  );
});
