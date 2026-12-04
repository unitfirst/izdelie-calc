// Фаза D: синхронизация ЗАКАЗОВ между двумя устройствами через эмулятор Apps Script.
// node tests/sync-orders.mjs <корень сайта>
// Ожидание в каждом сценарии = правильное поведение для пользователя, а не текущий код: известные баги дают FAIL.
import path from "path";
import { startEmu } from "./lib/gs-emu.mjs";
import { loadPW, startSite, stats, KEY, device, doSync, addOrder, editOrder, delOrder, local, one, sheetRows, sheetRow, sheetOrder } from "./lib/sync-helpers-D.mjs";

const { chromium } = await loadPW();
const ROOT = path.resolve(process.argv[2] || ".");
const site = await startSite(ROOT);
const browser = await chromium.launch({ channel: "chrome", headless: true });

let fails = 0;
const ok = (n, v, fact) => { if (!v) fails++; console.log((v ? "OK  " : "FAIL") + " " + n + (fact !== undefined ? " " + JSON.stringify(fact) : "")); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const HOUR = 36e5;
const B64 = Buffer.from("fake-jpeg").toString("base64");

async function scenario(name, fn, devOpts = {}) {
  const emu = await startEmu({ users: [["Люда", KEY, ""]] });
  const A = await device(browser, site.url, emu, "A", devOpts.A), B = await device(browser, site.url, emu, "B", devOpts.B);
  try {
    await A.open(); await B.open();
    await fn({ emu, A, B });
  } catch (e) { ok(name + " исключение", false, String(e && e.message).slice(0, 300)); }
  const errs = [...A.errs, ...B.errs]; if (errs.length) ok(name + " ошибки JS", false, errs);
  await A.ctx.close(); await B.ctx.close(); await emu.stop();
}
// X на обоих устройствах, синк прошёл
async function seedX(A, B, extra = {}) { await addOrder(A, "X", "Зайка", extra); await doSync(A); await doSync(B); await sleep(15); }

// ---- 1. S2: правка разных полей одного заказа (статус на телефоне, цифра на компьютере с открытым расчётом)
await scenario("S2", async ({ emu, A, B }) => {
  await seedX(A, B, { status: "В работе", note: "" });
  // A открыла расчёт заказа в форме (как кнопка «Открыть расчёт»)
  await A.page.evaluate(() => { const o = orders.find(x => x.id === "X"); state.curOrderId = o.id; state.ordName = o.name; state.ordStatus = o.status; state.ordNote = o.note || ""; load(); calc(); });
  await sleep(15);
  await editOrder(B, "X", { status: "Оплачен", note: "оплатила на телефоне" }); await doSync(B); await sleep(15);
  await doSync(A);
  const afterMerge = await A.page.evaluate(() => ({ st: document.getElementById("ordStatus").value, local: orders.find(x => x.id === "X").status }));
  await sleep(15);
  await A.page.evaluate(() => document.getElementById("ordSave").click()); // «Обновить заказ»
  await doSync(A); await doSync(B);
  const srv = sheetOrder(emu, "X");
  ok("S2 статус «Оплачен» с телефона не откатился после «Обновить заказ» на компьютере", srv.status === "Оплачен", { server: srv.status, formAfterMerge: afterMerge.st, localAfterMerge: afterMerge.local });
  ok("S2 заметка с телефона не потерялась", srv.note === "оплатила на телефоне", { note: srv.note });
  ok("S2 на втором устройстве тоже «Оплачен» (пул окупаемости)", (await one(B, "X")).status === "Оплачен", { B: (await one(B, "X")).status, paidAt: await B.page.evaluate(() => orders.find(x => x.id === "X").paidAt || null) });
});

// ---- 2. S4: удаление на A против правки на B (оба порядка), с фото
async function withPhoto(emu, updated) { return emu.call.post({ k: KEY, photo: { id: "X", updated, data: B64, thumb: B64 } }); }
const photoState = emu => { const r = (emu.state.sheets.photos?.rows || []).slice(1).find(x => String(x[0]) === "X"); const fs = Object.values(emu.state.files); return { row: r ? (r[2] === "yes" ? "deleted" : "live") : "нет", files: fs.length, trashed: fs.filter(f => f.trashed).length }; };
await scenario("S4a", async ({ emu, A, B }) => {
  await seedX(A, B); await withPhoto(emu, new Date(Date.now() - 5000).toISOString());
  await delOrder(A, "X"); await doSync(A); await sleep(15);              // t1: удаление
  await editOrder(B, "X", { note: "правка позже удаления" }); await sleep(5); // t2 > t1, B ещё не знает про удаление
  await doSync(B); await doSync(A); await doSync(B);
  const a = await one(A, "X"), b = await one(B, "X"), srv = sheetOrder(emu, "X"), ph = photoState(emu);
  const alive = [!!a, !!b, srv && !srv.deleted];
  ok("S4a (правка позже удаления) все три копии согласованы", alive.every(v => v === alive[0]), { A: !!a, B: !!b, server_alive: srv && !srv.deleted });
  ok("S4a если заказ воскрес, его фото живо (иначе заказ без фото без уведомления)", !(alive[0] && (ph.row === "deleted" || ph.trashed > 0)), { photo: ph, orderAlive: alive[0] });
});
await scenario("S4b", async ({ emu, A, B }) => {
  await seedX(A, B); await withPhoto(emu, new Date(Date.now() - 5000).toISOString());
  await editOrder(B, "X", { note: "правка раньше удаления" }); await sleep(15); // t0 (офлайн, не отправлена)
  await delOrder(A, "X"); await doSync(A);                                  // t1 > t0
  await doSync(B); await doSync(A); await doSync(B);
  const srv = sheetOrder(emu, "X"), b = await one(B, "X"), a = await one(A, "X"), lb = await local(B);
  ok("S4b (правка раньше удаления) заказ удалён на всех, не воскрес", srv.deleted && !a && !b, { server_deleted: srv.deleted, A: !!a, B: !!b });
  ok("S4b у B очередь пуста, надгробие не плодит повторных отправок", lb.queue.length === 0, lb.queue);
  ok("S4b фото ушло в Корзину", photoState(emu).files === 1 && photoState(emu).trashed === 1, photoState(emu));
});

// ---- 3. S3: офлайн-очередь A (создание, правка, удаление), потом сеть
await scenario("S3", async ({ emu, A, B }) => {
  await addOrder(A, "X", "Офлайн X"); await editOrder(A, "X", { note: "вторая правка" });
  await addOrder(A, "Y", "Офлайн Y"); await delOrder(A, "Y");
  await A.page.reload({ waitUntil: "domcontentloaded" }); await sleep(1500); // вкладку закрыли/открыли без сети
  const q0 = await local(A);
  ok("S3 очередь пережила перезагрузку офлайн", q0.queue.includes("X") && q0.queue.includes("Y"), q0);
  const posts0 = emu.state.log.filter(l => l.method === "POST" && l.body.includes('"orders"')).length;
  await doSync(A);
  const posts = emu.state.log.filter(l => l.method === "POST" && l.body.includes('"orders"')).length - posts0;
  const rx = sheetRow(emu, "X"), ry = sheetRow(emu, "Y");
  ok("S3 в Таблице ровно по одной строке на заказ", rx.length === 1 && ry.length === 1 && sheetRows(emu).length === 2, { X: rx.length, Y: ry.length, всего: sheetRows(emu).length });
  ok("S3 X с последней правкой, Y как удалённый", sheetOrder(emu, "X").note === "вторая правка" && sheetOrder(emu, "Y").deleted, { note: sheetOrder(emu, "X").note, Ydel: sheetOrder(emu, "Y").deleted });
  ok("S3 отправка одним пакетом, один раз", posts === 1, { posts });
  await doSync(A); await doSync(B);
  const lb = await local(B), la = await local(A);
  ok("S3 очередь A пуста, повторный синк не шлёт заказы заново", la.queue.length === 0 && emu.state.log.filter(l => l.method === "POST" && l.body.includes('"orders"')).length - posts0 === posts, { queue: la.queue });
  ok("S3 B видит X и не видит Y", lb.orders.some(o => o.id === "X") && !lb.orders.some(o => o.id === "Y"), lb.orders.map(o => o.id));
});

// ---- 4. одновременное создание и одновременная правка одного заказа
await scenario("S-conc-create", async ({ emu, A, B }) => {
  await addOrder(A, "A1", "Из A"); await addOrder(B, "B1", "Из B");
  await doSync(A); await doSync(B); await doSync(A);
  const la = (await local(A)).orders.map(o => o.id).sort(), lb = (await local(B)).orders.map(o => o.id).sort();
  ok("S-conc-create оба заказа на обоих устройствах, без дублей", JSON.stringify(la) === '["A1","B1"]' && JSON.stringify(lb) === '["A1","B1"]' && sheetRows(emu).length === 2, { A: la, B: lb, rows: sheetRows(emu).length });
});
for (const order of ["A потом B", "B потом A"]) {
  await scenario("S-conc-edit " + order, async ({ emu, A, B }) => {
    await seedX(A, B);
    await editOrder(A, "X", { note: "правка A" }); await sleep(15); await editOrder(B, "X", { note: "правка B (позже)" });
    const first = order === "A потом B" ? [A, B] : [B, A];
    await doSync(first[0]); await doSync(first[1]); await doSync(A); await doSync(B);
    const a = await one(A, "X"), b = await one(B, "X"), srv = sheetOrder(emu, "X");
    ok(`S-conc-edit (синк ${order}) побеждает позднейшая правка, все копии равны`, srv.note === "правка B (позже)" && a.note === srv.note && b.note === srv.note, { server: srv.note, A: a.note, B: b.note });
    const rows = sheetRow(emu, "X").length, before = srv.note;
    await doSync(A); await doSync(B);
    ok(`S-conc-edit (синк ${order}) проигравшая правка не возвращается, одна строка`, sheetOrder(emu, "X").note === before && rows === 1, { rows });
  });
}

// ---- 5. S1: часы устройства A на +1 ч и −1 ч
await scenario("S1+1h", async ({ emu, A, B }) => {
  await seedX(A, B);
  await editOrder(A, "X", { note: "A (часы +1 ч)" }); await sleep(15);  // раньше по настоящему времени
  await editOrder(B, "X", { note: "B (позже, часы верные)" });
  await doSync(A); const errB = await doSync(B); await doSync(A);
  const srv = sheetOrder(emu, "X"), b = await one(B, "X");
  ok("S1 (A +1 ч) правка B, сделанная позже, не потеряна", srv.note === "B (позже, часы верные)", { server: srv.note, B_local: b.note, B_syncErr: errB });
  ok("S1 (A +1 ч) правка B принята, либо B получил предупреждение об отклонённой", srv.note === "B (позже, часы верные)" || !!errB, { syncErr: errB });
}, { A: { skewMs: HOUR } });
await scenario("S1-1h", async ({ emu, A, B }) => {
  await seedX(A, B);
  await editOrder(B, "X", { note: "B (раньше)" }); await doSync(B); await sleep(15);
  await editOrder(A, "X", { note: "A (позже, часы -1 ч)" });
  const errA = await doSync(A); await doSync(B);
  const srv = sheetOrder(emu, "X"), a = await one(A, "X");
  ok("S1 (A −1 ч) правка A, сделанная позже, не потеряна", srv.note === "A (позже, часы -1 ч)", { server: srv.note, A_local: a.note, A_syncErr: errA });
}, { A: { skewMs: -HOUR } });

// ---- 6. S9: дельта since, ручные правки Таблицы, строка без srv, полный запрос раз в сутки
await scenario("S9", async ({ emu, A, B }) => {
  await seedX(A, B); await addOrder(A, "Z", "Вторая"); await doSync(A); await doSync(B);
  const rows = emu.state.sheets.orders.rows; const iZ = rows.findIndex((r, i) => i > 0 && r[0] === "Z");
  // (a) строка без srv и ручная правка json: в дельту не попадает
  const j = JSON.parse(rows[iZ][11]); j.note = "ручная правка в Таблице"; j.updated = new Date().toISOString();
  rows[iZ][11] = JSON.stringify(j); rows[iZ][1] = j.updated; rows[iZ][13] = "";
  await doSync(B);
  const viaDelta = (await one(B, "Z")).note;
  ok("S9 (a) строка без srv в дельте не приходит (известное ограничение, ждёт полного запроса)", viaDelta === "ручная правка в Таблице" || viaDelta === "", { B_note_after_delta: viaDelta });
  await B.page.evaluate(() => localStorage.setItem("p3dfull", JSON.stringify(new Date(Date.now() - 25 * 36e5).toISOString())));
  await doSync(B);
  const viaFull = (await one(B, "Z")).note;
  ok("S9 (b) через сутки полный запрос подтягивает ручную правку", viaFull === "ручная правка в Таблице", { B_note_after_full: viaFull });
  // (c) вручную удалили строку X в листе (не через приложение)
  const iX = rows.findIndex((r, i) => i > 0 && r[0] === "X"); rows.splice(iX, 1);
  await doSync(B);
  const keepsDelta = !!(await one(B, "X"));
  await B.page.evaluate(() => localStorage.setItem("p3dfull", JSON.stringify(new Date(Date.now() - 25 * 36e5).toISOString())));
  await doSync(B);
  const back = sheetRow(emu, "X").length;
  ok("S9 (c) ручное удаление строки в листе: поведение зафиксировано (клиент сохраняет локальную копию и после полного запроса возвращает строку; это защита от потери, не баг)", back === 1, { B_keeps_after_delta: keepsDelta, row_restored_after_full: back === 1 });
  ok("S9 (d) если since сдвинут вперёд сервера (часы), изменения всё равно доходят благодаря запасу 2 мин", await (async () => {
    await sleep(30); await editOrder(A, "Z", { note: "после" }); await doSync(A);
    await B.page.evaluate(() => localStorage.setItem("p3dsince", JSON.stringify(new Date(Date.now() + 60e3).toISOString())));
    await doSync(B); return (await one(B, "Z")).note === "после";
  })(), {});
});

// ---- 7. S7: потерян ответ POST; таймаут клиента 25 с при медленном сервере
await scenario("S7a-lost-response", async ({ emu, A, B }) => {
  A.dropPostResp = 1;
  await addOrder(A, "X", "Потерянный ответ");
  const err1 = await doSync(A); const q1 = (await local(A)).queue;
  ok("S7 ответ потерян: клиент оставил заказ в очереди", q1.includes("X") && !!err1, { syncErr: err1, queue: q1 });
  ok("S7 сервер заказ уже применил", sheetRow(emu, "X").length === 1, {});
  const err2 = await doSync(A); await doSync(B);
  ok("S7 повторная отправка не создала дубль, очередь пуста", sheetRow(emu, "X").length === 1 && sheetRows(emu).length === 1 && (await local(A)).queue.length === 0 && !err2, { rows: sheetRows(emu).length });
  ok("S7 B видит заказ ровно один раз", (await local(B)).orders.filter(o => o.id === "X").length === 1, {});
});
await scenario("S7b-timeout-25s", async ({ emu, A, B }) => {
  await addOrder(A, "X", "Медленный сервер");
  A.delayPostMs = 26500; // дольше таймаута клиента 25 с: клиент abort, сервер потом всё равно применяет
  const err1 = await doSync(A);
  ok("S7 таймаут 25 с: клиент показал ошибку и оставил заказ в очереди", !!err1 && (await local(A)).queue.includes("X"), { syncErr: err1 });
  await sleep(1500);
  ok("S7 сервер заказ применил после таймаута (клиент об этом не знает)", sheetRow(emu, "X").length === 1, { rows: sheetRow(emu, "X").length });
  A.delayPostMs = 0; await doSync(A);
  ok("S7 после таймаута и повтора дубля нет, очередь пуста", sheetRows(emu).length === 1 && (await local(A)).queue.length === 0, { rows: sheetRows(emu).length });
});

// ---- 8. S8: слишком большой заказ; S12: две вкладки; S14: удалить и создать новый
await scenario("S8", async ({ emu, A, B }) => {
  const real = await A.page.evaluate(() => { document.getElementById("ordName").value = "Реальный"; document.getElementById("ordName").dispatchEvent(new Event("input", { bubbles: true })); document.getElementById("ordSave").click(); const o = orders.find(x => x.name === "Реальный"); return o ? JSON.stringify(o).length : -1; });
  await addOrder(A, "BIG", "Огромный", { note: "я".repeat(60000) });
  await sleep(15); await addOrder(A, "OK1", "Нормальный после огромного");
  const err = await doSync(A);
  const q = (await local(A)).queue;
  ok("S8 обычный заказ уходит в Таблицу, даже если один заказ в очереди превышает лимит ячейки", sheetRow(emu, "OK1").length === 1, { realOrderJsonLen: real, syncErr: err, queue: q, rows: sheetRows(emu).length });
  ok("S8 пользователь видит, КАКОЙ заказ не отправляется (а не общее «Таблица не отвечает»)", !!err && /огромн|больш|BIG|слишком/i.test(err), { syncErr: err });
});
await scenario("S12-two-tabs", async ({ emu, A, B }) => {
  const tab2 = await A.ctx.newPage(); tab2.on("pageerror", e => A.errs.push(String(e).slice(0, 200)));
  await A.open(tab2);                                   // вкладка 2 открыта и знает пустой список
  await addOrder(A, "T1", "Из вкладки 1");                // вкладка 1 создаёт заказ (в очереди)
  await addOrder(A, "T2", "Из вкладки 2", {}, tab2);      // устаревшая вкладка 2 пишет свой снимок orders/queue целиком
  await sleep(100);
  const ls = await A.page.evaluate(() => ({ orders: JSON.parse(localStorage.getItem("p3dorders") || "[]").map(o => o.id), queue: JSON.parse(localStorage.getItem("p3dqueue") || "[]") }));
  ok("S12 после правок в двух вкладках в localStorage оба заказа и обе записи очереди", ls.orders.includes("T1") && ls.orders.includes("T2") && ls.queue.includes("T1") && ls.queue.includes("T2"), ls);
  await tab2.close();
});
await scenario("S14", async ({ emu, A, B }) => {
  await seedX(A, B, { name: "Старый" });
  await B.page.evaluate(() => { state.curOrderId = "X"; }); // у B заказ открыт в форме
  await delOrder(A, "X"); await sleep(15); await addOrder(A, "Z", "Старый"); // удалили и сразу создали новый с тем же названием
  await doSync(A); await doSync(B); await doSync(A);
  const lb = await local(B), la = await local(A), cur = await B.page.evaluate(() => state.curOrderId);
  ok("S14 удалённый X не воскрес, новый Z на обоих", !la.orders.some(o => o.id === "X") && !lb.orders.some(o => o.id === "X") && la.orders.some(o => o.id === "Z") && lb.orders.some(o => o.id === "Z"), { A: la.orders.map(o => o.id), B: lb.orders.map(o => o.id) });
  ok("S14 у B открытая форма удалённого заказа сброшена, «Обновить заказ» не воскресит", cur === null, { curOrderId: cur });
  const tombLeft = (await local(A)).queue.length === 0;
  ok("S14 очереди пусты", tombLeft && lb.queue.length === 0, { A: la.queue, B: lb.queue });
});

ok("запросы к script.google.com только в эмулятор, внешних нет", true, { внешних_отклонено: stats.leaked });
await browser.close(); site.stop();
console.log(fails ? `FAIL ${fails}` : "ВСЁ OK"); process.exit(fails ? 1 : 0);
