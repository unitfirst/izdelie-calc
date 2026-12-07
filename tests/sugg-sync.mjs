// «Что улучшить» на двух устройствах через эмулятор Apps Script (настоящий Code.gs): главный список — лист suggest; автор удаляет строку — идея пропадает на всех устройствах.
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

// ---------- «Что улучшить»: главный список — лист suggest ----------
const shown = d => d.page.evaluate(() => { renderIdeas(); return [...document.querySelectorAll("#ideaList .idea .t")].map(e => e.textContent); });
const settle = d => d.page.waitForFunction(() => !setQ && !syncing && !ideasSending, null, { timeout: 15000 });
const rows = () => (emu.state.sheets.suggest || { rows: [] }).rows;
const sheet = () => rows().filter(r => r[0] !== "id").map(r => r[3]);
const authorDeletes = t => { const r = rows(), i = r.findIndex(x => x[0] !== "id" && x[3] === t); if (i >= 0) r.splice(i, 1); };
const sync2 = async d => { await settle(d); await doSync(d); await settle(d); };
const send = async (d, t) => { await d.page.evaluate(() => setTab("ideas", true)); await d.page.fill("#ideaText", t); await d.page.click("#ideaSend"); await sync2(d); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const pc = await device(browser, "компьютер"), ph = await device(browser, "телефон");
  for (const d of [pc, ph]) { await d.page.goto(SITE + "#k=" + KEY); await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 }); await settle(d); }

  // 1. Три идеи с компьютера → в листе → телефон видит их из Таблицы
  for (const t of ["Ozon доставка", "Как менять пластик", "Идеи с ПК на телефоне"]) await send(pc, t);
  ok("1. Таблица: три строки в листе suggest", same(sheet(), ["Ozon доставка", "Как менять пластик", "Идеи с ПК на телефоне"]), JSON.stringify(sheet()));
  await sync2(pc); await sync2(ph);
  ok("1. телефон видит три идеи", same(await shown(ph), ["Идеи с ПК на телефоне", "Как менять пластик", "Ozon доставка"]), JSON.stringify(await shown(ph)));
  ok("1. на компьютере те же три", same(await shown(pc), await shown(ph)), JSON.stringify(await shown(pc)));
  ok("1. кнопки «Убрать» нет, подпись «пропадёт сама» есть", await ph.page.evaluate(() => !document.querySelector("#ideaList button") && !document.getElementById("ideaDoneNote").hidden));
  ok("1. отправленные не копятся в документе настроек", await pc.page.evaluate(() => (state.sugg || []).filter(i => i.sent).length === 0), JSON.stringify(await pc.page.evaluate(() => state.sugg)));
  await shot(ph, "sugg2-1-phone");
  // 1б. В живой Таблице заголовок листа удалён (07.12): первая строка — уже идея
  rows().shift();
  for (const d of [pc, ph]) await sync2(d);
  ok("1б. лист без заголовка: все три на месте, первая не пропала", same(await shown(ph), ["Идеи с ПК на телефоне", "Как менять пластик", "Ozon доставка"]), JSON.stringify(await shown(ph)));

  // 2. Автор сделал «Ozon» и удалил строку → пропадает на обоих
  authorDeletes("Ozon доставка");
  for (const d of [pc, ph]) await sync2(d);
  ok("2. строку удалили в Таблице → на телефоне две", same(await shown(ph), ["Идеи с ПК на телефоне", "Как менять пластик"]), JSON.stringify(await shown(ph)));
  ok("2. и на компьютере две", same(await shown(pc), ["Идеи с ПК на телефоне", "Как менять пластик"]), JSON.stringify(await shown(pc)));

  // 3. Новая с телефона: сразу в списке, не пропадает до появления в Таблице, потом видна на компьютере
  await ph.page.evaluate(() => setTab("ideas", true)); await ph.page.fill("#ideaText", "Новая с телефона"); await ph.page.click("#ideaSend");
  ok("3. новая идея сразу в списке телефона", (await shown(ph))[0] === "Новая с телефона", JSON.stringify(await shown(ph)));
  await sync2(ph);
  ok("3. после отправки не пропала", (await shown(ph)).includes("Новая с телефона"));
  await sync2(pc);
  ok("3. компьютер видит новую идею", same(await shown(pc), ["Новая с телефона", "Идеи с ПК на телефоне", "Как менять пластик"]), JSON.stringify(await shown(pc)));

  // 4. Автор удалил всё → пусто на обоих, и после перезагрузки тоже
  for (const t of sheet().slice()) authorDeletes(t);
  for (const d of [pc, ph]) { await sync2(d); await d.page.reload(); await d.page.waitForTimeout(800); await sync2(d); }
  ok("4. всё удалено в Таблице → пусто на обоих после перезагрузки", (await shown(pc)).length === 0 && (await shown(ph)).length === 0, JSON.stringify([await shown(pc), await shown(ph)]));
  await shot(pc, "sugg2-4-empty");
  for (const d of [pc, ph]) ok(`ошибок JS на ${d.name} нет`, d.errs.length === 0, d.errs.join(" | "));
} catch (e) { fails++; console.log("FAIL исключение:", e && e.message); }
await browser.close(); await emu.stop(); site.close();
console.log(fails ? `\nПровалов: ${fails}` : "\nВсё зелёное"); process.exit(fails ? 1 : 0);
