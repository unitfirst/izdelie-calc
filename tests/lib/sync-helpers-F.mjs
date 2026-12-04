// Общие помощники для tests/sync-photos.mjs: два «устройства» (контексты Chrome) на одном эмуляторе Apps Script.
// Все запросы к script.google.com уходят в эмулятор, живая Таблица не затрагивается.
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";

export async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) {
    try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {}
  }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}

const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
export async function startSite(ROOT) {
  const site = http.createServer((q, r) => {
    let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html";
    const f = path.join(ROOT, p);
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f));
  });
  await new Promise(r => site.listen(0, "127.0.0.1", r));
  return { site, url: "http://127.0.0.1:" + site.address().port + "/index.html" };
}

export const stats = { leaked: 0 };

// Устройство: свой контекст, свои часы (clockOff, мс), может «потерять сеть» (d.offline)
export async function device(browser, emu, name, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
  await ctx.addInitScript(() => {
    try { if (!localStorage.getItem("p3dintro")) { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } } catch (e) {}
    const R = Date; window.__clockOff = 0;
    class D extends R { constructor(...a) { if (a.length === 0) super(R.now() + window.__clockOff); else super(...a); } static now() { return R.now() + window.__clockOff; } }
    window.Date = D;
    window.__boot = {};
    document.addEventListener("DOMContentLoaded", () => {
      const c = document.getElementById("bootCover"); if (!c) return;
      const t0 = performance.now();
      const mark = () => { if (!c.hidden && window.__boot.shown == null) window.__boot.shown = performance.now() - t0; if (c.hidden && window.__boot.shown != null && window.__boot.hidden == null) window.__boot.hidden = performance.now() - t0; };
      new MutationObserver(mark).observe(c, { attributes: true, attributeFilter: ["hidden"] }); mark();
    });
  });
  const d = { name, ctx, emu, offline: false, errs: [] };
  await ctx.route("**/*", async r => {
    const u = new URL(r.request().url());
    if (u.hostname === "script.google.com") {
      if (d.offline) return r.abort("internetdisconnected");
      const req = r.request();
      const resp = await fetch(d.emu.url + u.search, { method: req.method(), body: req.method() === "POST" ? req.postData() : undefined, headers: { "content-type": "text/plain;charset=utf-8" } });
      return r.fulfill({ status: resp.status, headers: { "access-control-allow-origin": "*", "content-type": "application/json" }, body: await resp.text() });
    }
    if (u.hostname === "127.0.0.1" || u.hostname === "localhost") return r.continue();
    stats.leaked++; return r.abort();
  });
  d.page = await ctx.newPage();
  d.page.on("pageerror", e => d.errs.push(String(e).slice(0, 200)));
  return d;
}

export const connect = async (d, SITE, KEY) => {
  await d.page.goto(SITE + "#k=" + KEY);
  await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 20000 });
  await d.page.waitForFunction(() => typeof phReady !== "undefined", null, { timeout: 5000 });
  await d.page.evaluate(() => phReady);
};
export const doSync = async d => { await d.page.waitForFunction(() => !syncing, null, { timeout: 30000 }); await d.page.evaluate(() => { clearTimeout(syncTimer); return sync(); }); await d.page.waitForFunction(() => !syncing, null, { timeout: 30000 }); };   // сначала дождаться фонового синка, иначе вызов пропадает
// «Пауза»: синк ничего не отправляет и не принимает (адрес скрипта пуст), как будто устройство не в сети
export const pause = d => d.page.evaluate(() => { window.__url = syncUrl; syncUrl = ""; clearTimeout(syncTimer); });
export const resume = d => d.page.evaluate(() => { syncUrl = window.__url; clearTimeout(syncTimer); });
export const setClock = (d, ms) => d.page.evaluate(v => { window.__clockOff = v; }, ms);
export const sleep = ms => new Promise(r => setTimeout(r, ms));

// Заказ через интерфейс (как в smoke); возвращает id
export async function newOrder(d, name) {
  await d.page.evaluate(() => { document.querySelector('[data-tab="calc"]')?.click?.(); state.curOrderId = null; });   // новый заказ, а не «Обновить» предыдущего
  await d.page.fill("#ordName", name);
  await d.page.evaluate(() => document.getElementById("ordSave").click());
  await sleep(50);
  return d.page.evaluate(n => (orders.find(o => o.name === n) || {}).id, name);
}
// Фото заданного цвета (JPEG 96x96, цвет различим по байтам) → photoSave, как после выбора файла
export const setPhoto = (d, id, color) => d.page.evaluate(async ([id, color]) => {
  const c = document.createElement("canvas"); c.width = 96; c.height = 96; const g = c.getContext("2d");
  g.fillStyle = color; g.fillRect(0, 0, 96, 96); g.fillStyle = "#fff"; g.fillRect(8, 8, 30, 30);
  const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.8));
  const u = URL.createObjectURL(blob), th = await photoMakeThumb(u); URL.revokeObjectURL(u);
  return photoSave(id, blob, th);
}, [id, color]);
// Отпечаток локального фото: размер + контрольная сумма байтов; null, если фото нет
export const photoSig = (d, id) => d.page.evaluate(async id => {
  const b = photoBlob(id); if (!b) return null;
  const a = new Uint8Array(await b.arrayBuffer()); let h = 2166136261;
  for (let i = 0; i < a.length; i++) { h ^= a[i]; h = Math.imul(h, 16777619) >>> 0; }
  return a.length + ":" + h;
}, id);
export const thumbOf = (d, id) => d.page.evaluate(id => photoThumb(id), id);
// Удаление заказа, как по кнопке «Удалить» (без confirm)
export const delOrder = (d, id) => d.page.evaluate(id => {
  const o = orders.find(x => String(x.id) === String(id)); if (!o) return false;
  orders = orders.filter(x => x !== o); tombstone(o); photoSave(o.id, null); saveOrders(); calc(); syncSoon(); return true;
}, id);
export const editOrder = (d, id, note) => d.page.evaluate(([id, note]) => { const o = orders.find(x => String(x.id) === String(id)); if (!o) return false; o.note = note; touch(o); saveOrders(); return true; }, [id, note]);
export const hasOrder = (d, id) => d.page.evaluate(id => orders.some(o => String(o.id) === String(id)), id);

// Состояние «Диска» и листа photos в эмуляторе
export const phRows = emu => ((emu.state.sheets.photos && emu.state.sheets.photos.rows) || []).slice(1);
export const phRow = (emu, id) => phRows(emu).find(r => String(r[0]) === String(id));
export const liveFiles = emu => Object.entries(emu.state.files).filter(([, f]) => !f.trashed);
export const filesCount = emu => Object.keys(emu.state.files).length;
