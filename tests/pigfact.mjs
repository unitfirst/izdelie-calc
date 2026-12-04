// Окупаемость по факту: «в копилку» с оплаченных заказов после даты покупки принтера. node pigfact.mjs <корень> <папка кадров>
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
const page = await ctx.newPage(); const errs = []; page.on("pageerror", e => errs.push(String(e))); page.on("dialog", d => d.accept());
await page.setViewportSize({ width: 1440, height: 900 });
await page.goto("http://127.0.0.1:" + site.address().port + "/index.html"); await page.waitForTimeout(800);
const card = () => page.evaluate(() => { const c = document.querySelector("#payback .pb-fact"); return c ? c.innerText.replace(/\s+/g, " ") : null; });
await page.evaluate(() => { orders.length = 0; saveOrders(); state.printerPrice = 30000; state.buyDate = "2026-01-01"; state.dayMode = "own"; state.dayHours = 6; load(); calc(); });
ok("1. заказов нет — карточки факта нет", (await card()) === null);
// заказ «Оплачен» через форму
await page.fill("#ordName", "Зайка"); await page.selectOption("#ordStatus", "Оплачен"); await page.dispatchEvent("#ordStatus", "input");
await page.click("#ordSave"); await page.waitForTimeout(200);
let r = await page.evaluate(() => { const o = orders.find(x => x.name === "Зайка"); const m = [...document.querySelectorAll("#payback .pb .m")].map(x => x.innerText).join(" "); const k = m.match(/в копилку с печати: ([\d\s ,]+) ₽/); return { pig: o.pig, approx: ordPig(Object.assign({}, o, { pig: undefined })), shown: k ? parseFloat(k[1].replace(/\s| /g, "").replace(",", ".")) : null }; });
ok("2. заказ хранит вклад = «в копилку с печати»", r.pig > 0 && Math.abs(r.pig - r.shown) < 1, JSON.stringify(r));
ok("3. старый заказ без pig: оценка по снимку совпадает (±1 ₽)", Math.abs(r.approx - r.pig) <= 1, JSON.stringify(r));
let c = await card();
ok("4. карточка факта: 1 оплаченный заказ, сумма и процент", !!c && /Принтер окупился по факту/.test(c) && /1 оплаченный заказ/.test(c) && /из 30 000 ₽/.test(c), c);
await page.evaluate(() => { const o = orders.find(x => x.name === "Зайка");
  const cp = (id, extra) => Object.assign(JSON.parse(JSON.stringify(o)), { id, name: id }, extra);
  orders.push(cp("old", { paidAt: "2025-12-01T12:00:00.000Z" }), cp("work", { status: "В работе" }), cp("knit", { parts: { print: [0, 0], knit: [100, 500], ship: [0, 0] } }), cp("demo-x", { demo: true }));
  saveOrders(); calc(); });
c = await card();
ok("5. не считаются: оплачен до покупки, не «Оплачен», без печати, пример", /1 оплаченный заказ/.test(c), c);
await page.evaluate(() => { const o = orders.find(x => x.name === "Зайка"); o.pig = 40000; saveOrders(); calc(); });
c = await card(); ok("6. вклад больше цены — «Окупился!» без «осталось»", /Окупился!/.test(c) && !/осталось/.test(c), c);
await page.evaluate(() => { const o = orders.find(x => x.name === "Зайка"); o.pig = 7500; saveOrders(); state.dayHours = 0; load(); calc(); });
c = await card(); ok("7. простой (0 ч): карточка факта видна, 25%", !!c && /25%/.test(c) && /осталось 22 500 ₽/.test(c), c);
await page.evaluate(() => { state.dayHours = 6; load(); calc(); });
for (const [w, h] of [[320, 760], [390, 844], [1440, 900]]) for (const th of ["light", "dark"]) {
  await page.setViewportSize({ width: w, height: h });
  await page.evaluate(t => { document.documentElement.dataset.theme = t; setTab("print", true); document.getElementById("payback").scrollIntoView({ block: "center" }); }, th);
  await page.waitForTimeout(250);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  ok(`8. ${w} ${th}: без переполнения`, over <= 0, String(over));
  await page.locator("#payback").screenshot({ path: path.join(OUT, `pig-${w}-${th}.png`) });
}
ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК");
await browser.close(); site.close(); process.exit(fails ? 1 : 0);
