// «Учёт» → «Резерв»: процент с прибыли оплаченных заказов. node reserve.mjs <корень> <папка кадров>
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
const stats = () => page.evaluate(() => [...document.querySelectorAll("#resStats .ostat")].map(c => c.querySelector(".lbl").textContent + "=" + c.querySelector(".v").textContent.replace(/\s/g, "")));
await page.evaluate(() => {
  const now = new Date(), lastYear = new Date(now.getFullYear() - 1, 5, 1).toISOString();
  const o = (id, sale, cost, tax, st, paidAt) => ({ id, date: paidAt || now.toISOString(), name: id, status: st, sale, cost, tax, paidAt, snap: {} });
  orders.push(o("a", 3000, 1000, 0, "Оплачен", now.toISOString()), o("b", 2000, 500, 100, "Оплачен", now.toISOString()), o("c", 5000, 1000, 0, "В работе"), o("d", 9000, 1000, 0, "Отменён"), o("e", 1000, 0, 0, "Оплачен", lastYear));
  saveOrders(); setTab("orders"); renderOrders();
});
let s = await stats();
// прибыль оплаченных: a 2000, b 1400 (этот месяц), e 1000 (прошлый год); 10%
ok("1. 10 %: месяц 340, год 340, всего 440, ещё отложить 440", JSON.stringify(s.map(x => x.split("=")[1])) === JSON.stringify(["340₽", "340₽", "440₽", "440₽"]), JSON.stringify(s));
await page.fill("#resPct", "20"); await page.dispatchEvent("#resPct", "input");
await page.fill("#resSaved", "500"); await page.dispatchEvent("#resSaved", "input");
s = await stats(); ok("2. 20 % и отложено 500: всего 880, ещё 380", s[2].endsWith("880₽") && s[3] === "Ещё отложить=380₽", JSON.stringify(s));
await page.fill("#resSaved", "1000"); await page.dispatchEvent("#resSaved", "input");
s = await stats(); ok("3. отложено больше — «Отложено всё»", s[3] === "Отложено всё=0₽", JSON.stringify(s));
page.once("dialog", g => g.accept()); await page.evaluate(() => document.getElementById("reset").click());
ok("4. «Сбросить всё» сохраняет процент и отложенное", await page.evaluate(() => state.resPct === 20 && state.resSaved === 1000 && document.getElementById("resPct").value === "20"));
ok("5. ключи в синхронизации настроек и не в снимке заказа", await page.evaluate(() => SET_KEYS.includes("resPct") && SET_KEYS.includes("resSaved") && TAXK.includes("resSaved")));
ok("6. панель после «Налогов»", await page.evaluate(() => document.getElementById("taxPanel").nextElementSibling.id === "resPanel"));
for (const [w, h] of [[320, 760], [390, 844], [1440, 900]]) for (const th of ["light", "dark"]) {
  await page.setViewportSize({ width: w, height: h });
  await page.evaluate(t => { document.documentElement.dataset.theme = t; setTab("orders", true); document.getElementById("resPanel").scrollIntoView({ block: "start" }); window.scrollBy(0, -100); }, th);
  await page.waitForTimeout(250);
  const r = await page.evaluate(() => ({ over: document.documentElement.scrollWidth - innerWidth, clip: [...document.querySelectorAll("#resStats .v")].filter(v => v.scrollWidth > v.clientWidth + 1).length }));
  ok(`7. ${w} ${th}: без переполнения и обрезки`, r.over <= 0 && !r.clip, JSON.stringify(r));
  await page.screenshot({ path: path.join(OUT, `res-${w}-${th}.png`) });
}
ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
await browser.close(); site.close(); console.log(fails ? `Провалов: ${fails}` : "Всё зелёное"); process.exit(fails ? 1 : 0);
