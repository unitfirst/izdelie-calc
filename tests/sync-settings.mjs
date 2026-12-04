// Фаза E: синхронизация НАСТРОЕК (документ settings, gear, onb) между устройствами на эмуляторе Apps Script.
// NODE_PATH=<путь с playwright-core> node tests/sync-settings.mjs <корень сайта>
// Ожидание везде = правильное поведение для пользователя; известные баги дают FAIL (это нормально, баги не чиним).
import path from "path";
import { loadPW, startSite, makeEnv, KEY, stats } from "./lib/sync-helpers-E.mjs";
const { chromium } = await loadPW();
const ROOT = path.resolve(process.argv[2] || ".");
const site = await startSite(ROOT);
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const J = v => JSON.stringify(v);
const browser = await chromium.launch({ channel: "chrome", headless: true });

async function scenario(name, fn) {
  const E = await makeEnv(browser, site.url);
  try { await fn(E); }
  catch (e) { fails++; console.log("FAIL", name, "исключение:", e && e.message); }
  await E.close();
}
const pair = async E => { const A = await E.device("A"), B = await E.device("B"); await E.connect(A); await E.connect(B); return [A, B]; };

// ---- S20: A офлайн правит gear позже, чем B правил тариф: тариф B должен остаться
await scenario("S20", async E => {
  const [A, B] = await pair(E);
  A.off = true;
  await E.setTariff(B, 13); await E.sync(B);
  ok("S20 тариф B дошёл до сервера", E.srv().doc.tariff === 13, "tariff=" + E.srv().doc.tariff);
  await sleep(30);
  await E.gearSet(A, "dryer", 1000);                     // правка A офлайн, позже по времени
  A.off = false; await E.sync(A); await E.sync(B); await E.sync(A);
  const d = E.srv().doc;
  ok("S20 на сервере тариф B (13) и gear A (dryer) одновременно", d.tariff === 13 && !!(d.gear && d.gear.ck && d.gear.ck.dryer), "tariff=" + d.tariff + " gear.ck=" + J(d.gear && d.gear.ck));
  ok("S20 у B после синка тариф B не откатился", (await E.stTariff(B)) === 13, "B tariff=" + (await E.stTariff(B)));
  ok("S20 у A после синка тариф 13 и gear dryer", (await E.stTariff(A)) === 13 && (await E.gearOf(A)).ck.includes("dryer"), "A tariff=" + (await E.stTariff(A)));
});

// ---- S21: часы устройства вперёд на час: правка с другого устройства, сделанная позже, должна выиграть
await scenario("S21", async E => {
  const A = await E.device("A", { skewMs: 3600e3 }), B = await E.device("B");
  await E.connect(A); await E.connect(B);
  await E.setTariff(A, 30); await E.sync(A);
  await sleep(30);
  await E.setTariff(B, 40); await E.sync(B); await E.sync(A); await E.sync(B);
  const t = E.srv().doc.tariff;
  ok("S21 более поздняя правка B (40) не отвергнута из-за часов A (+1 ч)", t === 40, "сервер tariff=" + t + ", у B после синка " + (await E.stTariff(B)));
});

// ---- S22: первое подключение
await scenario("S22a", async E => {
  const B = await E.device("B"); await E.connect(B); await E.setTariff(B, 13); await E.sync(B);
  const C = await E.device("C");
  await C.page.goto(site.url);                          // без ключа, правим до подключения
  await C.page.fill("#tariff", "99"); await C.page.dispatchEvent("#tariff", "input");
  await C.page.evaluate(() => localStorage.setItem("p3dlast", JSON.stringify(new Date().toISOString())));   // уже синхронизировал заказы раньше: экрана загрузки нет
  await C.page.goto(site.url + "#k=" + KEY); await C.page.reload();
  await C.page.waitForFunction(() => localStorage.getItem("p3dsetok"), null, { timeout: 15000 });
  await E.settle(C);
  const t = await E.stTariff(C), s = E.srv().doc.tariff;
  ok("S22 первое подключение берёт настройки сервера (решение 02.12, тест setok): локальная правка до подключения не уходит на сервер", t === 13 && s === 13, "у C tariff=" + t + ", на сервере " + s);
});
await scenario("S22b", async E => {
  const post = (u, js, first) => E.emu.call.post({ k: KEY, settings: Object.assign({ updated: u, json: js }, first ? { first: true } : {}) });
  const r1 = post("2026-12-01T10:00:00.000Z", '{"tariff":13}', true);
  ok("S22 первый документ при пустом сервере принят", r1.settings && !r1.kept && E.srv().doc.tariff === 13, J(r1));
  const r2 = post("2026-12-01T11:00:00.000Z", '{"tariff":77}', true);
  ok("S22 first:true при существующем документе возвращает kept и не затирает", r2.kept === true && E.srv().doc.tariff === 13, J(r2) + " сервер tariff=" + E.srv().doc.tariff);
  const r3 = post("2026-12-01T09:00:00.000Z", '{"tariff":55}', false);
  ok("S22 более старый документ отвергается (kept)", r3.kept === true && E.srv().doc.tariff === 13, J(r3));
  const D = await E.device("D"); await E.connect(D);
  ok("S22 новое устройство получает серверный документ", (await E.stTariff(D)) === 13, "tariff=" + (await E.stTariff(D)));
});

// ---- S23: «Открыть расчёт» старого заказа не должен менять общие настройки
await scenario("S23", async E => {
  const [A, B] = await pair(E);
  await E.setTariff(A, 10);
  await A.page.fill("#ordName", "Старый"); await A.page.evaluate(() => document.getElementById("ordSave").click());
  await E.sync(A);
  await sleep(30);
  await E.setTariff(A, 20); await E.sync(A); await E.sync(B);
  ok("S23 до открытия: у B тариф 20, заказ «Старый» с тарифом 10 в снимке", (await E.stTariff(B)) === 20 && await B.page.evaluate(() => (orders.find(o => o.name === "Старый") || { snap: {} }).snap.tariff === 10), "B tariff=" + (await E.stTariff(B)));
  await B.page.evaluate(() => { setTab("orders"); renderOrders(); document.querySelector("[data-open]").click(); });
  await sleep(700); await E.sync(B); await E.sync(A);
  ok("S23 «Открыть расчёт» не изменил общий документ на сервере", E.srv().doc.tariff === 20, "сервер tariff=" + E.srv().doc.tariff);
  ok("S23 тариф на втором устройстве A остался 20", (await E.stTariff(A)) === 20, "A tariff=" + (await E.stTariff(A)));
});

// ---- S24: «Сбросить» сохраняет gear и onb (на сервере и на новом устройстве)
await scenario("S24", async E => {
  const [A, B] = await pair(E);
  await E.gearSet(A, "dryer", 1000); await E.onbSet(A, 3, true); await E.sync(A); await E.sync(B);
  ok("S24 до сброса gear и onb на сервере", !!(E.srv().doc.gear && E.srv().doc.gear.ck.dryer) && !!E.srv().doc.onb, "gear=" + !!E.srv().doc.gear + " onb=" + !!E.srv().doc.onb);
  await A.page.evaluate(() => document.getElementById("reset").onclick()); await sleep(700); await E.sync(A);
  const d = E.srv().doc;
  ok("S24 после «Сбросить» gear остался на сервере", !!(d.gear && d.gear.ck && d.gear.ck.dryer), "gear=" + J(d.gear));
  ok("S24 после «Сбросить» onb остался на сервере", !!(d.onb && d.onb.done), "onb=" + J(d.onb));
  await E.sync(B);
  ok("S24 у B gear сохранён", (await E.gearOf(B)).ck.includes("dryer"), J((await E.gearOf(B)).ck));
  const C = await E.device("C"); await E.connect(C);
  ok("S24 новое устройство C получило gear", (await E.gearOf(C)).ck.includes("dryer"), J((await E.gearOf(C)).ck));
  { const o = await E.onbOf(C); ok("S24 новое устройство C получило onb с сервера (пройдено)", !!(o.mirror && o.mirror.done && o.mirror.at), J(o)); }
});

// ---- S30: зеркало state.gear / state.onb после применения чужого документа при более новом локальном
await scenario("S30gear", async E => {
  const [A, B] = await pair(E);
  await E.gearSet(B, "sand", 500); await E.sync(B); await E.sync(A);   // у обоих уже есть документ с gear B
  A.off = true; await E.gearSet(A, "dryer", 1000); await sleep(30);
  await E.setTariff(B, 13); await E.sync(B);
  A.off = false; await E.sync(A);
  const g = await E.gearOf(A);
  ok("S30 у A после применения документа B локальный gear цел", g.ck.includes("dryer"), J(g.ck));
  ok("S30 зеркало state.gear у A совпадает с локальным gear", J(g.mirror) === J(g.ck), "локально " + J(g.ck) + ", зеркало " + J(g.mirror));
  await E.sync(A); await E.sync(B); await E.sync(A);
  ok("S30 gear A дошёл до сервера", !!(E.srv().doc.gear && E.srv().doc.gear.ck && E.srv().doc.gear.ck.dryer), "gear=" + J(E.srv().doc.gear && E.srv().doc.gear.ck));
  ok("S30 gear A дошёл до B", (await E.gearOf(B)).ck.includes("dryer"), J((await E.gearOf(B)).ck));
});
await scenario("S30onb", async E => {
  const [A, B] = await pair(E);
  await E.onbSet(B, 1, false); await E.sync(B); await E.sync(A);
  A.off = true; await E.onbSet(A, 4, true); await sleep(30);
  await E.setTariff(B, 13); await E.sync(B);
  A.off = false; await E.sync(A);
  const o = await E.onbOf(A);
  ok("S30 у A после документа B локальное обучение цело (пройдено)", o.done === true, J(o));
  ok("S30 зеркало state.onb у A совпадает с локальным", o.mirror && o.mirror.at === o.at && o.mirror.done === o.done, J(o));
  await E.sync(A); await E.sync(B);
  ok("S30 onb A дошёл до сервера и до B", !!(E.srv().doc.onb && E.srv().doc.onb.done) && (await E.onbOf(B)).done === true && (await E.onbOf(B)).at === o.at, "сервер onb=" + J(E.srv().doc.onb) + ", B " + J(await E.onbOf(B)));
});

// ---- S31: окупаемость на втором устройстве
await scenario("S31", async E => {
  const [A, B] = await pair(E);
  await E.gearSet(A, "dryer", 1000); await E.sync(A); await E.sync(B);
  ok("S31 цена и отметка дошли до B", J((await E.gearOf(B)).pr) === J({ dryer: 1000 }), J((await E.gearOf(B)).pr));
  const pay = d => d.page.evaluate(() => { const g = gearPay(); return { st: g.st, open: g.open, share: Math.round(g.share * 100) / 100 }; });
  await A.page.evaluate(() => { const s = document.getElementById("ordStatus"); s.value = "Оплачен"; s.dispatchEvent(new Event("input", { bubbles: true })); s.dispatchEvent(new Event("change", { bubbles: true })); });
  await A.page.fill("#ordName", "Оплаченный"); await A.page.evaluate(() => document.getElementById("ordSave").click());
  const og = await A.page.evaluate(() => (orders.find(o => o.name === "Оплаченный") || {}).gear);
  ok("S31 заказ записал вклад o.gear > 0", og > 0, "o.gear=" + og);
  await E.sync(A); await E.sync(B);
  const pa = await pay(A), pb = await pay(B);
  ok("S31 покупка окупается на обоих одинаково (пул из «Оплачен»)", J(pa.st) === J(pb.st) && pb.st.dryer && pb.st.dryer.got > 0, "A " + J(pa.st) + " / B " + J(pb.st));
  await A.page.evaluate(() => { const o = orders.find(x => x.name === "Оплаченный"); o.status = "В работе"; touch(o); saveOrders(); });
  await E.sync(A); await E.sync(B);
  const pa2 = await pay(A), pb2 = await pay(B);
  ok("S31 смена статуса на A: пул B пересчитан и равен A", J(pa2.st) === J(pb2.st) && pb2.st.dryer.got === 0, "A " + J(pa2.st) + " / B " + J(pb2.st));
  // заказ без поля gear (до v1.9) не ломает и не даёт вклад
  await A.page.evaluate(() => { const o = orders.find(x => x.name === "Оплаченный"); o.status = "Оплачен"; delete o.gear; touch(o); saveOrders(); });
  await E.sync(A); await E.sync(B);
  const pa3 = await pay(A), pb3 = await pay(B);
  ok("S31 заказ без gear: оба устройства считают одинаково, без ошибок", J(pa3.st) === J(pb3.st) && !A.errs.length && !B.errs.length, "A " + J(pa3.st) + " / B " + J(pb3.st) + " " + [...A.errs, ...B.errs].join("|"));
});
await scenario("S31b", async E => {
  // заказ сохранён на B до получения gear с сервера: вклад должен учесться, и устройства должны сойтись
  const A = await E.device("A"), B = await E.device("B"); await E.connect(A); await E.connect(B);
  B.off = true;
  await E.gearSet(A, "dryer", 1000); await E.sync(A);
  await B.page.evaluate(() => { const s = document.getElementById("ordStatus"); s.value = "Оплачен"; s.dispatchEvent(new Event("input", { bubbles: true })); s.dispatchEvent(new Event("change", { bubbles: true })); });
  await B.page.fill("#ordName", "До gear"); await B.page.evaluate(() => document.getElementById("ordSave").click());
  B.off = false; await E.sync(B); await E.sync(A); await E.sync(B);
  const pay = d => d.page.evaluate(() => { const g = gearPay(); return J(g.st); function J(v) { return JSON.stringify(v); } });
  const pa = await pay(A), pb = await pay(B), og = await B.page.evaluate(() => (orders.find(o => o.name === "До gear") || {}).gear);
  ok("S31b оба устройства считают окупаемость одинаково", pa === pb, "A " + pa + " / B " + pb);
  console.log("INFO S31b заказ, сохранённый до получения gear: o.gear=" + og + " (решение 04.12: вклад фиксируется при сохранении; первый вход закрыт экраном загрузки, до настроек заказ не сохранить)");
});

// ---- S27: нет эха после применения документа; S25: правка во время отправки
await scenario("S27", async E => {
  const [A, B] = await pair(E);
  await E.setTariff(A, 13); await E.sync(A); await E.sync(B);
  const upd = E.srv().updated, n = E.settingsPosts();
  await E.sync(A); await E.sync(B); await E.sync(A); await E.sync(B);
  ok("S27 после применения нет эха: новых отправок настроек нет", E.settingsPosts() === n && E.srv().updated === upd, "отправок +" + (E.settingsPosts() - n) + ", updated " + (E.srv().updated === upd ? "тот же" : "изменился"));
  ok("S27 у обоих очередь настроек пуста", !(await A.page.evaluate(() => setQ)) && !(await B.page.evaluate(() => setQ)));
});
await scenario("S25", async E => {
  const [A] = await pair(E);
  E.emu.delay = 600;
  const n0 = E.settingsPosts();
  await E.setTariff(A, 11);
  for (let i = 0; i < 100 && E.settingsPosts() === n0; i++) await sleep(50);   // отправка пошла, ответ ещё не вернулся
  await E.setTariff(A, 22);
  await E.settle(A); E.emu.delay = 0; await sleep(900);
  const q = await A.page.evaluate(() => setQ), s = E.srv().doc.tariff;
  ok("S25 правка во время отправки не потеряна: на сервере 22 или она в очереди", s === 22 || q === true, "сервер tariff=" + s + ", setQ=" + q);
  await E.sync(A);
  ok("S25 следующий синк доставляет правку (22)", E.srv().doc.tariff === 22, "сервер tariff=" + E.srv().doc.tariff);
});

// ---- S28: размер документа и лимит 45 000
await scenario("S28", async E => {
  const [A, B] = await pair(E);
  await A.page.evaluate(() => { gearLoad(); gearNorm(); for (let i = 0; i < 60; i++) { const id = "item" + i + "_" + "x".repeat(10); gearS.ck[id] = 1; gearS.pr[id] = 1000 + i * 37; gearS.d[id] = new Date().toISOString(); if (i % 3 === 0) gearS.ok[id] = 1; } gearSave(); });
  await E.sync(A);
  const s = E.srv();
  ok("S28 gear на 60 позиций с ценами целиком на сервере и далеко от лимита", Object.keys(s.doc.gear.ck).length === 60 && s.len < 45000, "длина документа " + s.len + " из 45000");
  await E.sync(B);
  ok("S28 B получил все 60 позиций", (await E.gearOf(B)).ck.length === 60, String((await E.gearOf(B)).ck.length));
  const keep = await A.page.evaluate(() => state.carrier), updBefore = E.srv().updated;
  await A.page.evaluate(() => { state.carrier = "я".repeat(46000); settingsWatch(); });
  await E.sync(A);
  const txt = await A.page.evaluate(() => document.getElementById("syncTxt").textContent);
  ok("S28 документ больше лимита: сервер не принял, прежний цел", E.srv().updated === updBefore, "updated " + (E.srv().updated === updBefore ? "прежний" : "изменён"));
  ok("S28 при bad_settings пользователь видит причину (лимит размера настроек)", /настройк/i.test(txt) && /(больш|размер|лимит|слишком)/i.test(txt), "строка синка: «" + txt + "»");
  await A.page.evaluate(k => { state.carrier = k; settingsWatch(); }, keep); await E.sync(A);
  ok("S28 после возврата в норму настройки снова уходят", E.srv().updated !== updBefore, "updated " + (E.srv().updated !== updBefore ? "новый" : "прежний"));
});

// ---- S29: старый клиент (без gear / onb) перезаписал документ: gear/onb не должны пропасть с сервера
await scenario("S29", async E => {
  const [A, B] = await pair(E);
  await E.gearSet(A, "dryer", 1000); await E.onbSet(A, 3, true); await E.sync(A); await E.sync(B);
  const cur = E.srv(), old = Object.assign({}, cur.doc); delete old.gear; delete old.onb; old.tariff = 31;
  const r = E.emu.call.post({ k: KEY, settings: { updated: new Date(Date.now() + 2000).toISOString(), json: J(old) } });
  await E.sync(B); await sleep(30); await E.sync(B); await E.sync(A); await E.sync(B);
  const d = E.srv().doc;
  ok("S29 старый клиент записал документ без gear/onb (предпосылка)", r.settings && !r.kept, J(r));
  ok("S29 после синка новых клиентов gear вернулся на сервер", !!(d.gear && d.gear.ck && d.gear.ck.dryer), "gear=" + J(d.gear && d.gear.ck));
  ok("S29 после синка новых клиентов onb вернулся на сервер", !!d.onb, "onb=" + J(d.onb));
  const C = await E.device("C"); await E.connect(C);
  ok("S29 новое устройство получает gear", (await E.gearOf(C)).ck.includes("dryer"), J((await E.gearOf(C)).ck));
});

// ---- S32: обучение на двух устройствах; S33: обучение на устаревшем телефоне не откатывает чужие настройки
await scenario("S32", async E => {
  const [A, B] = await pair(E);
  await E.onbSet(A, 2, false); await E.sync(A); await E.sync(B);
  const b = await E.onbOf(B);
  ok("S32 B продолжает с шага A (i=2)", b.i === 2 && !b.done, J(b));
  await E.onbSet(A, 5, true); await E.sync(A); await E.sync(B);
  ok("S32 обучение пройдено на A: B закрыто (done)", (await E.onbOf(B)).done === true, J(await E.onbOf(B)));
  ok("S32 экран обучения на B закрыт", await B.page.evaluate(() => !onbEl || onbEl.hidden));
  ok("S32 показ шага без действия не меняет at", await (async () => { const a1 = (await E.onbOf(B)).at; await E.sync(B); await E.sync(A); return (await E.onbOf(B)).at === a1; })());
});
await scenario("S33", async E => {
  const [A, B] = await pair(E);
  A.off = true;                                           // телефон A не знает о правке B
  await E.setTariff(B, 13); await E.sync(B);
  await sleep(30);
  await E.onbSet(A, 1, false);                           // A проходит шаг обучения
  A.off = false; await E.sync(A); await E.sync(B); await E.sync(A);
  const t = E.srv().doc.tariff;
  ok("S33 обучение на устаревшем A не откатило тариф B (13)", t === 13, "сервер tariff=" + t + ", у B " + (await E.stTariff(B)));
});

await browser.close(); site.close();
console.log("запросов вне эмулятора отклонено: " + stats.leaked + " (к script.google.com — 0)");
console.log(fails ? `FAIL ${fails}` : "ВСЁ OK"); process.exit(fails ? 1 : 0);
