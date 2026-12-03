// Катушки: выбор в «Материале», панель во вкладке «Учёт», взвешивание, слияние двух устройств через эмулятор Apps Script.
// node tests/spools.mjs <корень сайта> [папка кадров]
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


// ---------- Катушки: учёт, взвешивание, слияние двух устройств ----------
const sp = d => d.page.evaluate(() => (state.spools || []).filter(s => !s.del).map(s => ({ ...s, c: spCalc(s) })));
const settle = d => d.page.waitForFunction(() => !setQ && !syncing, null, { timeout: 15000 });
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const d1 = await device(browser, "устройство 1"), d2 = await device(browser, "устройство 2");
  for (const d of [d1, d2]) { await d.page.goto(SITE + "#k=" + KEY); await d.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 15000 }); }

  // 1. Добавить катушку через форму в «Материале»
  ok("1. вкладка называется «Учёт»", (await d1.page.textContent('.tab[data-tab="orders"] .tl')).trim() === "Учёт");
  ok("1. в «Материале» поле выбора и подсказка «Катушек пока нет»", await d1.page.evaluate(() => !document.getElementById("spPick").hidden && /Катушек пока нет/.test(document.getElementById("spPickHint").textContent)));
  await d1.page.click("#spGo");
  ok("1. ссылка «Мои катушки» открывает «Учёт»", await d1.page.evaluate(() => state.tab === "orders" && !document.getElementById("spPanel").closest("[hidden]")));
  await d1.page.fill("#spName", "PLA белый"); await d1.page.fill("#spPrice", "1600"); await d1.page.fill("#spWeight", "1000"); await d1.page.fill("#spTare", "250");
  await d1.page.click("#spSave");
  let s = await sp(d1);
  ok("1. катушка добавлена", s.length === 1 && s[0].name === "PLA белый" && s[0].weight === 1000 && s[0].tare === 250, JSON.stringify(s.map(x => x.name)));
  ok("1. катушка появилась в списке выбора", await d1.page.evaluate(id => [...document.getElementById("spoolId").options].some(o => o.value === id), s[0].id));
  await d1.page.evaluate(() => setTab("print"));
  await shot(d1, "sp-1-added");

  // 2. Выбрать катушку, посчитать изделие 120 г и сохранить заказ
  await d1.page.selectOption("#spoolId", s[0].id);
  ok("2. цена и вес катушки перенесены в расчёт", await d1.page.evaluate(() => state.spoolPrice === 1600 && state.spoolWeight === 1000));
  await d1.page.fill("#weight", "120"); await d1.page.dispatchEvent("#weight", "input");
  const hint = await d1.page.textContent("#spPickHint");
  ok("2. подсказка: после печати останется 880 г", /880/.test(hint), hint);
  await d1.page.fill("#ordName", "Подставка"); await d1.page.evaluate(() => document.getElementById("ordSave").click());
  await d1.page.waitForFunction(() => queue.size === 0 && !syncing, null, { timeout: 15000 });
  s = await sp(d1);
  ok("2. расход по плану 120 г, осталось 880 г", s[0].c.used === 120 && s[0].c.left === 880, JSON.stringify(s[0].c));
  const hint2 = await d1.page.textContent("#spPickHint");
  ok("2. открытый заказ не списывается дважды", /880/.test(hint2), hint2);

  // 3. Отменённый заказ не считается
  await d1.page.evaluate(() => { const o = orders.find(x => x.name === "Подставка"); o.status = "Отменён"; saveOrders(); renderOrders(); });
  s = await sp(d1); ok("3. отменённый заказ не входит в расход", s[0].c.used === 0, JSON.stringify(s[0].c));
  await d1.page.evaluate(() => { const o = orders.find(x => x.name === "Подставка"); o.status = "В работе"; saveOrders(); renderOrders(); });

  // 4. Взвешивание: на весах 1080 г с катушкой 250 г → факт 830, план 880 → −50
  await d1.page.evaluate(() => setTab("orders"));
  await d1.page.fill(`[data-spg="${s[0].id}"]`, "1080"); await d1.page.click(`[data-spw="${s[0].id}"]`);
  s = await sp(d1);
  ok("4. факт 830 г, расхождение −50 г", s[0].c.fact === 830 && s[0].c.diff === -50 && s[0].c.left === 830, JSON.stringify(s[0].c));
  const st = await d1.page.textContent("#spStats");
  ok("4. статистика: куплено, потрачено, весы против расчёта", /Куплено/.test(st) && /1\s?600/.test(st) && /−50 г/.test(st), st.replace(/\s+/g, " "));
  await settle(d1); await shot(d1, "sp-4-weighed");

  // 5. Устройство 2 получает катушку
  await doSync(d2);
  s = await sp(d2); ok("5. устройство 2 видит катушку и взвешивание", s.length === 1 && s[0].gross === 1080 && s[0].c.diff === -50, JSON.stringify(s.map(x => x.c)));

  // 6. Параллельные правки: 1 добавляет катушку, 2 меняет тариф и переименовывает первую — ничего не теряется
  await d1.page.fill("#spName", "PETG чёрный"); await d1.page.selectOption("#spMat", "PETG"); await d1.page.fill("#spWeight", "1000"); await d1.page.click("#spSave"); await settle(d1);
  await d2.page.evaluate(() => { const x = state.spools.find(s => !s.del); x.name = "PLA белый матовый"; x.upd = new Date(Date.now() + 1000).toISOString(); });
  await d2.page.fill("#tariff", "9.5"); await d2.page.dispatchEvent("#tariff", "input"); await settle(d2);
  await doSync(d1); await settle(d1); await doSync(d2); await settle(d2); await doSync(d1);
  const n1 = (await sp(d1)).map(x => x.name).sort(), n2 = (await sp(d2)).map(x => x.name).sort();
  ok("6. обе катушки и переименование на обоих устройствах", JSON.stringify(n1) === JSON.stringify(["PETG чёрный", "PLA белый матовый"]) && JSON.stringify(n1) === JSON.stringify(n2), JSON.stringify([n1, n2]));
  ok("6. тариф с устройства 2 дошёл до 1", (await tariff(d1)) === "9.5", await tariff(d1));

  // 7. Удаление доезжает до другого устройства
  const petg = (await sp(d1)).find(x => x.name === "PETG чёрный");
  d1.page.once("dialog", g => g.accept()); await d1.page.click(`[data-spdel="${petg.id}"]`); await settle(d1);
  await doSync(d2); ok("7. удалённая катушка пропала на устройстве 2", !(await sp(d2)).some(x => x.name === "PETG чёрный"));

  // 8. «Сбросить всё» и «Открыть расчёт» катушки не трогают
  d1.page.once("dialog", g => g.accept()); await d1.page.evaluate(() => document.getElementById("reset").click());
  ok("8. сброс полей не удаляет катушки", (await sp(d1)).length === 1);
  await d1.page.evaluate(() => { const o = orders.find(x => x.name === "Подставка"); document.querySelector(`[data-open="${o.id}"]`) || renderOrders(); });
  await d1.page.evaluate(() => setTab("orders")); await d1.page.waitForTimeout(200);
  d1.page.once("dialog", g => g.accept());
  await d1.page.evaluate(() => { const o = orders.find(x => x.name === "Подставка"); document.querySelector(`[data-open="${o.id}"]`).click(); });
  ok("8. открытый заказ вернул выбранную катушку, список цел", await d1.page.evaluate(() => !!spById(state.spoolId) && state.spools.filter(s => !s.del).length === 1));

  // 9. «Закончилась»: остаток 0, расхождение считается от расчёта
  const pla = (await sp(d1))[0];
  await d1.page.evaluate(() => setTab("orders"));
  await d1.page.click(`[data-spdone="${pla.id}"]`);
  s = await sp(d1); ok("9. закончилась: остаток 0, расхождение −880 г", s[0].done && s[0].c.left === 0 && s[0].c.diff === -880, JSON.stringify(s[0].c));

  // 10. Кадры: светлая и тёмная, 390 и 1440
  await d1.page.click(`[data-spdone="${pla.id}"]`);
  s = await sp(d1); ok("9. вернуть в работу: прежнее взвешивание 830 г вернулось", !s[0].done && s[0].c.fact === 830 && s[0].c.diff === -50, JSON.stringify(s[0].c));
  await d1.page.evaluate(() => setTab("orders"));
  for (const [w, h] of [[390, 844], [1440, 900]]) for (const th of ["light", "dark"]) {
    await d1.page.setViewportSize({ width: w, height: h });
    await d1.page.emulateMedia({ colorScheme: th });
    await d1.page.evaluate(t => { document.documentElement.dataset.theme = t; document.getElementById("spPanel").scrollIntoView({ block: "start" }); }, th);
    await d1.page.waitForTimeout(300);
    if (OUT) await d1.page.screenshot({ path: path.join(OUT, `sp-${w}-${th}.png`) });
  }
  await d1.page.setViewportSize({ width: 390, height: 844 }); await d1.page.evaluate(() => setTab("print")); await d1.page.evaluate(() => document.getElementById("spPick").scrollIntoView({ block: "center" })); await d1.page.waitForTimeout(300);
  if (OUT) await d1.page.screenshot({ path: path.join(OUT, "sp-pick-390.png") });
  for (const d of [d1, d2]) ok(`ошибок JS на ${d.name} нет`, d.errs.length === 0, d.errs.join(" | "));
} catch (e) { fails++; console.log("FAIL исключение:", e && e.message); }
await browser.close(); await emu.stop(); site.close();
console.log(fails ? `\nПровалов: ${fails}` : "\nВсё зелёное"); process.exit(fails ? 1 : 0);
