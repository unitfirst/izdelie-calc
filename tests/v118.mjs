// v1.18.0: «Что улучшить» на всех устройствах, футер на мобайле, «Наверх», остаток ресурса принтера. node tests/v118.mjs <корень> <папка кадров>
// node check.mjs <root> <outdir>  — идеи на двух устройствах, футер на мобайле, «Наверх», остаток ресурса
import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
const require = createRequire("/Users/mattthewprokofev/.npm/_npx/13ab0715f9f30c2e/node_modules/");
const { chromium, webkit } = require("playwright-core");
const [ROOT, OUT] = [path.resolve(process.argv[2]), process.argv[3]]; fs.mkdirSync(OUT, { recursive: true });
const MIME = { html: "text/html; charset=utf-8", js: "text/javascript", css: "text/css", svg: "image/svg+xml", png: "image/png", webp: "image/webp", woff2: "font/woff2", json: "application/json", jpg: "image/jpeg" };
const site = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html"; const f = path.join(ROOT, p);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": MIME[p.split(".").pop()] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise(r => site.listen(0, "127.0.0.1", r));
const URL0 = "http://127.0.0.1:" + site.address().port + "/";
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
for (const [bn, bt] of [["chrome", chromium], ["webkit", webkit]]) {
  const b = bn === "chrome" ? await bt.launch({ channel: "chrome", headless: true }) : await bt.launch({ headless: true });
  const mk = async (pre) => { const ctx = await b.newContext({ serviceWorkers: "block" });
    await ctx.addInitScript(pre => { if (!sessionStorage.getItem("x")) { sessionStorage.setItem("x", "1"); localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); if (pre) localStorage.setItem("p3dideas", pre); } }, pre || "");
    await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
    const pg = await ctx.newPage(); pg.errs = []; pg.on("pageerror", e => pg.errs.push(String(e))); pg.on("dialog", d => d.accept());
    await pg.setViewportSize({ width: 390, height: 844 }); await pg.goto(URL0); await pg.waitForTimeout(1000); return pg; };
  // 1. компьютер со старым списком (p3dideas), телефон пустой
  const old = JSON.stringify([{ id: "iold1", ts: "2026-12-06T10:00:00.000Z", text: "Сделать кнопку наверх", sent: true }, { id: "iold2", ts: "2026-12-06T11:00:00.000Z", text: "Не отправленная идея", sent: false }]);
  const pc = await mk(old), ph = await mk("");
  const pcL = await pc.evaluate(() => ({ n: ideasLive().length, gone: localStorage.getItem("p3dideas"), q: JSON.parse(localStorage.getItem("p3dideasq") || "{}") }));
  ok(`${bn}: старый список перенесён в настройки`, pcL.n === 2 && pcL.gone === null && pcL.q.iold2 === "Не отправленная идея", JSON.stringify(pcL));
  // новая идея на компьютере
  await pc.evaluate(() => { setTab("ideas", true); }); await pc.fill("#ideaText", "Третья идея с компьютера"); await pc.click("#ideaSend"); await pc.waitForTimeout(200);
  const doc = await pc.evaluate(() => JSON.stringify(setDoc()));
  // телефон получает документ настроек
  await ph.evaluate(d => { const r = setMerge(d, new Date().toISOString(), false); localStorage.setItem("p3dcalc", JSON.stringify(state)); renderIdeas(); setTab("ideas", true); return r; }, doc);
  const phL = await ph.evaluate(() => [...document.querySelectorAll("#ideaList .idea .t")].map(e => e.textContent));
  ok(`${bn}: телефон видит идеи компьютера`, phL.length === 3 && phL[0] === "Третья идея с компьютера", JSON.stringify(phL));
  await ph.screenshot({ path: path.join(OUT, `ideas-phone-${bn}.png`) });
  // удаление на телефоне -> надгробие -> исчезает на компьютере
  await ph.click(`#ideaList .idel[data-iid="iold1"]`); await ph.waitForTimeout(100);
  const doc2 = await ph.evaluate(() => JSON.stringify(setDoc()));
  const pcL2 = await pc.evaluate(d => { setMerge(d, new Date(Date.now() + 1000).toISOString(), false); renderIdeas(); return ideasLive().map(i => i.id); }, doc2);
  ok(`${bn}: «Убрать» на телефоне убирает и на компьютере`, !pcL2.includes("iold1") && pcL2.length === 2, JSON.stringify(pcL2));
  // размер документа: 30 длинных идей не раздувают настройки
  const sz = await pc.evaluate(() => { for (let k = 0; k < 30; k++) state.sugg.unshift({ id: "z" + k, ts: new Date(Date.now() + k).toISOString(), upd: "x", text: "й".repeat(5000), sent: true }); saveIdeas(); return { n: state.sugg.length, len: JSON.stringify(setDoc()).length }; });
  ok(`${bn}: список не больше 20, документ < 45 000`, sz.n <= 20 && sz.len < 45000, JSON.stringify(sz));
  ok(`${bn}: ошибок JS нет (идеи)`, pc.errs.length + ph.errs.length === 0, pc.errs.concat(ph.errs).join(" | "));
  // 2. футер на мобайле
  for (const w of [320, 390, 540, 820]) { await ph.setViewportSize({ width: w, height: 800 });
    for (const tab of ["print", "guide"]) { await ph.evaluate(t => setTab(t, true), tab); await ph.waitForTimeout(250);
      const f = await ph.evaluate(() => { const row = document.querySelector("footer.pagefoot .footrow"), rr = row.getBoundingClientRect();
        const kids = [...row.children].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().left - rr.left)); const tt = document.getElementById("toTop");
        return { kids, top: !!tt.offsetParent, long: document.documentElement.scrollHeight > innerHeight * 3, over: document.documentElement.scrollWidth - innerWidth }; });
      if (w <= 540) { ok(`${bn} ${w} ${tab}: футер по левому краю`, f.kids.every(x => x === 0) && f.over <= 0, JSON.stringify(f)); ok(`${bn} ${w} ${tab}: «Наверх» есть на длинной странице`, f.top === f.long && (tab !== "guide" || f.top), JSON.stringify(f)); }
      else ok(`${bn} ${w} ${tab}: на планшете «Наверх» нет`, !f.top, JSON.stringify(f));
      if (bn === "chrome" && tab === "guide" && w <= 390) { await ph.evaluate(() => scrollTo(0, document.documentElement.scrollHeight)); await ph.waitForTimeout(300); await ph.screenshot({ path: path.join(OUT, `foot-${w}-${tab}-after.png`) }); }
    } }
  await ph.setViewportSize({ width: 390, height: 800 }); await ph.evaluate(() => setTab("guide", true)); await ph.evaluate(() => scrollTo(0, document.documentElement.scrollHeight)); await ph.waitForTimeout(200);
  await ph.click("#toTop"); await ph.waitForTimeout(1500); ok(`${bn}: «Наверх» прокручивает в начало`, await ph.evaluate(() => scrollY < 5), String(await ph.evaluate(() => scrollY)));
  // 3. остаток ресурса
  await ph.evaluate(() => setTab("print", true));
  const life = async () => ph.evaluate(() => document.getElementById("lifeLeft").textContent);
  await ph.evaluate(() => { orders.length = 0; state.lifeHours = 6000; state.buyDate = ""; state.lifeFix = null; load(); calc(); });
  ok(`${bn}: без заказов 6 000 из 6 000`, /Осталось 6\s000 ч из 6\s000 ч/.test(await life()), await life());
  await ph.evaluate(() => { const sn = JSON.parse(JSON.stringify(state)); sn.hours = 10; sn.mins = 0; sn.qty = 2; sn.pq = true; orders.push({ id: "t1", date: new Date().toISOString(), status: "В работе", snap: sn, parts: {} }); orders.push({ id: "t2", date: new Date().toISOString(), status: "Отменён", snap: sn, parts: {} }); calc(); });
  ok(`${bn}: заказ 2 шт × 10 ч → 5 980, отменённый не считается`, /Осталось 5\s980 ч из 6\s000 ч · по заказам ушло 20 ч/.test(await life()), await life());
  await ph.click("#lifeFixBtn"); ok(`${bn}: в поле правки текущий остаток`, (await ph.inputValue("#lifeFixIn")) === "5980");
  await ph.fill("#lifeFixIn", "5900"); await ph.click("#lifeFixSave"); await ph.waitForTimeout(100);
  ok(`${bn}: правка → 5 900, ресурс не тронут`, /Осталось 5\s900 ч из 6\s000 ч · поправлено/.test(await life()) && await ph.evaluate(() => state.lifeHours === 6000), await life());
  await ph.evaluate(() => { const sn = JSON.parse(JSON.stringify(orders[0].snap)); sn.qty = 1; sn.hours = 5; orders.push({ id: "t3", date: new Date().toISOString(), status: "В работе", snap: sn, parts: {} }); calc(); });
  ok(`${bn}: новый заказ 5 ч после правки → 5 895`, /Осталось 5\s895 ч/.test(await life()), await life());
  const dep = await ph.evaluate(() => { const a = lastTot.cost; return a; });
  await ph.screenshot({ path: path.join(OUT, `life-${bn}.png`), clip: await ph.evaluate(() => { const r = document.getElementById("lifeLeft").closest(".fields").getBoundingClientRect(); return { x: 0, y: r.top + scrollY - 10, width: innerWidth, height: r.height + 200 }; }), fullPage: true });
  await ph.click("#lifeAutoBtn"); ok(`${bn}: «Считать по заказам» → 5 975`, /Осталось 5\s975 ч/.test(await life()), await life());
  const inSnap = await ph.evaluate(() => { state.lifeFix = { left: 1, used: 0, at: "x" }; const s = JSON.parse(JSON.stringify(state)); return "lifeFix" in s && SET_KEYS.includes("lifeFix"); });
  ok(`${bn}: lifeFix синхронизируется`, inSnap);
  ok(`${bn}: ошибок JS нет`, ph.errs.length === 0, ph.errs.join(" | "));
  await b.close();
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); site.close(); process.exit(fails ? 1 : 0);
