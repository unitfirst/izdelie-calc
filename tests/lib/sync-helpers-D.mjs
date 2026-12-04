// Хелперы фазы D (заказы): сайт, устройства, сеть под контролем теста, часы со сдвигом.
// Устройство по умолчанию «в сети нет» (route отбивает запросы к script.google.com), и сеть открывается только на время doSync(d).
// Так фоновые sync (syncSoon 400 мс, интервал 30 с) не вмешиваются в порядок действий сценария.
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";

export async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) {
    try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {}
  }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".json": "application/json", ".css": "text/css" };
export async function startSite(root) {
  const site = http.createServer((q, r) => {
    let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html";
    const f = path.join(root, p);
    if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f));
  });
  await new Promise(r => site.listen(0, "127.0.0.1", r));
  return { url: "http://127.0.0.1:" + site.address().port + "/index.html", stop: () => site.close() };
}

export const stats = { leaked: 0 };
export const KEY = "orders-key";

// opts.skewMs: сдвиг часов устройства (Date.now и new Date()) относительно настоящих
export async function device(browser, SITE, emu, name, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
  const d = { name, ctx, errs: [], net: false, dropPostResp: 0, delayPostMs: 0, hits: [], skew: opts.skewMs || 0 };
  await ctx.addInitScript(skew => {
    try { if (!localStorage.getItem("p3dintro")) { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } } catch (e) {}
    const R = Date; let off = skew;
    window.__setSkew = v => { off = v; };
    class D extends R { constructor(...a) { if (a.length) super(...a); else super(R.now() + off); } static now() { return R.now() + off; } }
    window.Date = D;
  }, d.skew);
  await ctx.route("**/*", async r => {
    const u = new URL(r.request().url());
    if (u.hostname === "script.google.com") {
      const req = r.request(); d.hits.push(req.method());
      if (!d.net) { try { return await r.abort("internetdisconnected"); } catch (e) { return; } }
      if (d.delayPostMs && req.method() === "POST") await new Promise(x => setTimeout(x, d.delayPostMs));
      const resp = await fetch(emu.url + u.search, { method: req.method(), body: req.method() === "POST" ? req.postData() : undefined, headers: { "content-type": "text/plain;charset=utf-8" } });
      const body = await resp.text();
      if (req.method() === "POST" && d.dropPostResp > 0) { d.dropPostResp--; try { return await r.abort("connectionreset"); } catch (e) { return; } } // сервер применил, клиент ответа не получил
      try { return await r.fulfill({ status: resp.status, headers: { "access-control-allow-origin": "*", "content-type": "application/json" }, body }); } catch (e) { return; } // клиент мог уже отменить запрос (таймаут 25 с)
    }
    if (u.hostname === "127.0.0.1" || u.hostname === "localhost") return r.continue();
    stats.leaked++; return r.abort();
  });
  d.page = await ctx.newPage();
  d.page.on("pageerror", e => d.errs.push(String(e).slice(0, 200)));
  d.page.on("dialog", dl => dl.accept());
  d.open = async (page = d.page) => { // подключение по #k= и первый синк (сеть на это время включена)
    d.net = true;
    await page.goto(SITE + "#k=" + KEY);
    await page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 });
    await page.waitForFunction(() => !syncing, null, { timeout: 15000 });
    await page.evaluate(s => window.__setSkew(s), d.skew);
    d.net = false;
  };
  return d;
}
export const doSync = async (d, page = d.page) => {
  d.net = true;
  try { await page.evaluate(() => { clearTimeout(syncTimer); }); await page.waitForFunction(() => !syncing, null, { timeout: 30000 }); await page.evaluate(() => sync(true)); await page.waitForFunction(() => !syncing, null, { timeout: 40000 }); }
  finally { d.net = false; }
  return page.evaluate(() => syncErr);
};
// Заказ как делает ordSave (поля, touch, saveOrders), но без формы. id задаём явно, чтобы сценарии были детерминированы.
export const addOrder = (d, id, name, extra = {}, page = d.page) => page.evaluate(([id, name, extra]) => {
  const o = Object.assign({ id: String(id), date: new Date().toISOString(), name, customer: "", status: "Новый", note: "", cost: 100, sale: 200, tax: 0, parts: { print: [100, 0], knit: [0, 0], ship: [0, 0] }, gear: 0, snap: {} }, extra);
  orders.push(o); touch(o); saveOrders(); return o.updated;
}, [id, name, extra]);
// Правка полей существующего заказа через touch (как смена статуса в списке); at — явная метка updated
export const editOrder = (d, id, patch, at, page = d.page) => page.evaluate(([id, patch, at]) => {
  const o = orders.find(x => x.id === String(id)); if (!o) return null;
  Object.assign(o, patch); touch(o); if (at) o.updated = at; saveOrders(); return o.updated;
}, [id, patch, at]);
export const delOrder = (d, id, at, page = d.page) => page.evaluate(([id, at]) => {
  const o = orders.find(x => x.id === String(id)); if (!o) return false;
  orders = orders.filter(x => x !== o); tombstone(o); if (at) { tomb[o.id].updated = at; } if (state.curOrderId === o.id) state.curOrderId = null; saveOrders(); return true;
}, [id, at]);
export const local = (d, page = d.page) => page.evaluate(() => ({ orders: orders.filter(o => !o.demo).map(o => ({ id: o.id, name: o.name, status: o.status, note: o.note, updated: o.updated })), queue: [...queue], tomb: Object.keys(tomb) }));
export const one = async (d, id, page = d.page) => (await local(d, page)).orders.find(o => o.id === String(id));
// Что лежит в Таблице (лист orders): все строки, включая надгробия; ищем по колонке id
export const sheetRows = emu => { const s = emu.state.sheets.orders; return s ? s.rows.slice(1) : []; };
export const sheetRow = (emu, id) => sheetRows(emu).filter(r => String(r[0]) === String(id));
export const sheetOrder = (emu, id) => { const r = sheetRow(emu, id)[0]; return r ? { deleted: r[2] === "yes", updated: r[1], status: r[6], note: r[10], json: JSON.parse(r[11]) } : null; };
