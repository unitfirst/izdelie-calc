// Общие помощники для tests/sync-settings.mjs: сайт, эмулятор, «устройства» (контексты Chrome), синк.
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
import { startEmu } from "./gs-emu.mjs";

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
  return { url: "http://127.0.0.1:" + site.address().port + "/index.html", close: () => site.close() };
}

export const KEY = "set-key";
export const stats = { leaked: 0 };

// Среда одного сценария: свой эмулятор («облако») и свои устройства.
export async function makeEnv(browser, siteUrl) {
  const emu = await startEmu({ users: [["Люда", KEY, ""]] });
  const devs = [];
  // skewMs: часы устройства уходят вперёд (S21). off: устройство без сети (запросы к скрипту обрываются).
  async function device(name, { skewMs = 0 } = {}) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
    await ctx.addInitScript(() => {
      try { if (!localStorage.getItem("p3dintro")) { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } } catch (e) {}
    });
    if (skewMs) await ctx.addInitScript(off => {
      const D = Date; class F extends D { constructor(...a) { if (a.length) super(...a); else super(D.now() + off); } static now() { return D.now() + off; } }
      window.Date = F;
    }, skewMs);
    const d = { name, ctx, off: false, errs: [] };
    await ctx.route("**/*", async r => {
      const u = new URL(r.request().url());
      if (u.hostname === "script.google.com") {
        if (d.off) return r.abort("failed");
        const req = r.request();
        const resp = await fetch(emu.url + u.search, { method: req.method(), body: req.method() === "POST" ? req.postData() : undefined, headers: { "content-type": "text/plain;charset=utf-8" } });
        return r.fulfill({ status: resp.status, headers: { "access-control-allow-origin": "*", "content-type": "application/json" }, body: await resp.text() });
      }
      if (u.hostname === "127.0.0.1" || u.hostname === "localhost") return r.continue();
      stats.leaked++; return r.abort();
    });
    d.page = await ctx.newPage();
    d.page.on("pageerror", e => d.errs.push(String(e).slice(0, 200)));
    d.page.on("dialog", x => x.accept());
    devs.push(d); return d;
  }
  async function connect(d, hash = "#k=" + KEY) {
    await d.page.goto(siteUrl + hash);
    await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 });
    await d.page.waitForFunction(() => localStorage.getItem("p3dsetok"), null, { timeout: 15000 });
    await settle(d);
  }
  async function settle(d) { await d.page.waitForFunction(() => !syncing, null, { timeout: 20000 }); }
  async function sync(d) { await settle(d); await d.page.evaluate(() => sync()); await settle(d); }
  const setTariff = async (d, v) => { await d.page.fill("#tariff", String(v)); await d.page.dispatchEvent("#tariff", "input"); };
  const tariff = d => d.page.evaluate(() => document.getElementById("tariff").value);
  const stTariff = d => d.page.evaluate(() => state.tariff);
  // документ настроек на сервере (строка 2 листа settings): {updated, by, doc}
  const srv = () => { const r = emu.state.sheets.settings && emu.state.sheets.settings.rows[1]; if (!r) return null; let doc = null; try { doc = JSON.parse(r[3]); } catch (e) {} return { updated: r[1], by: r[2], doc, len: String(r[3]).length }; };
  const settingsPosts = () => emu.state.log.filter(l => l.method === "POST" && l.body.includes('"settings"')).length;
  // оборудование через настоящие функции приложения
  const gearSet = (d, id, price) => d.page.evaluate(([id, price]) => { gearLoad(); gearNorm(); gearS.ck[id] = 1; if (price > 0) { gearS.pr[id] = price; if (!gearS.d[id]) gearS.d[id] = new Date().toISOString(); } gearSave(); return gearS.at; }, [id, price]);
  const gearOf = d => d.page.evaluate(() => { gearLoad(); return { ck: Object.keys(gearS.ck || {}).sort(), pr: gearS.pr || {}, at: gearS.at, mirror: state.gear ? Object.keys(state.gear.ck || {}).sort() : null }; });
  const onbSet = (d, i, done) => d.page.evaluate(([i, done]) => { onbS.i = i; onbS.max = Math.max(onbS.max || 0, i); onbS.done = !!done; onbSave(true); return onbS.at; }, [i, !!done]);
  const onbOf = d => d.page.evaluate(() => ({ i: onbS.i, done: !!onbS.done, at: onbS.at, mirror: state.onb ? { i: state.onb.i, done: !!state.onb.done, at: state.onb.at } : null }));
  async function close() { for (const d of devs) await d.ctx.close().catch(() => {}); await emu.stop(); }
  return { emu, device, connect, settle, sync, setTariff, tariff, stTariff, srv, settingsPosts, gearSet, gearOf, onbSet, onbOf, close };
}
