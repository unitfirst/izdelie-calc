// «Что улучшить» на двух устройствах через эмулятор Apps Script (настоящий Code.gs): отправка, «Убрать» в обе стороны, одновременные правки, лист suggest.
// NODE_PATH=<папка с playwright-core> node tests/sugg-sync.mjs <корень сайта> [папка кадров]
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
import { startEmu } from "./lib/gs-emu.mjs";

async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) {
    try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {}
  }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}
const { chromium } = await loadPW();

const ROOT = path.resolve(process.argv[2] || "."), OUT = process.argv[3] || "";
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".json": "application/json", ".css": "text/css" };
const site = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html";
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f));
});
await new Promise(r => site.listen(0, "127.0.0.1", r));
const SITE = "http://127.0.0.1:" + site.address().port + "/index.html";

let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const KEY = "smoke-key";
const emu = await startEmu({ users: [["Люда", KEY, ""]] });
let leaked = 0;

// Устройство = отдельный контекст Chrome со своим localStorage. Все запросы к живому скрипту идут в эмулятор.
async function device(browser, name) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
  await ctx.addInitScript(() => {
    try { if (!localStorage.getItem("p3dintro")) { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } } catch (e) {}
  });
  await ctx.route("**/*", async r => {
    const u = new URL(r.request().url());
    if (u.hostname === "script.google.com") {
      const req = r.request();
      const resp = await fetch(emu.url + u.search, { method: req.method(), body: req.method() === "POST" ? req.postData() : undefined, headers: { "content-type": "text/plain;charset=utf-8" } });
      return r.fulfill({ status: resp.status, headers: { "access-control-allow-origin": "*", "content-type": "application/json" }, body: await resp.text() });
    }
    if (u.hostname === "127.0.0.1" || u.hostname === "localhost") return r.continue();
    leaked++; return r.abort(); // всё внешнее (api.github.com и т. п.) не нужно
  });
  const page = await ctx.newPage(); const errs = [];
  page.on("pageerror", e => errs.push(String(e).slice(0, 200)));
  return { name, ctx, page, errs };
}
const ids = d => d.page.evaluate(() => JSON.parse(localStorage.getItem("p3dorders") || "[]").filter(o => !o.demo).map(o => o.name));
const tariff = d => d.page.evaluate(() => document.getElementById("tariff").value);
const shot = async (d, n) => { if (OUT) { fs.mkdirSync(OUT, { recursive: true }); await d.page.screenshot({ path: path.join(OUT, n + ".png") }); } };
const doSync = async d => { await d.page.evaluate(() => sync()); await d.page.waitForFunction(() => !syncing, null, { timeout: 15000 }); };

// ---------- «Что улучшить»: два устройства ----------
const live = d => d.page.evaluate(() => ideasLive().map(i => i.text));
const shown = d => d.page.evaluate(() => { renderIdeas(); return [...document.querySelectorAll("#ideaList .idea .t")].map(e => e.textContent); });
const settle = d => d.page.waitForFunction(() => !setQ && !syncing && !ideasSending, null, { timeout: 15000 });
const sheet = () => ((emu.state.sheets.suggest || {}).rows || []).slice(1).map(r => r[3]);
const send = async (d, t) => { await d.page.evaluate(() => setTab("ideas", true)); await d.page.fill("#ideaText", t); await d.page.click("#ideaSend"); await settle(d); await doSync(d); await settle(d); };
const del = async (d, t) => { await d.page.evaluate(() => setTab("ideas", true)); const id = await d.page.evaluate(t => ideasLive().find(i => i.text === t).id, t); await d.page.click(`#ideaList .idel[data-iid="${id}"]`); await settle(d); await doSync(d); await settle(d); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const pc = await device(browser, "компьютер"), ph = await device(browser, "телефон");
  for (const d of [pc, ph]) { await d.page.goto(SITE + "#k=" + KEY); await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 }); await settle(d); }

  // 1. Три идеи с компьютера
  for (const t of ["Ozon доставка", "Как менять пластик", "Идеи с ПК на телефоне"]) await send(pc, t);
  ok("1. компьютер: три идеи, все отправлены", same(await live(pc), ["Идеи с ПК на телефоне", "Как менять пластик", "Ozon доставка"]) && await pc.page.evaluate(() => ideasLive().every(i => i.sent)), JSON.stringify(await live(pc)));
  ok("1. Таблица: три строки в листе suggest", sheet().length === 3, JSON.stringify(sheet()));
  await doSync(ph); await settle(ph);
  ok("1. телефон видит те же три идеи", same(await shown(ph), await live(pc)), JSON.stringify(await shown(ph)));
  await shot(ph, "sugg-1-phone");

  // 2. Убрать на компьютере → пропадает на телефоне
  await del(pc, "Ozon доставка");
  await doSync(ph); await settle(ph);
  ok("2. «Убрать» на компьютере → на телефоне две идеи", same(await shown(ph), ["Идеи с ПК на телефоне", "Как менять пластик"]), JSON.stringify(await shown(ph)));
  ok("2. Таблица: строка в suggest осталась (лист — архив для автора)", sheet().length === 3);

  // 3. Убрать на телефоне → пропадает на компьютере
  await del(ph, "Как менять пластик");
  await doSync(pc); await settle(pc);
  ok("3. «Убрать» на телефоне → на компьютере одна идея", same(await shown(pc), ["Идеи с ПК на телефоне"]), JSON.stringify(await shown(pc)));

  // 4. Одновременно: телефон пишет новую, компьютер убирает последнюю старую, до синхронизации друг с другом
  await ph.page.evaluate(() => setTab("ideas", true)); await ph.page.fill("#ideaText", "Новая с телефона"); await ph.page.click("#ideaSend");
  await pc.page.evaluate(() => setTab("ideas", true)); const id = await pc.page.evaluate(() => ideasLive()[0].id); await pc.page.click(`#ideaList .idel[data-iid="${id}"]`);
  for (let k = 0; k < 2; k++) for (const d of [ph, pc]) { await settle(d); await doSync(d); await settle(d); }
  const a = await shown(pc), b = await shown(ph);
  ok("4. одновременные правки сошлись: на обоих только «Новая с телефона»", same(a, ["Новая с телефона"]) && same(b, a), JSON.stringify({ pc: a, ph: b }));
  ok("4. Таблица: новая идея дошла (4 строки)", sheet().length === 4 && sheet().includes("Новая с телефона"), JSON.stringify(sheet()));

  // 5. Перезагрузка: удалённые не возвращаются
  for (const d of [pc, ph]) { await d.page.reload(); await d.page.waitForTimeout(800); await settle(d); await doSync(d); await settle(d); }
  ok("5. после перезагрузки на обоих одна идея", same(await shown(pc), ["Новая с телефона"]) && same(await shown(ph), ["Новая с телефона"]), JSON.stringify([await shown(pc), await shown(ph)]));
  await shot(pc, "sugg-5-pc");
  for (const d of [pc, ph]) ok(`ошибок JS на ${d.name} нет`, d.errs.length === 0, d.errs.join(" | "));
} catch (e) { fails++; console.log("FAIL исключение:", e && e.message); }
await browser.close(); await emu.stop(); site.close();
console.log(fails ? `\nПровалов: ${fails}` : "\nВсё зелёное"); process.exit(fails ? 1 : 0);
