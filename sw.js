// Нужен только чтобы калькулятор открывался без сети. Сначала сеть, при неудаче — копия.
// Запросы к скрипту таблицы не кэшируются.
const CACHE = "calc-v8";
const FILES = ["./", "index.html", "apple-touch-icon.png", "favicon.png"].concat(["Alegreya-400-800-cyrillic","Alegreya-400-800-latin","AlegreyaSans-400-cyrillic","AlegreyaSans-400-latin","AlegreyaSans-500-cyrillic","AlegreyaSans-500-latin","AlegreyaSans-700-cyrillic","AlegreyaSans-700-latin"].map(n => "fonts/" + n + ".woff2")).concat(["print","yarn","box","clip","pencil","spool","bolt","shield","piggy","clock","stack","weight","truck","angry"].map(n => "icons/" + n + ".png"));
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match("index.html"))));
});
