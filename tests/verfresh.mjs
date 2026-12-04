// Номер версии в подвале и подсветка новой строки заказа плашкой. node verfresh.mjs <корень> <папка> <тег>
import http from "http"; import fs from "fs"; import path from "path"; import { chromium } from "playwright-core";
const [ROOT, OUT, tag] = [path.resolve(process.argv[2]), process.argv[3], process.argv[4] || "x"]; fs.mkdirSync(OUT, { recursive: true });
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true }); const ctx = await b.newContext({ serviceWorkers: "block" });
await ctx.addInitScript(() => { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e))); pg.on("dialog", d => d.accept());
await pg.setViewportSize({ width: 1440, height: 900 });
await pg.goto("http://127.0.0.1:" + site.address().port + "/"); await pg.waitForTimeout(800);
const sw = fs.readFileSync(path.join(ROOT, "sw.js"), "utf8").match(/calc-v([\d.]+)/)[1];
for (const [w, h] of [[1440, 900], [390, 844]]) for (const th of ["light", "dark"]) {
  await pg.setViewportSize({ width: w, height: h });
  await pg.evaluate(t => { document.documentElement.dataset.theme = t; document.querySelector(".pagefoot").scrollIntoView({ block: "end" }); }, th);
  await pg.waitForTimeout(200);
  await pg.locator(".pagefoot").screenshot({ path: path.join(OUT, `foot-${w}-${th}-${tag}.png`) });
}
if (tag === "after") { const v = await pg.evaluate(() => { const e = document.querySelector(".appver"); return e ? e.textContent.trim() : ""; }); ok("версия в подвале = ключ кэша sw.js", v === "v" + sw, v + " / " + sw); }
// новая строка заказа
await pg.setViewportSize({ width: 1440, height: 900 });
await pg.evaluate(() => { document.documentElement.dataset.theme = "light"; orders.length = 0; saveOrders(); });
for (const n of ["Зайка", "Мишка"]) { await pg.fill("#ordName", n); await pg.click("#ordSave"); await pg.waitForTimeout(150); await pg.click("#newOrder").catch(() => {}); await pg.waitForTimeout(150); }
await pg.evaluate(() => setTab("orders", true)); await pg.waitForTimeout(50);
await pg.evaluate(() => { document.getAnimations().forEach(a => { a.pause(); a.currentTime = 200; }); document.querySelector(".orow.fresh")?.scrollIntoView({ block: "center" }); });
await pg.locator("#orderList").screenshot({ path: path.join(OUT, `fresh-1440-${tag}.png`) });
if (tag === "after") {
  const r = await pg.evaluate(() => { const e = document.querySelector(".orow.fresh"); if (!e) return null; return { row: getComputedStyle(e).backgroundColor, plate: getComputedStyle(e, "::before").backgroundColor }; });
  ok("подсветка — на плашке ::before, не на всей строке", r && /rgba\(0, 0, 0, 0\)|transparent/.test(r.row) && !/rgba\(0, 0, 0, 0\)/.test(r.plate), JSON.stringify(r));
  ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
