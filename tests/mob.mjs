// Телефон: заголовки и панель кнопок окна открытки. node mob.mjs <корень> <папка> <тег>
import http from "http"; import fs from "fs"; import path from "path"; import { chromium } from "playwright-core";
const [ROOT, OUT, tag] = [path.resolve(process.argv[2]), process.argv[3], process.argv[4] || "x"]; fs.mkdirSync(OUT, { recursive: true });
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".webp") ? "image/webp" : p.endsWith(".woff2") ? "font/woff2" : "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true }); const ctx = await b.newContext({ serviceWorkers: "block", deviceScaleFactor: 2 });
await ctx.addInitScript(() => { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e))); pg.on("dialog", d => d.accept());
await pg.setViewportSize({ width: 390, height: 844 });
await pg.goto("http://127.0.0.1:" + site.address().port + "/"); await pg.waitForTimeout(900);
for (const [w, h] of [[320, 700], [390, 844], [540, 900], [820, 1180]]) for (const th of ["light", "dark"]) {
  await pg.setViewportSize({ width: w, height: h });
  await pg.evaluate(t => { document.documentElement.dataset.theme = t; setTab("print", true); scrollTo(0, 0); }, th); await pg.waitForTimeout(250);
  const f = await pg.evaluate(() => { const g = s => { const e = document.querySelector(s); return e && e.offsetParent ? parseFloat(getComputedStyle(e).fontSize) : null; }; return { h1: g("header h1"), h2: g(".panel:not(#orderBar) h2") }; });
  if (w <= 540) await pg.screenshot({ path: path.join(OUT, `top-${w}-${th}-${tag}.png`) });
  if (tag === "after" && w <= 540) ok(`${w} ${th}: заголовки мельче (h1 ≤ 34, h2 ≤ 22)`, f.h1 <= 34 && f.h2 <= 22, JSON.stringify(f));
  if (tag === "after" && w > 600) ok(`${w} ${th}: на планшете заголовки как были`, f.h2 >= 25, JSON.stringify(f));
  // окно открытки
  await pg.evaluate(() => { const o = orders.find(x => !x.demo) || orders[0]; openCardModal(o); }); await pg.waitForTimeout(500);
  await pg.evaluate(() => { const bx = document.querySelector(".cdbox"); bx.scrollTop = 0; }); await pg.waitForTimeout(150);
  const m = await pg.evaluate(() => { const bx = document.querySelector(".cdbox").getBoundingClientRect(), ft = document.querySelector(".cdfoot"), fr = ft.getBoundingClientRect(), b1 = document.getElementById("cdPdf").getBoundingClientRect(), t = document.querySelector(".cdbox .mhead h3");
    return { boxL: Math.round(bx.left), boxR: Math.round(bx.right), footL: Math.round(fr.left), footR: Math.round(fr.right), btnL: Math.round(b1.left), padL: Math.round(b1.left - fr.left), title: t ? parseFloat(getComputedStyle(t).fontSize) : null, over: document.documentElement.scrollWidth - innerWidth }; });
  await pg.screenshot({ path: path.join(OUT, `card-${w}-${th}-${tag}.png`) });
  if (tag === "after") ok(`${w} ${th}: панель кнопок открытки с полями (кнопка ≥ 12px от края панели)`, m.padL >= 12 && m.over <= 0, JSON.stringify(m));
  if (tag === "after" && w <= 540) ok(`${w} ${th}: заголовок окна ≤ 24px`, m.title <= 24, String(m.title));
  if (tag === "before") console.log(w, th, JSON.stringify(f), JSON.stringify(m));
  await pg.keyboard.press("Escape"); await pg.waitForTimeout(300);
}
if (tag === "after") ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
