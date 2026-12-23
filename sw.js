// Service worker: lets the game open with no internet.
//
// A service worker is a small script the browser keeps running next to the page.
// It sees every file request. On first install it saves all game files in a cache
// on the iPad. After that, each request is answered from the cache at once
// (fast, works offline), and in the background it fetches a fresh copy for next
// time ("stale-while-revalidate"). So updates arrive by themselves on the next launch.

// Bump this name whenever files change, so the iPad downloads the new version.
const CACHE = "clinica-v10";
const FISIERE = [
  "./", "index.html", "manifest.webmanifest", "css/joc.css", "css/laborator.css", "css/gradina.css",
  "js/main.js", "js/stare.js", "js/aleator.js", "js/cazuri.js", "js/vizita.js", "js/pacienti.js", "js/ui.js", "js/laborator.js", "js/miscare.js",
  "js/gradina.js", "js/magazin.js", "js/decor.js",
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
  e.waitUntil(
    caches.keys()
      .then((chei) => Promise.all(chei.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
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
