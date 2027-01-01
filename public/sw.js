// Offline copy of DotMail. Pages always come from the network when it is
// reachable; the saved copy is used only when the request fails.
const CACHE = "dotmail-offline-v1";
const MAX_ENTRIES = 150;
const LEGACY = [/^workbox-precache/, /^dotmail-static-assets$/, /^workbox-runtime/];
const isPage = (response) =>
  response.ok &&
  !response.redirected &&
  (response.headers.get("content-type") || "").includes("text/html");

// Saves a page only after every file it loads is saved, so the offline copy
// is never a new page with missing scripts.
async function savePage(pathname, response) {
  const html = await response.clone().text();
  const assets = new Set(html.match(/\/assets\/[\w.$-]+\.(?:js|css)/g) || []);
  const cache = await caches.open(CACHE);
  for (const path of assets) {
    if (!(await cache.match(path))) await cache.add(path);
  }
  await cache.put(pathname, response);

  const removable = (await cache.keys()).filter((entry) => {
    const path = new URL(entry.url).pathname;
    return path.startsWith("/assets/") && !assets.has(path);
  });
  for (const old of removable.slice(0, Math.max(0, removable.length - MAX_ENTRIES))) {
    await cache.delete(old);
  }
}

async function saveHome() {
  const response = await fetch("/", { cache: "no-store" });
  if (!isPage(response)) throw new Error("home page unavailable");
  await savePage("/", response);
  const cache = await caches.open(CACHE);
  await cache.addAll(["/favicon.ico", "/site.webmanifest"]);
}

self.addEventListener("install", (event) => {
  event.waitUntil(saveHome().then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      for (const name of await caches.keys()) {
        if (LEGACY.some((pattern) => pattern.test(name))) await caches.delete(name);
      }
      await self.clients.claim();
    })(),
  );
});

async function page(event, pathname) {
  try {
    const response = await fetch(event.request);
    if (isPage(response)) event.waitUntil(savePage(pathname, response.clone()).catch(() => {}));
    return response;
  } catch {
    const saved = await caches.match(pathname);
    return (
      saved ||
      new Response(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Offline - DotMail</title><p>This page is not saved for offline use. <a href="/">Open the generator</a></p></html>',
        { status: 503, headers: { "content-type": "text/html; charset=utf-8" } },
      )
    );
  }
}

async function asset(event) {
  const saved = await caches.match(event.request);
  if (saved) return saved;
  const response = await fetch(event.request);
  const type = response.headers.get("content-type") || "";
  if (response.ok && !type.includes("text/html")) {
    const copy = response.clone();
    event.waitUntil(
      caches
        .open(CACHE)
        .then((cache) => cache.put(event.request, copy))
        .catch(() => {}),
    );
  }
  return response;
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin) return;
  if (/^\/(?:api\/|~)/.test(url.pathname) || url.pathname === "/sitemap.xml") return;
  if (request.mode === "navigate") event.respondWith(page(event, url.pathname));
  // Names under /assets/ contain a content hash, so a saved file never goes stale.
  else if (url.pathname.startsWith("/assets/")) event.respondWith(asset(event));
});
