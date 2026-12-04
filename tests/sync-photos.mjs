// Фаза F волны 2: синхронизация ФОТО заказов между двумя устройствами через эмулятор Apps Script (настоящий Code.gs).
// node tests/sync-photos.mjs <корень сайта>
// Ожидание в каждом OK/FAIL = правильное поведение для пользователя; известные баги дают FAIL.
import fs from "fs"; import path from "path";
import { startEmu } from "./lib/gs-emu.mjs";
import * as H from "./lib/sync-helpers-F.mjs";
const { chromium } = await H.loadPW();
const ROOT = path.resolve(process.argv[2] || ".");
const { site, url: SITE } = await H.startSite(ROOT);
const JPG_B64 = fs.readFileSync(path.join(ROOT, "tests/photo-test.jpg")).toString("base64");

let fails = 0, scen = 0;
const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x ? "— " + x : ""); };
const KEY = "photo-key";
const browser = await chromium.launch({ channel: "chrome", headless: true });

// Сценарий: свой эмулятор и два устройства, подключённых по #k=
async function scenario(title, fn, { devices = 2, emuOpts = {} } = {}) {
  scen++; console.log("\n## " + title);
  const emu = await startEmu(Object.assign({ users: [["Люда", KEY, ""]] }, emuOpts));
  const ds = [];
  try {
    for (let i = 0; i < devices; i++) { const d = await H.device(browser, emu, "устройство " + "ABC"[i]); ds.push(d); await H.connect(d, SITE, KEY); }
    await fn(emu, ...ds);
    const errs = ds.flatMap(d => d.errs); if (errs.length) console.log("    (ошибки JS на странице: " + errs.join(" | ") + ")");
  } catch (e) { fails++; console.log("FAIL исключение в сценарии:", e && e.message); }
  for (const d of ds) await d.ctx.close().catch(() => {});
  await emu.stop();
}
const seedPhoto = (emu, id, updated, thumbLen = 3000) => emu.call.post({ k: KEY, photo: { id, updated, data: JPG_B64, thumb: JPG_B64.slice(0, thumbLen) } });
const sig = async (d, id) => (await H.photoSig(d, id)) || "нет";

// ---------- S40: загрузка на A, показ на B ----------
await scenario("S40 · фото с A доходит до B (миниатюра и полный файл)", async (emu, A, B) => {
  const id = await H.newOrder(A, "Зайка с фото");
  await H.setPhoto(A, id, "#c33");
  await H.doSync(A);
  const row = H.phRow(emu, id);
  ok("S40.1 строка photos и файл на Диске есть", !!row && !!row[3] && H.liveFiles(emu).length === 1, row ? "fileId=" + row[3] + ", миниатюра " + String(row[4]).length + " симв." : "строки нет");
  ok("S40.2 очередь фото на A пуста", await A.page.evaluate(() => phQ.size) === 0);
  await H.doSync(B);
  ok("S40.3 B видит заказ", await H.hasOrder(B, id));
  const sa = await sig(A, id), sb = await sig(B, id);
  ok("S40.4 полный файл на B совпал с A", sa === sb && sa !== "нет", sa + " / " + sb);
  ok("S40.5 миниатюра на B есть", !!(await H.thumbOf(B, id)));
});

await scenario("S40б · первый вход на новом устройстве при 20 фото: сколько держится экран «Загружаю»", async (emu, A) => {
  for (let i = 0; i < 20; i++) seedPhoto(emu, "ord" + i, "2026-12-01T10:00:" + String(10 + i) + ".000Z");
  emu.delay = 150; // холодный Apps Script отвечает не мгновенно
  const C = await H.device(browser, emu, "новое устройство");
  const t0 = Date.now();
  await C.page.goto(SITE + "#k=" + KEY);
  await C.page.waitForFunction(() => !document.getElementById("bootCover") || document.getElementById("bootCover").hidden, null, { timeout: 60000 });
  const cover = Date.now() - t0;
  const bt = await C.page.evaluate(() => window.__boot);
  await C.page.waitForFunction(() => !syncing && !phBusy, null, { timeout: 60000 });   // фото докачиваются в фоне после экрана загрузки
  const have = await C.page.evaluate(() => [...Array(20).keys()].filter(i => photoLoad("ord" + i)).length);
  ok("S40б.1 все 20 фото в итоге на новом устройстве", have === 20, have + " из 20");
  ok("S40б.2 экран первого входа не ждёт скачивания фото (должен закрыться быстрее ~1,5 с при задержке 150 мс на запрос)", cover < 1500, "закрылся через " + cover + " мс; показ/скрытие по MutationObserver: " + JSON.stringify(bt) + "; запросов photo=: " + emu.state.log.filter(l => /[?&]photo=/.test(l.query)).length);
  await C.ctx.close();
}, { devices: 1 });

// ---------- S41: замена ----------
await scenario("S41 · замена фото: A и B заменили почти одновременно (B позже)", async (emu, A, B) => {
  const id = await H.newOrder(A, "Замена");
  await H.setPhoto(A, id, "#888"); await H.doSync(A); await H.doSync(B);
  await H.pause(A); await H.pause(B);
  await H.setPhoto(A, id, "#e22"); await H.sleep(30); await H.setPhoto(B, id, "#22e");
  const sB = await sig(B, id);
  await H.resume(A); await H.resume(B);
  await H.doSync(A); await H.doSync(B); await H.doSync(A); await H.doSync(B);
  const a = await sig(A, id), b = await sig(B, id);
  ok("S41.1 оба устройства сошлись на одном фото", a === b, a + " / " + b);
  ok("S41.2 победило позднее (фото B)", b === sB, "ожидали " + sB + ", у B " + b + ", у A " + a);
  const live = H.liveFiles(emu).length;
  ok("S41.3 на Диске одно живое фото заказа, остальные в Корзине", live === 1, "живых " + live + ", всего создано " + H.filesCount(emu));
  ok("S41.4 повторной заливки одного и того же фото нет (всего файлов ≤ 3: исходное, A, B)", H.filesCount(emu) <= 3, "создано файлов: " + H.filesCount(emu));
});
await scenario("S41б · замена: раньше пришло позднее фото B, потом ранее фото A", async (emu, A, B) => {
  const id = await H.newOrder(A, "Замена-2");
  await H.setPhoto(A, id, "#888"); await H.doSync(A); await H.doSync(B);
  await H.pause(A); await H.pause(B);
  await H.setPhoto(A, id, "#e22"); await H.sleep(30); await H.setPhoto(B, id, "#22e");
  const sB = await sig(B, id);
  await H.resume(B); await H.doSync(B); // сначала B (позднее)
  await H.resume(A); await H.doSync(A); await H.doSync(B);
  const a = await sig(A, id), b = await sig(B, id);
  ok("S41б.1 A получил фото B (позднее), своё перезаписал", a === sB && b === sB, "A " + a + ", B " + b + ", ждём " + sB);
  const total = H.filesCount(emu);
  ok("S41б.2 лишних загрузок на Диск нет (A после скачивания не должен слать то же фото снова)", total <= 3, "создано файлов " + total + ", живых " + H.liveFiles(emu).length);
  ok("S41б.3 одно живое фото", H.liveFiles(emu).length === 1, "живых " + H.liveFiles(emu).length);
});

// ---------- S4 / S43: удаление заказа на A, правка на B позже ----------
await scenario("S4/S43 · A удалил заказ с фото, B позже правил его", async (emu, A, B) => {
  const id = await H.newOrder(A, "Удалим и воскресим");
  await H.setPhoto(A, id, "#2a2"); await H.doSync(A); await H.doSync(B);
  const before = await sig(B, id);
  await H.pause(B);
  await H.delOrder(A, id); await H.doSync(A);
  ok("S4.1 сервер пометил фото удалённым, файл в Корзине", (H.phRow(emu, id) || [])[2] === "yes" && H.liveFiles(emu).length === 0);
  await H.sleep(30); await H.editOrder(B, id, "правка после удаления"); await H.resume(B);
  await H.doSync(B); await H.doSync(A); await H.doSync(B);
  const aliveA = await H.hasOrder(A, id), aliveB = await H.hasOrder(B, id);
  ok("S4.2 устройства согласны: заказ жив на обоих или удалён на обоих", aliveA === aliveB, "A: " + aliveA + ", B: " + aliveB);
  const pa = await sig(A, id), pb = await sig(B, id);
  console.log("    факт: заказ жив A/B = " + aliveA + "/" + aliveB + "; фото A/B = " + pa + " / " + pb + " (было на B " + before + "); строка photos: " + JSON.stringify((H.phRow(emu, id) || []).slice(0, 4)));
  ok("S4.3 воскресший заказ не теряет фото (жив ⇒ фото на обоих)", !(aliveA && aliveB) || (pa !== "нет" && pb !== "нет"), "фото A " + pa + ", фото B " + pb);
});

// ---------- S44: фото офлайн на A, пока B удалил заказ ----------
await scenario("S44 · A добавил фото офлайн, B удалил заказ", async (emu, A, B) => {
  const id = await H.newOrder(A, "Фото-офлайн");
  await H.doSync(A); await H.doSync(B);
  await H.pause(A);
  await H.delOrder(B, id); await H.doSync(B);
  await H.sleep(30); await H.setPhoto(A, id, "#a2a");
  await H.resume(A); await H.doSync(A); await H.doSync(A);
  const live = H.liveFiles(emu).length, order = await H.hasOrder(A, id);
  ok("S44.1 заказ на A исчез (удаление B применено)", !order);
  ok("S44.2 на Диске не осталось живого файла для удалённого заказа", live === 0, "живых файлов " + live + ", строка photos " + JSON.stringify((H.phRow(emu, id) || []).slice(0, 4)));
  ok("S44.3 на A фото удалённого заказа не висит в хранилище", (await sig(A, id)) === "нет", await sig(A, id));
});

// ---------- S45: часы устройств ----------
await scenario("S45 · часы B спешат на 1 час: A заменил фото позже по реальному времени", async (emu, A, B) => {
  const id = await H.newOrder(A, "Часы+");
  await H.setPhoto(A, id, "#888"); await H.doSync(A); await H.doSync(B);
  await H.setClock(B, 3600e3); await H.doSync(B); await H.pause(A); await H.pause(B);   // часы сбиты постоянно: поправку устройство узнаёт при синке
  await H.setPhoto(B, id, "#22e"); await H.sleep(1100); await H.setPhoto(A, id, "#e22");
  const sA = await sig(A, id);
  await H.resume(A); await H.resume(B); await H.doSync(B); await H.doSync(A); await H.doSync(B); await H.doSync(A);
  const a = await sig(A, id), b = await sig(B, id);
  ok("S45.1 сошлись", a === b, a + " / " + b);
  ok("S45.2 побеждает реально более позднее фото A (часы B уехали вперёд)", b === sA && a === sA, "A " + a + ", B " + b + ", фото A было " + sA);
});
await scenario("S45б · часы B отстают на 1 час: новое фото B молча пропадает?", async (emu, A, B) => {
  const id = await H.newOrder(A, "Часы-");
  await H.setPhoto(A, id, "#888"); await H.doSync(A); await H.doSync(B);
  await H.setClock(B, -3600e3); await H.doSync(B); await H.pause(B);
  await H.sleep(30); await H.setPhoto(B, id, "#22e"); const sB = await sig(B, id);
  await H.resume(B); await H.doSync(B); await H.doSync(A); await H.doSync(B);
  const a = await sig(A, id), b = await sig(B, id);
  ok("S45б.1 свежее фото B не потеряно и дошло до A", a === sB && b === sB, "фото B было " + sB + ", теперь A " + a + ", B " + b);
});

// ---------- S47: Диск не отдаёт файл ----------
await scenario("S47 · файл фото пропал на Диске (no_file): что видит пользователь, не блокирует ли остальные фото", async (emu, A, B) => {
  const o1 = await H.newOrder(A, "p1"), o2 = await H.newOrder(A, "p2"), o3 = await H.newOrder(A, "p3");
  await H.setPhoto(A, o1, "#c33"); await H.setPhoto(A, o2, "#3c3"); await H.setPhoto(A, o3, "#33c");
  await H.doSync(A);
  const f1 = H.phRow(emu, o1)[3]; delete emu.state.files[f1]; // сбой Диска для первого фото
  await H.doSync(B);
  const s2 = await sig(B, o2), s3 = await sig(B, o3);
  ok("S47.1 одно битое фото не блокирует остальные (p2 и p3 дошли до B)", s2 !== "нет" && s3 !== "нет", "p2 " + s2 + ", p3 " + s3);
  const line = await B.page.evaluate(() => document.getElementById("syncTxt").textContent);
  ok("S47.2 пользователь видит, что одно фото не загрузилось", /фото/i.test(line), "строка состояния: «" + line + "»");
  await H.doSync(B);
  ok("S47.3 повторные синки не шлют бесконечные запросы за битым файлом (≤ 3 запросов photo= на p1 после двух синков)", emu.state.log.filter(l => l.query.includes("photo=" + encodeURIComponent(o1))).length <= 3, "запросов за p1: " + emu.state.log.filter(l => l.query.includes("photo=" + encodeURIComponent(o1))).length);
});

// ---------- S42: удаление заказа без фото ----------
await scenario("S42 · удаление заказа без фото не оставляет мусорных строк в photos", async (emu, A, B) => {
  const id = await H.newOrder(A, "Без фото");
  await H.doSync(A); await H.doSync(B);
  await H.delOrder(A, id); await H.doSync(A); await H.doSync(B);
  const rows = H.phRows(emu);
  ok("S42.1 лист photos пуст (у заказа не было фото)", rows.length === 0, "строк: " + rows.length + " " + JSON.stringify(rows.map(r => r.slice(0, 4))));
  ok("S42.2 заказ удалён на обоих", !(await H.hasOrder(A, id)) && !(await H.hasOrder(B, id)));
});

// ---------- S46: нехватка места в localStorage ----------
await scenario("S46 · localStorage B почти полон: скачивание фото не должно тихо «терять» фото", async (emu, A, B) => {
  const id = "q-order-1";
  seedPhoto(emu, id, "2026-12-01T10:00:00.000Z", 30000); // миниатюра ~30 КБ
  await B.page.evaluate(() => {
    const sizes = [100000, 10000, 1000]; let n = 0;
    for (const s of sizes) { for (;;) { try { localStorage.setItem("zz_fill" + (n++), "x".repeat(s)); } catch (e) { break; } } }
    for (let i = n - 1, rem = 0; i >= 0 && rem < 2; i--) { const v = localStorage.getItem("zz_fill" + i); if (v && v.length === 10000) { localStorage.removeItem("zz_fill" + i); rem++; } }
  });
  await B.page.evaluate(() => { window.__toasts = []; const t = window.toast; window.toast = (...a) => { window.__toasts.push(String(a[0])); return t && t(...a); }; });
  await H.doSync(B);
  const toasts = await B.page.evaluate(() => window.__toasts), line46 = await B.page.evaluate(() => document.getElementById("syncTxt").textContent);
  const st = await B.page.evaluate(id => ({ stamp: phStamps[id] || null, thumb: !!photoThumb(id), full: !!photoLoad(id) }), id);
  ok("S46.1 фото сохранено, либо пользователь предупреждён (тост или строка состояния)", (st.thumb && st.full) || toasts.some(t => /мест|фото/i.test(t)) || /мест|фото/i.test(line46), JSON.stringify(st) + "; тосты: " + JSON.stringify(toasts) + "; строка: «" + line46 + "»");
  await B.page.evaluate(() => { Object.keys(localStorage).filter(k => k.startsWith("zz_fill")).forEach(k => localStorage.removeItem(k)); });
  await H.doSync(B);
  ok("S46.2 когда место освободили, следующий синк докачал фото", await B.page.evaluate(id => !!photoLoad(id), id), "после очистки фото " + (await sig(B, id)));
});

// ---------- S48: выход с неотправленным фото ----------
await scenario("S48 · выход на устройстве с неотправленным фото", async (emu, A, B) => {
  const id = await H.newOrder(A, "Выход");
  await H.doSync(A);
  await H.pause(A);
  await H.setPhoto(A, id, "#e2a");
  const pend = await A.page.evaluate(() => ({ photos: phQ.size, orders: queue.size }));
  let msg = null; A.page.once("dialog", d => { msg = d.message(); d.accept(); });
  await A.page.evaluate(() => document.getElementById("syncOutBtn").click());
  await A.page.waitForLoadState("load"); await H.sleep(500);
  console.log("    факт: перед выходом не отправлено фото " + pend.photos + ", заказов " + pend.orders + "; текст предупреждения: «" + msg + "»");
  ok("S48.1 перед выходом пользователя предупредили о неотправленном фото", !!msg && /фото/i.test(msg), "«" + msg + "»");
  const left = await A.page.evaluate(() => ({ phq: localStorage.getItem("p3dphq"), thumbs: !!localStorage.getItem("p3dthumbs") }));
  ok("S48.2 после выхода не остаётся хвостов чужой очереди фото в localStorage (p3dphq)", !left.phq || left.phq === "[]", JSON.stringify(left));
  ok("S48.3 фото при этом не потеряно молча: оно на сервере (иначе предупреждение обязательно)", !!H.phRow(emu, id) || !!(msg && /фото/i.test(msg)), "на сервере: " + !!H.phRow(emu, id));
});

console.log("\nсценариев: " + scen + "; внешних запросов вне эмулятора отклонено: " + H.stats.leaked);
await browser.close(); site.close();
console.log(fails ? `FAIL ${fails}` : "ВСЁ OK"); process.exit(fails ? 1 : 0);
