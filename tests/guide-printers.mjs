// «Полезное» → «Принтеры»: добавить модель, синхронизация двух устройств, заглушка «ждёт справки».
// node tests/guide-printers.mjs <корень сайта> [папка кадров]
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


// ---------- «Полезное» → «Принтеры»: добавить модель, синхронизация, заглушка ----------
const gp = d => d.page.evaluate(() => (state.guidePrinters || []).filter(p => !p.del).map(p => p.name));
const settle = d => d.page.waitForFunction(() => !setQ && !syncing, null, { timeout: 15000 });
const showPrn = d => d.page.evaluate(() => { setTab("guide"); document.querySelector('#guideSeg [data-seg="prn"], [data-seg="prn"].chip').click(); });
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const d1 = await device(browser, "устройство 1"), d2 = await device(browser, "устройство 2");
  for (const d of [d1, d2]) { await d.page.goto(SITE + "#k=" + KEY); await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 }); }
  await showPrn(d1); await d1.page.waitForTimeout(300);
  ok("1. форма «Добавить принтер» видна", await d1.page.isVisible("#gPrnName"));
  await d1.page.fill("#gPrnName", "Bambu Lab A1"); await d1.page.click("#gPrnAdd");
  ok("1. A1 добавлен", JSON.stringify(await gp(d1)) === '["Bambu Lab A1"]');
  ok("1. карточка «ждёт справки»", /Bambu Lab A1/.test(await d1.page.textContent("#gPrnList")) && /ждёт справки/.test(await d1.page.textContent("#gPrnList")));
  await d1.page.fill("#gPrnName", "P1S"); await d1.page.click("#gPrnAdd");
  ok("2. P1S не добавляется: справка уже есть", (await gp(d1)).length === 1 && await d1.page.evaluate(() => !!document.querySelector(".gprnrow .err, .err-msg")));
  await d1.page.fill("#gPrnName", "a1"); await d1.page.click("#gPrnAdd");
  ok("2. дубль A1 не добавляется", (await gp(d1)).length === 1);
  await settle(d1); await doSync(d2);
  ok("3. устройство 2 видит A1", JSON.stringify(await gp(d2)) === '["Bambu Lab A1"]', JSON.stringify(await gp(d2)));
  // справка появилась (как после актуализации): заглушка пропадает
  await d1.page.evaluate(() => { const c = document.createElement("div"); c.className = "gprn"; c.dataset.model = "a1"; document.querySelector('.gprn[data-model="p1s"]').after(c); gpSig = ""; gpRender(); });
  ok("4. есть справка с data-model=a1 — заглушки нет", !/Bambu Lab A1/.test(await d1.page.textContent("#gPrnList")));
  await d1.page.evaluate(() => { document.querySelector('.gprn[data-model="a1"]').remove(); gpSig = ""; gpRender(); });
  ok("5. сброс полей список не трогает", await d1.page.evaluate(() => { const b = JSON.stringify(state.guidePrinters); const t = state.tab, sp = state.spools, g = state.guidePrinters; state = fresh(); state.tab = t; state.spools = sp; state.guidePrinters = g; return JSON.stringify(state.guidePrinters) === b; }));
  for (const [w, h] of [[320, 760], [390, 844], [1440, 900]]) for (const th of ["light", "dark"]) {
    await d1.page.setViewportSize({ width: w, height: h });
    await d1.page.evaluate(t => { document.documentElement.dataset.theme = t; document.getElementById("gPrnList").scrollIntoView({ block: "center" }); }, th);
    await d1.page.waitForTimeout(250);
    const over = await d1.page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    ok(`6. ${w} ${th}: без переполнения`, over <= 0, String(over));
    if (OUT) await d1.page.screenshot({ path: path.join(OUT, `gp-${w}-${th}.png`) });
  }
  d1.page.once("dialog", g => g.accept()); await d1.page.click("[data-gpdel]"); await settle(d1); await doSync(d2);
  ok("7. «Убрать» доезжает до устройства 2", (await gp(d1)).length === 0 && (await gp(d2)).length === 0, JSON.stringify(await gp(d2)));
  for (const d of [d1, d2]) ok(`ошибок JS на ${d.name} нет`, d.errs.length === 0, d.errs.join(" | "));
} catch (e) { fails++; console.log("FAIL исключение:", e && e.message); }
await browser.close(); await emu.stop(); site.close();
console.log(fails ? `\nПровалов: ${fails}` : "\nВсё зелёное"); process.exit(fails ? 1 : 0);
