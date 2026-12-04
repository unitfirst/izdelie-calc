// Длинные названия в строках материалов: две строки вместо многоточия. node xn2.mjs <корень> <папка> <тег>
import http from "http"; import fs from "fs"; import path from "path"; import { chromium } from "playwright-core";
const [ROOT, OUT, tag] = [path.resolve(process.argv[2]), process.argv[3], process.argv[4] || "x"]; fs.mkdirSync(OUT, { recursive: true });
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true }); const ctx = await b.newContext({ serviceWorkers: "block" });
await ctx.addInitScript(() => { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e)));
await pg.setViewportSize({ width: 1440, height: 900 });
await pg.goto("http://127.0.0.1:" + site.address().port + "/"); await pg.waitForTimeout(800);
await pg.evaluate(() => { state.extras = [{ name: "Светодиод + батарейка CR2032 с держателем и выключателем", q: 1, p: 60 }, { name: "Клей", q: 1, p: 10 }]; state.parts.knit = true; renderParts(); setTab("knit", true); renderList("extras"); calc(); });
await pg.waitForTimeout(200);
const sel = '#extras .xn [data-k="name"]';
for (const [w, h] of [[1440, 900], [1024, 800], [390, 844], [320, 760]]) for (const th of ["light", "dark"]) {
  await pg.setViewportSize({ width: w, height: h });
  await pg.evaluate(t => { document.documentElement.dataset.theme = t; document.getElementById("extras").scrollIntoView({ block: "center" }); }, th);
  await pg.waitForTimeout(200);
  const r = await pg.evaluate(s => { const e = document.querySelector(s); return { tag: e.tagName, sh: e.scrollHeight, ch: e.clientHeight, over: document.documentElement.scrollWidth - innerWidth }; }, sel);
  if (tag === "after") ok(`${w} ${th}: название видно целиком, без переполнения`, r.tag === "TEXTAREA" && r.sh <= r.ch + 1 && r.over <= 0, JSON.stringify(r));
  await pg.locator("#extras").screenshot({ path: path.join(OUT, `xn-${w}-${th}-${tag}.png`) });
}
if (tag === "after") {
  await pg.setViewportSize({ width: 1440, height: 900 });
  const f = pg.locator('#extras .xrow').nth(1).locator('[data-k="name"]');
  await f.click(); await f.press("End"); await f.type(" момент"); await f.press("Enter"); await pg.waitForTimeout(100);
  const r = await pg.evaluate(() => ({ v: state.extras[1].name, nl: /\n/.test(state.extras[1].name) }));
  ok("ввод доходит до состояния, Enter не делает перенос", r.v === "Клей момент" && !r.nl, JSON.stringify(r));
  await pg.evaluate(() => { const e = document.querySelectorAll('#extras [data-k="name"]')[1]; e.value = "Клей\nмомент"; e.dispatchEvent(new Event("input", { bubbles: true })); });
  const v = await pg.evaluate(() => state.extras[1].name); ok("вставка с переносом — в одну строку", v === "Клей момент", v);
  ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
