// «Штук в заказе»: вес и время одной штуки × количество, скидка за объём, перевод старых заказов (без pq).
// NODE_PATH=... node tests/qty.mjs <корень сайта> [папка кадров]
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
const num = t => +String(t).replace(/[^\d,]/g, "").replace(",", ".");
const setVal = (id, v) => p.evaluate(([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); e.dispatchEvent(new Event("change", { bubbles: true })); }, [id, v]);
const read = () => p.evaluate(() => ({ total: document.getElementById("total").textContent, total2: document.getElementById("total2").textContent, sale: document.getElementById("sale").textContent,
  meta: document.getElementById("saleMeta").textContent, per: document.getElementById("perPiece").textContent }));
const shot = async n => { if (!OUT) return; fs.mkdirSync(OUT, { recursive: true }); await p.locator("#rcPrint").screenshot({ path: path.join(OUT, n + ".png") }); };
try {
  await p.goto(URL0); await p.waitForTimeout(800);
  await p.evaluate(() => { const b = document.querySelector('.tab[data-tab="print"]'); if (b) b.click(); });
  await setVal("weight", "45"); await setVal("hours", "3"); await setVal("mins", "30"); await setVal("qty", "1"); await p.waitForTimeout(200);
  const r1 = await read(); await shot("qty1"); console.log("1 шт:", JSON.stringify(r1));
  await setVal("qty", "2"); await p.waitForTimeout(200);
  const r2 = await read(); await shot("qty2"); console.log("2 шт:", JSON.stringify(r2));
  await setVal("qty", "3"); await p.waitForTimeout(200);
  const r3 = await read(); await shot("qty3"); console.log("3 шт:", JSON.stringify(r3));
  const c1 = num(r1.total2), c2 = num(r2.total2), s1 = num(r1.sale), s2 = num(r2.sale), s3 = num(r3.sale);
  ok("себестоимость заказа растёт с количеством", c2 > c1, `${c1} → ${c2}`);
  ok("цена штуки падает", s2 < s1 && s3 < s2, `${s1} → ${s2} → ${s3}`);
  ok("сумма заказа растёт", s2 * 2 > s1 && s3 * 3 > s2 * 2, `${s1} → ${s2 * 2} → ${s3 * 3}`);
  ok("вес и время × количество", /90(,00)? г · 7 ч 0 мин/.test(r2.per.replace(/ /g, " ")), r2.per);
  ok("скидка в строке под ценой", /скидка \d+% за 2 шт/.test(r2.meta), r2.meta);
  await setVal("qtyDisc", "0"); await p.waitForTimeout(200);
  const r2n = await read(); console.log("0%:", JSON.stringify(r2n)); ok("скидка 0% (3 шт) — строки скидки нет", !/скидка/.test(r2n.meta), r2n.meta);
  ok("3 шт без скидки дороже, чем со скидкой", num(r2n.sale) > s3, `${num(r2n.sale)} vs ${s3}`);
  await setVal("qtyDisc", "20"); await setVal("qty", "1"); await p.waitForTimeout(200);
  const tip = await p.evaluate(() => document.getElementById("tip4").textContent);
  ok("в подсказке формула и пример", /× \(1 − 1 \/ штук\)/.test(tip) && /180 ₽/.test(tip), tip.slice(0, 80));
  // перевод старого состояния: qty 2, вся печать 90 г 7 ч, pq нет → 45 г 3 ч 30 мин за штуку
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem("p3dcalc") || "{}"); delete s.pq; Object.assign(s, { qty: 2, weight: 90, hours: 7, mins: 0 }); localStorage.setItem("p3dcalc", JSON.stringify(s)); });
  await p.reload(); await p.waitForTimeout(800);
  const v = await p.evaluate(() => ["weight", "hours", "mins", "qty"].map(i => document.getElementById(i).value).join("/"));
  ok("старое состояние переведено на штуку", v === "45/3/30/2", v);
  const dv = await p.evaluate(() => document.getElementById("qtyDisc").value);
  ok("старый заказ без скидки (сумма не меняется)", dv === "0", dv);
  const rm = await read(); ok("сумма старого состояния та же (90 г, 7 ч)", /90(,00)? г · 7 ч 0 мин/.test(rm.per.replace(/ /g, " ")), rm.per);
  ok("нет ошибок на странице", !errs.length, errs.join(" | "));
} catch (e) { fails++; console.log("FAIL исключение", String(e).slice(0, 300)); }
await b.close(); site.close();
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); process.exit(fails ? 1 : 0);
