// Проверка синхронизации на ЖИВОЙ Таблице: два «устройства» (два контекста Chrome) с одним ключом.
// LIVE_KEY=<ключ из листа users> NODE_PATH=... node tests/sync-live.mjs <корень сайта> [папка кадров]
// Пишет в настоящую Таблицу: тестовые заказы с префиксом «ТЕСТ Claude», в конце удаляет их (строки остаются с пометкой deleted).
// Настройки: меняет тариф и возвращает прежний.
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) { try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {} }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}
const { chromium } = await loadPW();
const KEY = process.env.LIVE_KEY; if (!KEY) { console.log("нет LIVE_KEY"); process.exit(2); }
const ROOT = path.resolve(process.argv[2] || "."), OUT = process.argv[3] || "";
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".json": "application/json" };
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
const SITE = "http://127.0.0.1:" + site.address().port + "/index.html";
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const TAG = "ТЕСТ Claude " + new Date().toISOString().slice(5, 16).replace("T", " ");

async function device(browser, name) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
  await ctx.addInitScript(() => { try { if (!localStorage.getItem("p3dintro")) { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } } catch (e) {} });
  await ctx.route("**/*", r => { const h = new URL(r.request().url()).hostname;
    return (h === "127.0.0.1" || h === "script.google.com" || h.endsWith("googleusercontent.com")) ? r.continue() : r.abort(); });
  const page = await ctx.newPage(); const errs = []; page.on("pageerror", e => errs.push(String(e).slice(0, 200)));
  return { name, ctx, page, errs };
}
const idle = d => d.page.waitForFunction(() => !syncing && queue.size === 0 && !setQ, null, { timeout: 90000 });
const doSync = async d => { await d.page.waitForFunction(() => !syncing, null, { timeout: 90000 }); await d.page.evaluate(() => { clearTimeout(syncTimer); return sync(); }); await d.page.waitForFunction(() => !syncing, null, { timeout: 90000 }); };
const find = (d, n) => d.page.evaluate(n => { const o = orders.find(x => x.name === n); return o ? { id: o.id, note: o.note || "", status: o.status } : null; }, n);
const shot = async (d, n) => { if (OUT) { fs.mkdirSync(OUT, { recursive: true }); await d.page.screenshot({ path: path.join(OUT, n + ".png") }); } };
const timed = async f => { const t = Date.now(); await f(); return ((Date.now() - t) / 1000).toFixed(1) + " с"; };

const browser = await chromium.launch({ channel: "chrome", headless: true });
const d1 = await device(browser, "устройство 1"), d2 = await device(browser, "устройство 2");
let created = [];
try {
  for (const d of [d1, d2]) {
    await d.page.goto(SITE + "#k=" + encodeURIComponent(KEY));
    await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 60000 });
    await d.page.waitForFunction(() => typeof phReady !== "undefined", null, { timeout: 10000 }); await d.page.evaluate(() => phReady);
    await doSync(d);
  }
  const u = await d1.page.evaluate(() => ({ user: userName, err: syncErr, skew: clkSkew() }));
  ok("0. ключ принят, пользователь определён, ошибок синка нет", !!u.user && !u.err, JSON.stringify(u));
  ok("0. поправка часов разумная (< 5 мин)", Math.abs(u.skew) < 300000, String(u.skew));
  const tariff0 = await d1.page.evaluate(() => document.getElementById("tariff").value);
  ok("0. оба устройства видят одинаковые настройки", tariff0 === await d2.page.evaluate(() => document.getElementById("tariff").value), tariff0);

  // 1. Заказ с устройства 1 доходит до устройства 2
  const N1 = TAG + " зайка";
  await d1.page.evaluate(() => { state.curOrderId = null; }); await d1.page.fill("#ordName", N1);
  let t = await timed(async () => { await d1.page.evaluate(() => document.getElementById("ordSave").click()); await sleep(100); await idle(d1); });
  const o1 = await find(d1, N1); created.push(N1);
  ok("1. заказ отправлен в Таблицу (очередь пуста, без ошибки)", !!o1 && !(await d1.page.evaluate(() => syncErr)), "отправка " + t);
  t = await timed(() => doSync(d2));
  ok("1. устройство 2 видит заказ после синка", !!(await find(d2, N1)), "синк " + t);

  // 2. Правка на устройстве 2 доходит до устройства 1
  await d2.page.evaluate(n => { const o = orders.find(x => x.name === n); o.note = "правка со 2"; touch(o); saveOrders(); syncSoon(); }, N1);
  await sleep(300); await idle(d2); await doSync(d1);
  ok("2. правка заказа со 2 видна на 1", (await find(d1, N1))?.note === "правка со 2", JSON.stringify(await find(d1, N1)));

  // 3. Настройки: тариф на 2 → 1, затем вернуть прежний
  const tv = (Math.round((parseFloat(tariff0) || 7) * 100) + 7) / 100;
  await d2.page.fill("#tariff", String(tv)); await d2.page.dispatchEvent("#tariff", "input"); await sleep(300); await idle(d2);
  await doSync(d1);
  ok("3. тариф со 2 виден на 1", parseFloat(await d1.page.evaluate(() => document.getElementById("tariff").value)) === tv, String(tv));
  await d1.page.fill("#tariff", tariff0); await d1.page.dispatchEvent("#tariff", "input"); await sleep(300); await idle(d1); await doSync(d2);
  ok("3. прежний тариф вернулся на обоих", (await d2.page.evaluate(() => document.getElementById("tariff").value)) === tariff0, tariff0);

  // 4. Фото с 1 видно на 2
  await d1.page.evaluate(async n => { const o = orders.find(x => x.name === n);
    const c = document.createElement("canvas"); c.width = 96; c.height = 96; const g = c.getContext("2d"); g.fillStyle = "#d33"; g.fillRect(0, 0, 96, 96);
    const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.8)); const u = URL.createObjectURL(blob), th = await photoMakeThumb(u); URL.revokeObjectURL(u);
    await photoSave(o.id, blob, th); syncSoon(); }, N1);
  await sleep(500); await idle(d1); await d1.page.evaluate(() => phBusy || null); await sleep(500);
  await doSync(d2); await d2.page.evaluate(() => phBusy || null);
  const th2 = await d2.page.evaluate(n => { const o = orders.find(x => x.name === n); return o ? !!photoThumb(o.id) : false; }, N1);
  ok("4. фото с 1 видно на 2 (миниатюра)", th2, "phErr=" + await d1.page.evaluate(() => phErr));

  // 5. Удаление на 1 → пропадает на 2
  await d1.page.evaluate(n => { const o = orders.find(x => x.name === n); orders = orders.filter(x => x !== o); tombstone(o); photoSave(o.id, null); saveOrders(); calc(); syncSoon(); }, N1);
  await sleep(300); await idle(d1); await doSync(d2);
  ok("5. удалённый на 1 заказ пропал на 2", !(await find(d2, N1)));

  // 6. Возврат: 1 удаляет, 2 офлайн правит тот же заказ → после синка заказ возвращается на обоих
  const N2 = TAG + " мишка"; created.push(N2);
  await d1.page.evaluate(() => { state.curOrderId = null; }); await d1.page.fill("#ordName", N2);
  await d1.page.evaluate(() => document.getElementById("ordSave").click()); await sleep(100); await idle(d1); await doSync(d2);
  await d2.page.evaluate(() => { window.__url = syncUrl; syncUrl = ""; clearTimeout(syncTimer); });
  await d1.page.evaluate(n => { const o = orders.find(x => x.name === n); orders = orders.filter(x => x !== o); tombstone(o); saveOrders(); calc(); syncSoon(); }, N2);
  await sleep(300); await idle(d1); await sleep(1500);
  await d2.page.evaluate(n => { const o = orders.find(x => x.name === n); o.note = "правка офлайн"; touch(o); saveOrders(); }, N2);
  await d2.page.evaluate(() => { syncUrl = window.__url; }); await doSync(d2); await doSync(d1);
  ok("6. правка после удаления возвращает заказ на 1", (await find(d1, N2))?.note === "правка офлайн", JSON.stringify(await find(d1, N2)));
  await shot(d1, "live-d1"); await shot(d2, "live-d2");
  for (const d of [d1, d2]) ok(`ошибок JS нет (${d.name})`, d.errs.length === 0, d.errs.join(" | "));
} finally {
  // Уборка: удалить все тестовые заказы этого прогона
  try {
    await d1.page.evaluate(() => { if (window.__url) syncUrl = window.__url; });
    await doSync(d1);
    const n = await d1.page.evaluate(tag => { let k = 0; orders.filter(o => o.name && o.name.startsWith(tag)).forEach(o => { orders = orders.filter(x => x !== o); tombstone(o); photoSave(o.id, null); k++; }); saveOrders(); calc(); syncSoon(); return k; }, TAG);
    await sleep(300); await idle(d1); await doSync(d2);
    const left = await d2.page.evaluate(tag => orders.filter(o => o.name && o.name.startsWith(tag)).length, TAG);
    ok("уборка: тестовые заказы удалены", left === 0, `удалено ${n}, осталось ${left}`);
  } catch (e) { console.log("FAIL уборка", String(e).slice(0, 200)); fails++; }
  console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await browser.close(); site.close(); process.exit(fails ? 1 : 0);
}
