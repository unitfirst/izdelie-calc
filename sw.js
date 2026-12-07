// Нужен только чтобы калькулятор открывался без сети. Сначала сеть, при неудаче — копия.
// Запросы к скрипту таблицы не кэшируются.
const CACHE = "calc-v1.18.1";
const FILES = ["./", "index.html", "ideas.js", "obj3d.js", "apple-touch-icon.png", "favicon.png"].concat( ["Inter-cyrillic","Inter-latin","Midflite-C"].map(n => "fonts/" + n + ".woff2")).concat(["ball", "balloon", "balloon_air", "blocks", "boat", "bunny", "cactus", "car", "castle", "cat", "cloud", "crab", "crown", "cupcake", "dino", "dog", "duck", "flower", "frog", "gear", "gift", "heart", "house", "key", "kite", "lighthouse", "owl", "pawn", "penguin", "pine", "plane", "robot", "rocket", "snowman", "star", "tank", "teddy", "train", "truck2", "turtle", "ufo", "vase"].map(n => "icons/toys/" + n + ".png")).concat(["hook","chart","calc","infill","shapes","license","print","yarn","box","clip","pencil","spool","bolt","shield","piggy","clock","stack","weight","truck","angry","bulb"].map(n => "icons/" + n + ".png"));
FILES.push("icons/onb/heart.webp", "photo-worker.js", "lib/mozjpeg/encode.js", "lib/mozjpeg/meta.js", "lib/mozjpeg/utils.js", "lib/mozjpeg/codec/enc/mozjpeg_enc.js", "lib/mozjpeg/codec/enc/mozjpeg_enc.wasm");
FILES.push(...["vase","gear","key","rocket","pot","organizer","hook","bunny","yarn","spool","printer","layers","heart","star","box","gift","tree","cat","house","cup","lamp","car"].map(n => "icons/line/" + n + ".svg"));
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  // Значки версионированы (?v=N): сначала копия, сеть только если копии нет.
  if (u.pathname.includes("/icons/")) {
    e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); } return r; })));
    return;
  }
  e.respondWith(fetch(e.request, { cache: "no-cache" }).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match("index.html"))));
});
