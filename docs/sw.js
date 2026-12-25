const CACHE_NAME = "olirm-shell-v40";
const STATIC_ASSETS = [
  "./manifest.webmanifest",
  "./icon-192.png?v=9",
  "./icon-512.png?v=9",
  "./favicon.png?v=9",
  "./favicon.svg?v=9",
  "./audio-worklet.js?v=6",
  "./app.js?v=37",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(STATIC_ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (!req || req.method !== "GET") return;

  let url;
  try {
    url = new URL(req.url);
  } catch (_) {
    return;
  }
  if (url.origin !== self.location.origin) return;
  if (url.pathname.endsWith("/backend.json") || url.pathname === "/backend.json") return;
  if (url.pathname.startsWith("/api/")) return;
  if (url.pathname.startsWith("/resources/")) return;

  const isNavOrCode =
    req.mode === "navigate" ||
    url.pathname.endsWith("/") ||
    url.pathname.endsWith(".html") ||
    url.pathname.endsWith(".js");

  if (isNavOrCode) {
    const isHtmlNav =
      req.mode === "navigate" ||
      url.pathname.endsWith("/") ||
      url.pathname.endsWith(".html");
    const netFetch = fetch(req).then((resp) => {
      if (
        resp &&
        resp.ok &&
        resp.type === "basic" &&
        (isHtmlNav || url.pathname.endsWith("audio-worklet.js") || url.pathname.endsWith("app.js"))
      ) {
        const clone = resp.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(req, clone)).catch(() => {});
      }
      return resp;
    });
    if (isHtmlNav) {
      event.waitUntil(netFetch.catch(() => {}));
      event.respondWith(
        new Promise((resolve, reject) => {
          let settled = false;
          const timer = setTimeout(() => {
            caches.match(req).then((cached) => {
              if (!settled && cached) {
                settled = true;
                resolve(cached);
              }
            }).catch(() => {});
          }, 1500);
          netFetch.then(
            (resp) => {
              clearTimeout(timer);
              if (!settled) {
                settled = true;
                resolve(resp);
              }
            },
            (err) => {
              clearTimeout(timer);
              if (!settled) {
                caches.match(req).then((cached) => {
                  if (cached) {
                    settled = true;
                    resolve(cached);
                  } else {
                    settled = true;
                    reject(err);
                  }
                }).catch(() => {
                  settled = true;
                  reject(err);
                });
              }
            }
          );
        })
      );
      return;
    }
    event.respondWith(netFetch.catch(() => caches.match(req)));
    return;
  }

  event.respondWith(
    caches.match(req).then((cached) => {
      if (cached) return cached;
      return fetch(req).then((resp) => {
        if (resp && resp.ok && resp.type === "basic") {
          const clone = resp.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, clone)).catch(() => {});
        }
        return resp;
      });
    })
  );
});
