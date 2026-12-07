// v1.18.0: Ozon в доставке (подсказка, 0 ₽ за кг), раздел «Сменить пластик или цвет» в «Полезном» → «Слайсер». node tests/v118-ship-guide.mjs <корень> <папка кадров>
// node check2.mjs <root> <outdir> — Ozon в доставке, справка «Сменить пластик или цвет»
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
const require = createRequire("/Users/mattthewprokofev/.npm/_npx/13ab0715f9f30c2e/node_modules/");
const { chromium, webkit } = require("playwright-core");
const [ROOT, OUT] = [path.resolve(process.argv[2]), process.argv[3]]; fs.mkdirSync(OUT, { recursive: true });
const MIME = { html: "text/html; charset=utf-8", js: "text/javascript", css: "text/css", svg: "image/svg+xml", png: "image/png", webp: "image/webp", woff2: "font/woff2", json: "application/json", jpg: "image/jpeg" };
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": MIME[p.split(".").pop()] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
for (const [bn, bt] of [["chrome", chromium], ["webkit", webkit]]) {
  const b = bn === "chrome" ? await bt.launch({ channel: "chrome", headless: true }) : await bt.launch({ headless: true });
  const ctx = await b.newContext({ serviceWorkers: "block", deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); });
  await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
  const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e)));
  await pg.setViewportSize({ width: 390, height: 844 }); await pg.goto("http://127.0.0.1:" + site.address().port + "/"); await pg.waitForTimeout(1000);
  await pg.evaluate(() => setTab("ship", true));
  ok(`${bn}: подсказка Ozon скрыта для СДЭК`, await pg.evaluate(() => document.getElementById("carrierNote").hidden));
  await pg.click('#carrierChips .chip[data-n="Ozon"]'); await pg.waitForTimeout(200);
  const r = await pg.evaluate(() => ({ c: state.carrier, b: state.shipBase, k: state.shipKg, note: !document.getElementById("carrierNote").hidden, on: document.querySelector('#carrierChips .chip.on').dataset.n }));
  ok(`${bn}: Ozon выбран, 99 ₽, 0 за кг, подсказка видна`, r.c === "Ozon" && r.b === 99 && r.k === 0 && r.note && r.on === "Ozon", JSON.stringify(r));
  for (const th of ["light", "dark"]) { await pg.evaluate(t => { document.documentElement.dataset.theme = t; document.getElementById("carrierChips").scrollIntoView({ block: "start" }); scrollBy(0, -120); }, th); await pg.waitForTimeout(250);
    if (bn === "chrome") await pg.screenshot({ path: path.join(OUT, `ozon-390-${th}.png`) }); }
  await pg.click('#carrierChips .chip[data-n="СДЭК"]'); await pg.waitForTimeout(150);
  ok(`${bn}: СДЭК снова → подсказка скрыта`, await pg.evaluate(() => document.getElementById("carrierNote").hidden));
  // справка
  await pg.evaluate(() => setTab("guide", true)); await pg.waitForTimeout(400);
  const seg = await pg.evaluate(() => { const b = document.querySelector('[role="tab"][data-seg="sli"]'); b && b.click(); const sec = [...document.querySelectorAll('section.gseg[data-seg="sli"]')].find(s => /Сменить пластик или цвет/.test(s.querySelector("h2").textContent)); return sec ? { vis: !!sec.offsetParent, n: sec.querySelectorAll(".gtips li").length } : null; });
  ok(`${bn}: раздел «Сменить пластик или цвет» в «Слайсере», 6 пунктов`, seg && seg.vis && seg.n === 6, JSON.stringify(seg));
  for (const w of [320, 390, 1440]) for (const th of ["light", "dark"]) { await pg.setViewportSize({ width: w, height: 900 });
    await pg.evaluate(t => { document.documentElement.dataset.theme = t; [...document.querySelectorAll('section.gseg[data-seg="sli"] h2')].find(h => /Сменить пластик/.test(h.textContent)).scrollIntoView({ block: "start" }); scrollBy(0, -110); }, th); await pg.waitForTimeout(250);
    const over = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(`${bn} ${w} ${th}: без горизонтальной прокрутки`, over <= 0, String(over));
    if (bn === "chrome" && w !== 320) await pg.screenshot({ path: path.join(OUT, `filament-${w}-${th}.png`) }); }
  // поиск по «Полезному»
  await pg.setViewportSize({ width: 1440, height: 900 });
  const sr = await pg.evaluate(async () => { const i = document.querySelector('#pane-guide input[type="search"]') || document.getElementById("gSearch"); if (!i) return "нет поля"; i.value = "выгрузить"; i.dispatchEvent(new Event("input", { bubbles: true })); await new Promise(r => setTimeout(r, 600)); return (document.querySelector("#pane-guide").innerText.match(/Выгрузить/g) || []).length; });
  ok(`${bn}: поиск «выгрузить» находит новый раздел`, typeof sr === "number" && sr > 0, String(sr));
  ok(`${bn}: ошибок JS нет`, errs.length === 0, errs.join(" | "));
  await b.close();
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); site.close(); process.exit(fails ? 1 : 0);
