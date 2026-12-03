// Дым синхронизации двух устройств через эмулятор Apps Script (настоящий Code.gs в vm).
// node tests/sync-smoke.mjs <корень сайта> [папка кадров]
// playwright-core ищется в обычных node_modules, затем в NODE_PATH (в репо node_modules не кладём).
// Запросы клиента к script.google.com перехватываются и уходят в эмулятор: живая Таблица не затрагивается.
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

const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  // Оба устройства подключаются по ссылке с ключом (#k=), адрес скрипта по умолчанию (перехватывается)
  const d1 = await device(browser, "устройство 1"), d2 = await device(browser, "устройство 2");
  await d1.page.goto(SITE + "#k=" + KEY); await d1.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 });
  await d2.page.goto(SITE + "#k=" + KEY); await d2.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 });
  ok("0. оба устройства подключились к эмулятору", emu.state.log.length >= 2 && emu.state.log.every(l => l.query.includes("k=" + KEY) || l.method === "POST"), "запросов: " + emu.state.log.length);
  ok("0. сервер определил пользователя", await d1.page.evaluate(() => localStorage.getItem("p3duser")) === '"Люда"');

  // 1. Устройство 1 сохраняет заказ через интерфейс
  await d1.page.evaluate(() => { document.querySelector('[data-tab="calc"]')?.click?.(); });
  await d1.page.fill("#ordName", "Зайка из смоука");
  await d1.page.evaluate(() => document.getElementById("ordSave").click());
  await d1.page.waitForFunction(() => queue.size === 0 && !syncing, null, { timeout: 15000 });
  await shot(d1, "d1-after-save");
  const row = emu.state.sheets.orders && emu.state.sheets.orders.rows.find(r => r[4] === "Зайка из смоука");
  ok("1. заказ записан в Таблицу (лист orders)", !!row && row[12] === "Люда", row ? "by=" + row[12] : "строки нет");
  ok("1. очередь отправки на устройстве 1 пуста", await d1.page.evaluate(() => queue.size) === 0);

  // 2. Устройство 2 после синка видит заказ
  ok("2. до синка устройство 2 заказа не видит", !(await ids(d2)).includes("Зайка из смоука"));
  await doSync(d2);
  ok("2. после синка устройство 2 видит заказ", (await ids(d2)).includes("Зайка из смоука"), JSON.stringify(await ids(d2)));
  await shot(d2, "d2-after-sync");

  // 3. Устройство 2 меняет тариф, устройство 1 после синка видит
  const t1 = await tariff(d1);
  await d2.page.fill("#tariff", "13.37"); await d2.page.dispatchEvent("#tariff", "input");
  await d2.page.waitForFunction(() => !setQ && !syncing, null, { timeout: 15000 });
  const sdoc = emu.state.sheets.settings && emu.state.sheets.settings.rows[1];
  ok("3. настройки записаны в лист settings", !!sdoc && JSON.parse(sdoc[3]).tariff === 13.37, sdoc ? String(sdoc[3]).slice(0, 60) : "строки нет");
  ok("3. до синка устройство 1 со старым тарифом", (await tariff(d1)) === t1, t1);
  await doSync(d1);
  ok("3. после синка устройство 1 видит новый тариф", (await tariff(d1)) === "13.37", await tariff(d1));
  await shot(d1, "d1-after-settings");

  // 4. Возврат: устройство 1 меняет заказ, устройство 2 получает дельтой
  await d1.page.evaluate(() => { const o = orders.find(x => x.name === "Зайка из смоука"); o.note = "правка с 1"; touch(o); saveOrders(); });
  await doSync(d1); await doSync(d2);
  ok("4. правка заказа дошла до устройства 2", await d2.page.evaluate(() => (orders.find(x => x.name === "Зайка из смоука") || {}).note) === "правка с 1");

  ok("нет ошибок JS", !d1.errs.length && !d2.errs.length, [...d1.errs, ...d2.errs].join(" | "));
  ok("запросы к script.google.com ушли только в эмулятор, прочих внешних нет", leaked === 0 && emu.state.log.length > 5, "в эмулятор: " + emu.state.log.length + ", внешних отклонено: " + leaked);
  await d1.ctx.close(); await d2.ctx.close();
} catch (e) { fails++; console.log("FAIL исключение:", e && e.message); }
await browser.close(); await emu.stop(); site.close();
console.log(fails ? `FAIL ${fails}` : "ВСЁ OK"); process.exit(fails ? 1 : 0);
