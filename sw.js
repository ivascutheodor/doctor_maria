// Service worker: lets the game open with no internet.
//
// A service worker is a small script the browser keeps running next to the page.
// It sees every file request. On first install it saves all game files in a cache
// on the iPad. After that, each request is answered from the cache at once
// (fast, works offline), and in the background it fetches a fresh copy for next
// time ("stale-while-revalidate"). When a new version is published, open pages reload once.

// Bump this name whenever files change, so the iPad downloads the new version.
const CACHE = "clinica-v15";
const FISIERE = [
  "./", "index.html", "manifest.webmanifest", "css/joc.css", "css/laborator.css", "css/gradina.css", "css/calendar.css",
  "js/main.js", "js/stare.js", "js/aleator.js", "js/cazuri.js", "js/vizita.js", "js/pacienti.js", "js/ui.js", "js/laborator.js", "js/miscare.js",
  "js/gradina.js", "js/magazin.js", "js/decor.js", "js/zile.js", "js/calendar.js", "js/cadou.js",
  "assets/camera.svg", "assets/muffy.svg", "assets/muffy_doarme.svg", "assets/maria.svg",
  "assets/laborator.svg", "assets/muffy_lab.svg", "assets/maria_lab.svg",
  "assets/gradina.svg", "assets/gradina_aproape.svg", "assets/muffy_gradina.svg", "assets/gradina.json",
  "assets/magazin.svg", "assets/magazin_rafturi.svg",
  "assets/icon-180.png", "assets/icon-192.png", "assets/icon-512.png",
  "assets/fonturi/nunito-latin.woff2", "assets/fonturi/nunito-latin-ext.woff2",
  ...[
    "bio_01_alcatuirea_corpului_uman", "bio_02_sistemul_nervos", "bio_03_analizatorii",
    "bio_04_glandele_endocrine", "bio_05_miscarea", "bio_06_digestia_si_absorbtia",
    "chim_00_introducere", "chim_01_alcani", "chim_02_alchene", "chim_03_alchine", "chim_04_alcadiene",
  ].map((c) => `probleme/${c}.json`),
];

self.addEventListener("install", (e) => {
  // cache: "reload" skips the browser's own HTTP cache. GitHub Pages lets browsers keep
  // files for 10 minutes, so without it a new version could be filled with old files
  // (e.g. a new index.html next to an old main.js) and stay that way.
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(FISIERE.map((f) => new Request(f, { cache: "reload" }))))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    const vechi = (await caches.keys()).filter((k) => k !== CACHE);
    await Promise.all(vechi.map((k) => caches.delete(k)));
    await self.clients.claim();
    // An old cache means this is an update, so any open page was drawn from the OLD files.
    // Reload it from here: pages saved before v6 have no code of their own that reloads,
    // so they kept showing the old game (rooms still locked) until opened a second time.
    // Do not await navigate(): the reload needs this worker active, and the worker only
    // becomes active when waitUntil ends, so each would wait for the other forever.
    if (!vechi.length) return;
    const pagini = await self.clients.matchAll({ type: "window" });
    for (const p of pagini) p.navigate?.(p.url).catch(() => {});   // main.js also reloads, as a fallback
  })());
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    caches.open(CACHE).then(async (cache) => {
      const salvat = await cache.match(e.request, { ignoreSearch: true });
      const proaspat = fetch(e.request, { cache: "no-cache" })   // ask the server, not the HTTP cache
        .then((r) => { if (r.ok) cache.put(e.request, r.clone()); return r; })
        .catch(() => salvat);
      if (salvat) { e.waitUntil(proaspat); return salvat; }
      return proaspat;
    }),
  );
});
