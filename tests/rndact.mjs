// Кнопки «Придумать идею» и «Добавить в мои идеи» под карточкой идеи. node rndact.mjs <корень> <папка> <тег>
import http from "http"; import fs from "fs"; import path from "path"; import { chromium } from "playwright-core";
const [ROOT, OUT, tag] = [path.resolve(process.argv[2]), process.argv[3], process.argv[4] || "x"]; fs.mkdirSync(OUT, { recursive: true });
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".webp") ? "image/webp" : "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true }); const ctx = await b.newContext({ serviceWorkers: "block" });
await ctx.addInitScript(() => { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e)));
await pg.setViewportSize({ width: 390, height: 844 });
await pg.goto("http://127.0.0.1:" + site.address().port + "/"); await pg.waitForTimeout(800);
await pg.evaluate(() => { setTab("guide", true); const b = [...document.querySelectorAll("[data-seg=\"rnd\"]")].find(x => !x.classList.contains("gseg")); if (b) b.click(); }); await pg.waitForTimeout(400);
for (const [w, h] of [[390, 844], [1440, 900]]) for (const th of ["light", "dark"]) for (const st of ["empty", "idea"]) {
  await pg.setViewportSize({ width: w, height: h });
  await pg.evaluate(t => { document.documentElement.dataset.theme = t; }, th);
  if (st === "idea") { await pg.click("#rndBtn"); await pg.waitForTimeout(500); }
  await pg.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }); document.getElementById("rndKind").scrollIntoView({ block: "start" }); scrollBy(0, -16); });
  await pg.waitForTimeout(200);
  await pg.screenshot({ path: path.join(OUT, `rnd-${w}-${th}-${st}-${tag}.png`) });
  if (tag === "after") {
    const r = await pg.evaluate(() => { const c = document.getElementById("rndCard").getBoundingClientRect(), a = document.querySelector(".rndact").getBoundingClientRect(); return { below: a.top >= c.bottom, gap: Math.round(a.top - c.bottom), over: document.documentElement.scrollWidth - innerWidth }; });
    ok(`${w} ${th} ${st}: кнопки под карточкой, без переполнения`, r.below && r.gap > 0 && r.gap < 48 && r.over <= 0, JSON.stringify(r));
  }
}
if (tag === "after") { await pg.click("#rndSave"); const on = await pg.evaluate(() => document.getElementById("rndSave").classList.contains("on")); ok("«Добавить в мои идеи» работает", on); ok("ошибок JS нет", errs.length === 0, errs.join(" | ")); }
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
