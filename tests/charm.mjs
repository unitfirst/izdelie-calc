// «Красивая цена»: итог заказа вверх до сотни минус 1 ₽ (2237 → 2299). Правило, переключатель, заказ, налог, синхронизация.
// NODE_PATH=... node tests/charm.mjs <корень сайта> [папка кадров]
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) { try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {} }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}
const { chromium } = await loadPW();
const ROOT = path.resolve(process.argv[2] || "."), OUT = process.argv[3] || "";
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp" };
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
const URL0 = "http://127.0.0.1:" + site.address().port + "/index.html";
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true });
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, serviceWorkers: "block" });
await ctx.addInitScript(() => { try { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } catch (e) {} });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e).slice(0, 200)));
await p.goto(URL0); await p.waitForTimeout(800);
const toggle = () => p.evaluate(() => { const c = document.getElementById("charmOn"); c.click(); });
try {
  const cases = [[2237, 2299], [950, 999], [1940, 1999], [2450, 2499], [2901, 2999], [2299, 2299], [2300, 2299], [47, 49], [5, 9], [12340, 12399]];
  const got = await p.evaluate(c => c.map(([v]) => charmPrice(v)), cases);
  ok("правило: " + cases.map(c => c.join("→")).join(", "), cases.every((c, i) => got[i] === c[1]), JSON.stringify(got));
  const off = await p.evaluate(() => ({ sale: lastTot.sale, on: state.charm, row: document.getElementById("cbRndRow").hidden }));
  ok("по умолчанию выключено, цена не трогается", off.on === false && off.row, JSON.stringify(off));
  await toggle(); await p.waitForTimeout(200);
  const on = await p.evaluate(() => ({ sale: lastTot.sale, big: document.getElementById("cbBigS").textContent.replace(/\s/g, ""), dock: document.getElementById("dkSale").textContent.replace(/\s/g, ""), row: !document.getElementById("cbRndRow").hidden }));
  ok("включено: итог = charmPrice(прежнего), оканчивается на 99", on.sale === await p.evaluate(v => charmPrice(v), off.sale) && on.sale % 100 === 99, `${off.sale} → ${on.sale}`);
  ok("итог виден в блоке, в нижней плашке и строке «Красивая цена»", on.big.startsWith(String(on.sale)) && on.dock.startsWith(String(on.sale)) && on.row, JSON.stringify(on));
  // налог: считается с итоговой цены
  await p.evaluate(() => { state.taxOn = true; state.taxRate = 6; state.taxIn = false; load(); calc(); });
  const tx = await p.evaluate(() => ({ sale: lastTot.sale, tax: lastTot.tax }));
  ok("налог считается с красивой цены", Math.abs(tx.tax - Math.round(tx.sale * 0.06 * 100) / 100) < 0.01 && tx.sale % 100 === 99, JSON.stringify(tx));
  await p.evaluate(() => { state.taxIn = true; load(); calc(); });
  const ti = await p.evaluate(() => lastTot.sale);
  ok("налог в цене: красивая цена после надбавки налога", ti % 100 === 99, String(ti));
  await p.evaluate(() => { state.taxOn = false; state.taxIn = false; load(); calc(); });
  // заказ
  await p.fill("#ordName", "Тест красивая цена"); await p.evaluate(() => document.getElementById("ordSave").click()); await p.waitForTimeout(400);
  const o = await p.evaluate(() => { const o = orders.find(x => x.name === "Тест красивая цена"); return o && o.sale; });
  ok("заказ сохраняется по красивой цене", o % 100 === 99, String(o));
  ok("переключатель синхронизируется как настройка", await p.evaluate(() => SET_KEYS.includes("charm")));
  await p.reload(); await p.waitForTimeout(800);
  ok("переключатель переживает перезагрузку", await p.evaluate(() => state.charm === true && document.getElementById("charmOn").checked && lastTot.sale % 100 === 99));
  if (OUT) { fs.mkdirSync(OUT, { recursive: true }); await p.evaluate(() => { const b = document.querySelector('[data-more="cb"]'); if (b && b.getAttribute("aria-expanded") !== "true") b.click(); }); await p.waitForTimeout(500); await (await p.$("#combo")).screenshot({ path: OUT + "/charm-1440.png" }); }
  await p.click('button.q[aria-controls="tipCharm"]'); await p.waitForTimeout(300);
  const tip = await p.evaluate(() => { const t = document.getElementById("tipCharm"), r = t.getBoundingClientRect(); return { vis: r.width > 0 && r.height > 0 && getComputedStyle(t).visibility !== "hidden", txt: /2237/.test(t.textContent) }; });
  ok("подсказка «?» у переключателя открывается и объясняет правило", tip.vis && tip.txt, JSON.stringify(tip));
  await p.keyboard.press("Escape");
  await toggle(); await p.waitForTimeout(200);
  ok("выключение возвращает обычную цену", await p.evaluate(() => !state.charm && document.getElementById("cbRndRow").hidden));
  ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
} catch (e) { console.log("FAIL исключение", String(e).slice(0, 300)); fails++; }
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
