// «Окупаемость и копилка» → «Загрузка принтера»: по заказам / своё значение, 0 разрешён. node dayload.mjs <корень> <папка кадров>
import http from "http"; import fs from "fs"; import path from "path";
import { chromium } from "playwright-core";
const ROOT = path.resolve(process.argv[2]), OUT = process.argv[3]; fs.mkdirSync(OUT, { recursive: true });
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".png": "image/png", ".webp": "image/webp", ".woff2": "font/woff2", ".svg": "image/svg+xml" }[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const browser = await chromium.launch({ channel: "chrome", headless: true });
const ctx = await browser.newContext({ serviceWorkers: "block" });
await ctx.addInitScript(() => { try { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } catch (e) {} });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const page = await ctx.newPage(); const errs = []; page.on("pageerror", e => errs.push(String(e)));
await page.setViewportSize({ width: 1440, height: 900 });
await page.goto("http://127.0.0.1:" + site.address().port + "/index.html"); await page.waitForTimeout(800);
ok("0. без ошибок при загрузке (calc до объявления orders)", errs.length === 0, errs.join(" | "));
const st = () => page.evaluate(() => ({ mode: document.querySelector("#dayMode .chip.on")?.dataset.dm, own: !document.getElementById("dayOwn").hidden, auto: document.getElementById("dayAuto").textContent, card: document.getElementById("payback").innerText.replace(/\s+/g, " ").slice(0, 160) }));
let r = await st();
ok("1. заказов нет — по умолчанию «Своё значение»", r.mode === "own" && r.own, JSON.stringify(r));
await page.fill("#dayHours", "0"); await page.dispatchEvent("#dayHours", "input");
r = await st(); ok("2. своё значение 0 — «Не окупится · Принтер простаивает»", /Принтер простаивает/.test(r.card), r.card);
await page.fill("#dayHours", "12"); await page.dispatchEvent("#dayHours", "input");
r = await st(); ok("3. своё значение 12 ч — срок есть", /окупится за/.test(r.card) && !/простаивает/.test(r.card), r.card);
// buyDate далеко в прошлом, чтобы окно было 30 дней; 3 заказа по 5 ч в 2 разных дня, 1 отменённый, 1 старше 30 дней
await page.evaluate(() => {
  state.buyDate = "2026-01-01"; load();
  const d = n => new Date(Date.now() - n * 864e5).toISOString();
  const o = (id, n, h, st) => ({ id, date: d(n), name: id, status: st || "В работе", cost: 1, sale: 2, snap: { hours: h, mins: 0, parts: { print: true } } });
  orders.push(o("a", 1, 5), o("b", 1, 5), o("c", 3, 5), o("x", 2, 50, "Отменён"), o("old", 40, 50));
  saveOrders(); state.dayMode = ""; calc();
});
r = await st();
ok("4. есть заказы — по умолчанию «По заказам»", r.mode === "orders" && !r.own, JSON.stringify(r));
ok("4. 15 ч за 30 дней = 0,5 ч в день, 3 печати, 28 дней без печати", /^0,5 ч в день · 3 печати за 30 дней · 28 дней без печати/.test(r.auto), r.auto);
await page.click('#dayMode [data-dm="own"]'); r = await st();
ok("5. переключение на «Своё значение» показывает поле", r.mode === "own" && r.own && /окупится за/.test(r.card), r.card);
await page.click('#dayMode [data-dm="orders"]');
await page.evaluate(() => { orders.length = 0; orders.push({ id: "z", date: new Date().toISOString(), name: "z", status: "Отменён", cost: 1, sale: 2, snap: { hours: 3 } }); saveOrders(); calc(); });
r = await st(); ok("6. по заказам без печати — «простаивает» и совет", /простаивает/.test(r.card) && /Своё значение/.test(r.auto), r.auto);
await page.evaluate(() => { orders.length = 0; const d = n => new Date(Date.now() - n * 864e5).toISOString(); orders.push({ id: "a", date: d(1), name: "a", status: "В работе", cost: 1, sale: 2, snap: { hours: 5, mins: 0 } }); saveOrders(); calc(); });
for (const [w, h] of [[320, 760], [390, 844], [1440, 900]]) for (const th of ["light", "dark"]) {
  await page.setViewportSize({ width: w, height: h });
  await page.evaluate(t => { document.documentElement.dataset.theme = t; setTab("print", true); document.getElementById("dayMode").scrollIntoView({ block: "center" }); }, th);
  await page.waitForTimeout(250);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  ok(`7. ${w} ${th}: без переполнения`, over <= 0, String(over));
  await page.screenshot({ path: path.join(OUT, `day-${w}-${th}.png`) });
}
ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
await browser.close(); site.close(); console.log(fails ? `Провалов: ${fails}` : "Всё зелёное"); process.exit(fails ? 1 : 0);
