// Первый вход: до сплэша интерфейс не должен мелькать. Каждый кадр (rAF) с начала загрузки:
// есть ли уже .intro и видна ли страница. HTML отдаётся кусками по 24 КБ раз в 40 мс. Кадр «страница видна, сплэша нет» = мелькание.
// node tests/preintro.mjs <корень сайта> [файл страницы=index.html] [папка кадров]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const [ROOT, PAGE = "index.html", OUT = ""] = process.argv.slice(2);
const T = {".html":"text/html; charset=utf-8",".js":"text/javascript",".woff2":"font/woff2",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp"};
const srv = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/" + PAGE;
  const f = path.join(ROOT, p); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  const buf = fs.readFileSync(f); r.writeHead(200, {"Content-Type": T[path.extname(f)] || "application/octet-stream"});
  if (!f.endsWith(".html")) return r.end(buf);
  // страница приходит кусками, как по мобильной сети: браузер успевает нарисовать уже полученное
  let o = 0; const step = () => { if (o >= buf.length) return r.end(); r.write(buf.subarray(o, o += 24000)); setTimeout(step, 40); }; step(); }).listen(8173);
const b = await chromium.launch({channel: "chrome", headless: true});
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
for (const [w, h] of [[390, 844], [1440, 900]]) {
  const c = await b.newContext({viewport: {width: w, height: h}});
  await c.addInitScript(() => {
    Object.defineProperty(Navigator.prototype, "webdriver", {get: () => false});   // как у человека: сплэш показывается
    window.__fr = [];
    const tick = () => { const bd = document.body, i = document.querySelector(".intro");
      window.__fr.push({intro: !!i, body: !!bd, vis: bd ? getComputedStyle(bd).visibility : "-", n: bd ? bd.querySelectorAll("*").length : 0});
      if (window.__fr.length < 400) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
  const p = await c.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e)));
  await p.goto("http://localhost:8173/"); await p.waitForTimeout(2500);
  const fr = await p.evaluate(() => window.__fr);
  const firstIntro = fr.findIndex(f => f.intro);
  const flash = fr.slice(0, firstIntro < 0 ? fr.length : firstIntro).filter(f => f.body && f.n > 5 && f.vis !== "hidden").length;
  ok(`${w}: сплэш показан`, firstIntro >= 0, `кадр ${firstIntro}`);
  ok(`${w}: до сплэша интерфейс не мелькает`, flash === 0, `кадров с интерфейсом до сплэша: ${flash}`);
  if (OUT) { await p.screenshot({path: `${OUT}/preintro-${w}.png`}); }
  // второй вход: сплэша нет, страница не скрыта
  await p.reload(); await p.waitForTimeout(800);
  const second = await p.evaluate(() => ({intro: !!document.querySelector(".intro"), pre: document.documentElement.classList.contains("pre-intro"), vis: getComputedStyle(document.body).visibility}));
  ok(`${w}: второй вход — без сплэша и страница видна`, !second.intro && !second.pre && second.vis === "visible", JSON.stringify(second));
  ok(`${w}: ошибок JS нет`, errs.length === 0, errs.join(" | "));
  await c.close();
}
// уже видела сплэш, обучение не пройдено: до онбординга интерфейс не мелькает
for (const [w, h] of [[390, 844], [1440, 900]]) {
  const c = await b.newContext({viewport: {width: w, height: h}});
  await c.addInitScript(() => {
    Object.defineProperty(Navigator.prototype, "webdriver", {get: () => false});
    try { localStorage.setItem("p3dintro", "true"); localStorage.removeItem("p3donb"); } catch (e) {}
    window.__fr = [];
    const tick = () => { const bd = document.body, o = document.querySelector(".onb:not([hidden])");
      window.__fr.push({onb: !!o, body: !!bd, vis: bd ? getComputedStyle(bd).visibility : "-", n: bd ? bd.querySelectorAll("*").length : 0});
      if (window.__fr.length < 400) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
  const p = await c.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e)));
  await p.goto("http://localhost:8173/"); await p.waitForTimeout(2500);
  const fr = await p.evaluate(() => window.__fr);
  const first = fr.findIndex(f => f.onb);
  const flash = fr.slice(0, first < 0 ? fr.length : first).filter(f => f.body && f.n > 5 && f.vis !== "hidden").length;
  ok(`${w}: онбординг показан`, first >= 0, `кадр ${first}`);
  ok(`${w}: до онбординга интерфейс не мелькает`, flash === 0, `кадров с интерфейсом до онбординга: ${flash}`);
  ok(`${w}: ошибок JS нет (онбординг)`, errs.length === 0, errs.join(" | "));
  await c.close();
}
await b.close(); srv.close();
console.log(fails ? `FAIL ${fails}` : "ВСЁ OK");
