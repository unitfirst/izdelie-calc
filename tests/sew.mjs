// Рукоделие → Шитьё: расчёт ткани (отрезом и по площади), переключатель «Вязание | Шитьё», ткань в заказе и в «Новом заказе».
// NODE_PATH=... node tests/sew.mjs <корень сайта>
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
async function loadPW() {
  try { return await import("playwright-core"); } catch (e) {}
  for (const d of (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean)) { try { return createRequire(path.join(d, "x.js"))("playwright-core"); } catch (e) {} }
  throw new Error("playwright-core не найден: задайте NODE_PATH");
}
const { chromium } = await loadPW();
const ROOT = path.resolve(process.argv[2] || ".");
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp" };
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f)); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
const URL0 = "http://127.0.0.1:" + site.address().port + "/index.html";
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const b = await chromium.launch({ channel: "chrome", headless: true });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" });
await ctx.addInitScript(() => { try { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } catch (e) {} });
await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e).slice(0, 200)));
p.on("dialog", d => d.accept());
await p.goto(URL0); await p.waitForTimeout(800);
const set = async (id, v) => { await p.evaluate(([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); }, [id, String(v)]); await p.waitForTimeout(80); };
const vis = sel => p.evaluate(s => { const e = document.querySelector(s); return !!e && !e.closest("[hidden]") && e.getClientRects().length > 0; }, sel);
try {
  await p.evaluate(() => setTab("knit")); await p.waitForTimeout(300);
  ok("вкладка называется «Рукоделие»", (await p.textContent('.tab[data-tab="knit"] .tl')) === "Рукоделие");
  ok("по умолчанию видна пряжа, ткань скрыта", await vis("#yarnPrice") && !(await vis("#fabPrice")) && !(await vis("#sewHours")));
  await p.click('#txBar [data-tx="sew"]'); await p.waitForTimeout(200);
  ok("«Шитьё»: видна ткань и время шитья, пряжа скрыта", await vis("#fabPrice") && await vis("#sewHours") && !(await vis("#yarnPrice")) && !(await vis("#knitHours")));
  // обнулить вязание и прочее, чтобы считать только ткань
  await set("yarnUse", 0); await set("knitHours", 0); await set("knitMins", 0); await set("assembly", 0); await set("assemblyH", 0);
  await p.evaluate(() => { state.extras = []; renderList("extras"); calc(); });
  await set("fabPrice", 450); await set("fabWidth", 150); await set("fabL", 55); await set("fabW", 0);
  const cut = await p.evaluate(() => ({ t: document.getElementById("itTotal2").textContent, h: document.getElementById("fabHint").textContent, v: document.getElementById("txSewV").textContent }));
  ok("отрезом: 55 см → 60 см × 450 ₽/м = 270 ₽", cut.t.replace(/\s/g, "") === "270₽" && /отрез 60/.test(cut.h), JSON.stringify(cut));
  await p.evaluate(() => document.getElementById("fullCut").click()); await p.waitForTimeout(100); await set("fabW", 50);
  const ar = await p.evaluate(() => document.getElementById("itTotal2").textContent.replace(/\s/g, ""));
  ok("по площади: 55×50 см при ширине 150 → 82,5 ₽", ar === "82,50₽", ar);
  await set("fabW", 200); await p.evaluate(() => document.getElementById("fullCut").click()); await p.waitForTimeout(100);
  const two = await p.evaluate(() => document.getElementById("fabHint").textContent);
  ok("деталь шире ткани: две полосы → отрез 110 см", /отрез 110/.test(two), two);
  await set("fabW", 0); await set("sewHours", 2);
  const sw = await p.evaluate(() => ({ v: document.getElementById("txSewV").textContent.replace(/\s/g, ""), k: document.getElementById("txKnitV").textContent.replace(/\s/g, ""), r: state.rate }));
  ok("сумма на кнопке «Шитьё» = ткань + время × ставка", sw.v === (270 + 2 * sw.r).toLocaleString("ru-RU").replace(/\s/g, "") + "₽" && sw.k === "0₽", JSON.stringify(sw));
  ok("в составе есть строка «Ткань», нет пустой «Пряжи»", await p.evaluate(() => { const t = document.getElementById("itRows").textContent; return t.includes("Ткань") && !t.includes("Пряжа"); }));
  await set("fabGsm", 200); const wt = await p.evaluate(() => ({ g: lastFabG, hint: document.getElementById("fabHint").textContent }));
  ok("вес ткани: 55×150 см при 200 г/м² ≈ 165 г, в подсказке", Math.abs(wt.g - 165) < 0.5 && /165 г/.test(wt.hint), JSON.stringify(wt));
  const a0 = await p.evaluate(() => lastTot.ship[0]); await set("fabGsm", 2000); const b0 = await p.evaluate(() => lastTot.ship[0]); await set("fabGsm", 200); const sw0 = [a0, b0];
  ok("вес ткани идёт в доставку (тяжелее ткань — дороже посылка)", sw0[1] > sw0[0], JSON.stringify(sw0));
  // вязание выключено из заказа: поля остаются, в цене не считается
  await p.click('#txBar [data-tx="knit"]'); await set("yarnUse", 120); await set("knitHours", 3);
  const withK = await p.evaluate(() => lastTot.knit[0]);
  await p.evaluate(() => document.getElementById("txInc").click()); await p.waitForTimeout(150);
  const offK = await p.evaluate(() => ({ c: lastTot.knit[0], v: document.getElementById("txKnitV").textContent, keep: state.yarnUse, l: document.getElementById("txIncL").textContent, on: state.txOn }));
  ok("«Вязание входит в заказ» выкл: вязание не считается, поля на месте", offK.c < withK && offK.v === "не в заказе" && offK.keep === 120 && offK.on.knit === false && /Вязание входит/.test(offK.l), JSON.stringify({ withK, ...offK }));
  await p.click('#txBar [data-tx="sew"]'); await p.waitForTimeout(150);
  const sewL = await p.evaluate(() => ({ l: document.getElementById("txIncL").textContent, c: document.getElementById("txInc").checked }));
  ok("на «Шитьё» переключатель про шитьё и включён", /Шитьё входит/.test(sewL.l) && sewL.c, JSON.stringify(sewL));
  // заказ
  await p.fill("#ordName", "Тест шитьё"); await p.evaluate(() => document.getElementById("ordSave").click()); await p.waitForTimeout(400);
  const o = await p.evaluate(() => { const o = orders.find(x => x.name === "Тест шитьё"); return o && { fabL: o.snap.fabL, tx: o.snap.tx, sew: o.snap.sewHours, id: o.id, knitOff: o.snap.txOn && o.snap.txOn.knit === false }; });
  ok("заказ хранит ткань, время шитья, режим и что вязание выключено", o && o.fabL === 55 && o.sew === 2 && o.tx === "sew" && o.knitOff, JSON.stringify(o));
  await p.evaluate(() => document.getElementById("newOrder").click()); await p.waitForTimeout(400);
  const nw = await p.evaluate(() => ({ fabL: state.fabL, sew: state.sewHours, price: state.fabPrice, on: state.txOn.knit && state.txOn.sew }));
  ok("«Новый заказ» обнуляет расход ткани и время, включает обе части, цену ткани оставляет", nw.fabL === 0 && nw.sew === 0 && nw.price === 450 && nw.on, JSON.stringify(nw));
  await p.evaluate(() => setTab("orders")); await p.waitForTimeout(300);
  const det = await p.evaluate(id => { openOrderModal(orderById(id)); return document.getElementById("omBody").textContent; }, o.id);
  ok("в окне заказа есть строка «Шитьё»", det.includes("Шитьё") && det.includes("55"), det.slice(0, 120));
  ok("цена ткани синхронизируется как настройка", await p.evaluate(() => SET_KEYS.includes("fabPrice") && SET_KEYS.includes("fabWidth")));
  await p.reload(); await p.waitForTimeout(800);
  ok("режим «Шитьё» переживает перезагрузку", await p.evaluate(() => state.tx === "sew" && !document.querySelector('#pane-knit [data-txp="sew"]').hidden));
  ok("ошибок JS нет", errs.length === 0, errs.join(" | "));
} catch (e) { console.log("FAIL исключение", String(e).slice(0, 300)); fails++; }
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
