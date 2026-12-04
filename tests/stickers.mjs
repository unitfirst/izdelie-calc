// Наклейки с логотипом: окно из «Доставки», формы, текст, значок, цвет, скачивание PDF (лист A4) и PNG, настройки сохраняются.
// NODE_PATH=... node tests/stickers.mjs <корень сайта> [папка кадров]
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
if (OUT) fs.mkdirSync(OUT, { recursive: true });
for (const [w, theme] of [[1440, "light"], [390, "dark"]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, serviceWorkers: "block", colorScheme: theme, acceptDownloads: true });
  await ctx.addInitScript(() => { try { localStorage.setItem("p3dintro", "1"); localStorage.setItem("p3donb", JSON.stringify({ i: 0, max: 0, ck: {}, done: true, at: "" })); } catch (e) {} });
  await ctx.route("**/*", r => new URL(r.request().url()).hostname === "127.0.0.1" ? r.continue() : r.abort());
  const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(String(e).slice(0, 200)));
  await p.goto(URL0); await p.waitForTimeout(800);
  const W = w + " ";
  try {
    await p.evaluate(() => setTab("ship")); await p.waitForTimeout(300);
    ok(W + "кнопка «Дизайн наклейки» видна в «Доставке»", await p.isVisible("#stkOpen"));
    await p.click("#stkOpen"); await p.waitForTimeout(900);
    ok(W + "окно открылось, название из открытки", await p.evaluate(() => !document.getElementById("stkModal").hidden && document.getElementById("stkB").value === "Lucy makes"));
    const ink = await p.evaluate(() => { const c = document.getElementById("stkCanvas"), d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n / (d.length / 4); });
    ok(W + "предпросмотр нарисован", ink > .3, ink.toFixed(2));
    if (OUT) await p.screenshot({ path: `${OUT}/stk-${w}-round.png` });
    for (const sh of ["square", "rect"]) { await p.click(`[data-sshape="${sh}"]`); await p.waitForTimeout(400); if (OUT) await (await p.$("#stkCanvas")).screenshot({ path: `${OUT}/stk-${w}-${sh}.png` }); }
    await p.click('[data-sshape="round"]'); await p.waitForTimeout(200);
    await p.click('[data-sstyle="color"]'); await p.click('[data-scolor="' + (await p.evaluate(() => PRINT_SWATCHES[4][1])) + '"]'); await p.waitForTimeout(400);
    await p.click('[data-sline="Спасибо за заказ"]'); await p.fill("#stkQ", "клубок"); await p.waitForTimeout(300);
    const first = await p.$("#stkLogos [data-slogo]:not([data-slogo=''])"); if (first) await first.click(); await p.waitForTimeout(500);
    if (OUT) await (await p.$("#stkCanvas")).screenshot({ path: `${OUT}/stk-${w}-color.png` });
    await p.setInputFiles("#stkFile", { name: "logo.png", mimeType: "image/png", buffer: Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAAFklEQVR4nGP4z8DwHwyBBAMDAxMDAwAs9AP9y7YTqgAAAABJRU5ErkJggg==", "base64") });
    await p.waitForTimeout(800);
    const own = await p.evaluate(() => ({ logo: stk.logo, saved: !!localStorage.getItem("p3dstklogo"), btn: !!document.querySelector('[data-slogo="own"].on') }));
    ok(W + "свой логотип загружается и выбирается", own.logo === "own" && own.saved && own.btn, JSON.stringify(own));
    if (OUT) await (await p.$("#stkCanvas")).screenshot({ path: OUT + "/stk-" + w + "-own.png" });
    const info = await p.textContent("#stkInfo");
    ok(W + "на листе A4 считается количество", /поместится \d+ шт/.test(info), info);
    const [dl] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click("#stkPdf")]);
    const fp = await dl.path(), buf = fs.readFileSync(fp);
    ok(W + "PDF скачан, лист A4", buf.slice(0, 5).toString() === "%PDF-" && /MediaBox \[0 0 595\.2\d 841\.8\d\]/.test(buf.toString("latin1")) && buf.length > 100000, dl.suggestedFilename() + " " + buf.length);
    if (OUT) fs.copyFileSync(fp, `${OUT}/stk-${w}.pdf`);
    const [dl2] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click("#stkPng")]);
    const b2 = fs.readFileSync(await dl2.path());
    const mm = await p.evaluate(() => stk.size); ok(W + "PNG скачан, 24 точки на мм", b2.slice(1, 4).toString() === "PNG" && b2.readUInt32BE(16) === mm * 24, dl2.suggestedFilename() + " " + b2.readUInt32BE(16));
    if (OUT) fs.writeFileSync(`${OUT}/stk-${w}-one.png`, b2);
    await p.reload(); await p.waitForTimeout(800);
    const st = await p.evaluate(() => state.stk && { s: state.stk.style, l: state.stk.line2, sync: SET_KEYS.includes("stk") });
    ok(W + "настройки наклейки сохраняются и синхронизируются", st && st.s === "color" && st.l === "Спасибо за заказ" && st.sync, JSON.stringify(st));
    const sx = await p.evaluate(async () => { setTab("ship"); document.getElementById("stkOpen").click(); await new Promise(r => setTimeout(r, 500)); const m = document.querySelector("#stkModal .mbox"); return m.scrollWidth - m.clientWidth; });
    ok(W + "окно без прокрутки вбок", sx <= 1, String(sx));
    ok(W + "ошибок JS нет", errs.length === 0, errs.join(" | "));
  } catch (e) { console.log("FAIL исключение", w, String(e).slice(0, 300)); fails++; }
  await ctx.close();
}
console.log(fails ? `ПРОВАЛОВ: ${fails}` : "ВСЁ ОК"); await b.close(); site.close(); process.exit(fails ? 1 : 0);
