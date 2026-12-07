// v1.18.0: «Полезное» → «Проблемы» → «Шпаргалка: почему так получилось», поиск вопросом целиком («похожее»). node tests/v118-cheat.mjs <корень> <папка кадров>
// node check3.mjs <root> <outdir> — шпаргалка «Почему так получилось» и поиск вопросом целиком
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
  await pg.evaluate(() => { setTab("guide", true); setGuideSeg("prob"); }); await pg.waitForTimeout(300);
  const sec = await pg.evaluate(() => { const h = [...document.querySelectorAll('section.gseg[data-seg="prob"] h2')].find(h => /Шпаргалка: почему так получилось/.test(h.textContent)); return h ? { vis: !!h.offsetParent, q: h.closest("section").querySelectorAll(".gtips > li").length, img: h.querySelector("img").naturalWidth } : null; });
  ok(`${bn}: шпаргалка в «Проблемах», 7 вопросов, значок загрузился`, sec && sec.vis && sec.q === 7 && sec.img > 0, JSON.stringify(sec));
  for (const w of [320, 390, 1440]) for (const th of ["light", "dark"]) { await pg.setViewportSize({ width: w, height: 900 });
    await pg.evaluate(t => { document.documentElement.dataset.theme = t; [...document.querySelectorAll('section.gseg[data-seg="prob"] h2')].find(h => /Шпаргалка/.test(h.textContent)).scrollIntoView({ block: "start" }); scrollBy(0, -110); }, th); await pg.waitForTimeout(250);
    ok(`${bn} ${w} ${th}: без горизонтальной прокрутки`, await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth) <= 0);
    if (bn === "chrome" && w !== 320) await pg.screenshot({ path: path.join(OUT, `cheat-${w}-${th}.png`) }); }
  const q = async t => pg.evaluate(async t => { const i = document.getElementById("gsQ"); i.value = t; i.dispatchEvent(new Event("input", { bubbles: true })); await new Promise(r => setTimeout(r, 500)); const res = document.getElementById("gsRes"); return { n: res.querySelector(".gsn") ? res.querySelector(".gsn").textContent : res.textContent, first: (res.querySelector(".gsr") || {}).textContent || "" }; }, t);
  await pg.setViewportSize({ width: 390, height: 844 });
  let r = await q("откуда берется полоска шов на модели p1s");
  ok(`${bn}: вопрос целиком находит шов («похожее»)`, /похожее/.test(r.n) && /шов/i.test(r.first), JSON.stringify(r).slice(0, 220));
  if (bn === "chrome") await pg.screenshot({ path: path.join(OUT, "search-seam-390.png") });
  r = await q("полоска");
  ok(`${bn}: «полоска» находит шпаргалку`, /Нашлось/.test(r.n) && /шов|полоск/i.test(r.first), JSON.stringify(r).slice(0, 220));
  r = await q("кайма PETG");
  ok(`${bn}: обычный поиск без изменений («Нашлось»)`, /^Нашлось/.test(r.n), r.n);
  r = await q("зюзюка");
  ok(`${bn}: одно незнакомое слово → «Ничего не нашлось»`, /Ничего не нашлось/.test(r.n), r.n);
  ok(`${bn}: ошибок JS нет`, errs.length === 0, errs.join(" | "));
  await b.close();
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); site.close(); process.exit(fails ? 1 : 0);
