const CACHE_NAME = "n3-studio-tutor-v169";
const IMMUTABLE_CACHE = "zen-immutable-v1";
const BUILD_STAMP = "2026-12-24_ae3433b4aba10e_748a620f_47ce8a_eb6b3981";
const CORE_SHELL = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-monochrome-192.png",
  "./icon-monochrome-512.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache =>
      Promise.all(
        CORE_SHELL.map(url =>
          fetch(url, { cache: "no-store" })
            .then(res => (res && res.ok ? cache.put(url, res) : null))
            .catch(() => {})
        )
      )
    )
  );
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k.startsWith("n3-studio-tutor-") && k !== CACHE_NAME).map(k => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("message", event => {
  if (event.data === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  // Permanent Cache-First for Google Fonts (survives daily app updates -> 0ms offline typography!)
  if (url.origin === "https://fonts.googleapis.com" || url.origin === "https://fonts.gstatic.com") {
    event.respondWith(
      caches.open(IMMUTABLE_CACHE).then(cache =>
        cache.match(req).then(cached => {
          if (cached) return cached;
          return fetch(req).then(res => {
            if (res && (res.status === 200 || res.type === "opaque")) {
              cache.put(req, res.clone()).catch(() => {});
            }
            return res;
          }).catch(() => cached);
        })
      )
    );
    return;
  }

  if (url.origin !== self.location.origin) return;

  // Serve HTTP Range requests (always sent by Chrome/Android <audio>!) from CacheStorage when already cached -> 100% Airplane Mode playback
  if (req.headers.has("range")) {
    if (!url.pathname.endsWith(".mp3")) return;
    event.respondWith(
      caches.match(req.url).then(hit => hit || caches.match(url.pathname)).then(hit => {
        if (!hit) return fetch(req);
        return hit.arrayBuffer().then(buf => {
          const total = buf.byteLength;
          const m = /bytes=(\d*)-(\d*)/.exec(req.headers.get("range") || "");
          let start = 0;
          let end = total - 1;
          if (m) {
            if (m[1] === "" && m[2] !== "") {
              const suffix = parseInt(m[2], 10);
              start = Math.max(0, total - suffix);
            } else {
              start = m[1] ? parseInt(m[1], 10) : 0;
              end = m[2] ? Math.min(total - 1, parseInt(m[2], 10)) : total - 1;
            }
          }
          if (total <= 0 || start >= total || start > end) {
            return new Response("", { status: 416, headers: { "Content-Range": `bytes */${total}` } });
          }
          return new Response(buf.slice(start, end + 1), {
            status: 206,
            statusText: "Partial Content",
            headers: {
              "Content-Type": hit.headers.get("Content-Type") || "audio/mpeg",
              "Content-Range": `bytes ${start}-${end}/${total}`,
              "Accept-Ranges": "bytes",
              "Content-Length": String(end - start + 1)
            }
          });
        });
      })
    );
    return;
  }

  if (url.pathname.includes("/api/") || url.pathname.includes("/audio/sleep/") || url.pathname.includes("/audio/jpdeep/") || url.pathname.endsWith("daily_radio.mp3") || url.pathname.endsWith(".mp4") || url.pathname.endsWith("daily_radio_meta.json")) return;

  // Network-First with offline fallback for encrypted body_vault.enc (always fresh online, resilient on flights)
  if (url.pathname.endsWith("body_vault.enc")) {
    event.respondWith(
      fetch(req, { cache: "no-store" }).then(res => {
        if (res && res.status === 200) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then(c => c.put("./body_vault.enc", copy)).catch(() => {});
        }
        return res;
      }).catch(() => caches.match("./body_vault.enc"))
    );
    return;
  }

  // Persistent Cache-First keyed by ?v=<hash> for short studio MP3s, icons, story posters, and WebVTT subtitles
  if (url.pathname.endsWith(".mp3") || url.pathname.endsWith(".png") || url.pathname.endsWith(".jpg") || url.pathname.endsWith(".webp") || url.pathname.endsWith(".vtt")) {
    const targetCache = (url.searchParams.has("v") || url.pathname.endsWith(".mp3") || url.pathname.endsWith(".vtt")) ? IMMUTABLE_CACHE : CACHE_NAME;
    event.respondWith(
      caches.match(req.url).then(cached => cached || caches.match(req)).then(cached => {
        if (cached) return cached;
        return fetch(req, { cache: "no-store" }).then(res => {
          if (res && res.status === 200) {
            const copy = res.clone();
            caches.open(targetCache).then(c => c.put(req, copy)).catch(() => {});
          }
          return res;
        });
      })
    );
    return;
  }

  // Explicit edition-bust (?v=...) always fetches fresh HTML from network first
  if (url.searchParams.has("v") || url.searchParams.has("refresh")) {
    event.respondWith(
      fetch(req, { cache: "no-store" }).then(res => {
        if (res && res.status === 200) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then(c => c.put("./index.html", copy)).catch(() => {});
        }
        return res;
      }).catch(() => caches.match("./index.html"))
    );
    return;
  }

  // Fast Network-First (2.2s timeout -> offline cache fallback) for HTML document navigation so daily updates appear on first paint; SWR for manifest
  const isDocNav = req.mode === "navigate" || url.pathname.endsWith("/") || url.pathname.endsWith("/index.html");
  if (isDocNav) {
    event.respondWith(
      caches.open(CACHE_NAME).then(async cache => {
        const netFetch = fetch("./index.html", { cache: "no-cache" })
          .then(res => {
            if (res && res.status === 200) {
              cache.put("./index.html", res.clone()).catch(() => {});
              cache.put("./", res.clone()).catch(() => {});
              return res;
            }
            return null;
          })
          .catch(() => null);
        const cached = await cache.match("./index.html", { ignoreSearch: true });
        if (!cached) {
          const fresh = await netFetch;
          if (fresh) return fresh;
          return fetch(req);
        }
        const timer = new Promise(resolve => setTimeout(() => resolve(null), 2200));
        const winner = await Promise.race([netFetch, timer]);
        if (winner) return winner;
        event.waitUntil(netFetch);
        return cached;
      })
    );
    return;
  }

  event.respondWith(
    caches.open(CACHE_NAME).then(async cache => {
      const cached = await cache.match(req);
      const netFetch = fetch(req, { cache: "no-cache" })
        .then(res => {
          if (res && res.status === 200) {
            cache.put(req, res.clone()).catch(() => {});
          }
          return res;
        })
        .catch(() => null);
      if (cached) {
        event.waitUntil(netFetch);
        return cached;
      }
      const fresh = await netFetch;
      if (fresh) return fresh;
      return cache.match("./index.html");
    })
  );
});
