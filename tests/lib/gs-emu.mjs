// Локальный эмулятор Google Apps Script для apps-script/Code.gs.
// Исполняет настоящий Code.gs в node:vm с поддельными SpreadsheetApp / DriveApp / ContentService /
// PropertiesService / LockService / CacheService / Utilities в памяти и отдаёт его по HTTP как /exec веб-приложения.
// Хранилище одно на все запросы: это и есть «облако», общее для всех устройств.
//
//   import { startEmu } from "./lib/gs-emu.mjs";
//   const emu = await startEmu({ users: [["Люда", "abc", ""]] });   // [name, key, active]
//   emu.url            // http://127.0.0.1:PORT/exec
//   emu.state          // { sheets:{имя:{rows:[[...]]}}, files:{id:{trashed,bytes}}, props, log:[{method,query,body}] }
//   emu.call.get(q) / emu.call.post(body)   // напрямую, минуя HTTP (как doGet / doPost)
//   await emu.stop()
//
// Отличия от настоящего Apps Script описаны в отчёте фазы A (tests/lib/gs-emu.mjs, блок «Отличия» внизу).
import fs from "fs"; import vm from "vm"; import http from "http"; import path from "path"; import { fileURLToPath } from "url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const CODE_GS = path.resolve(HERE, "../../apps-script/Code.gs");
const CELL_MAX = 50000; // лимит ячейки Google Таблицы

export async function startEmu(opts = {}) {
  const src = fs.readFileSync(opts.code || CODE_GS, "utf8");
  const state = { sheets: {}, files: {}, props: {}, cache: {}, log: [] };
  let fid = 0;

  const checkCells = vals => vals.forEach(row => row.forEach(v => {
    if (typeof v === "string" && v.length > CELL_MAX) throw new Error("Exception: Your input contains more than the maximum of " + CELL_MAX + " characters in a single cell.");
  }));
  const mkSheet = name => {
    const rows = []; // rows[i][j], i от 0 (строка 1)
    state.sheets[name] = { rows };
    const sh = {
      getName: () => name,
      getLastRow: () => rows.length,
      appendRow: r => { checkCells([r]); rows.push(r.slice()); return sh; },
      setFrozenRows: () => {},
      getRange: (r, c, nr = 1, nc = 1) => ({
        getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (rows[r - 1 + i] || [])[c - 1 + j] ?? "")),
        getValue: () => (rows[r - 1] || [])[c - 1] ?? "",
        setValue: v => { checkCells([[v]]); (rows[r - 1] ||= [])[c - 1] = v; },
        setValues: vs => { checkCells(vs); vs.forEach((row, i) => row.forEach((v, j) => { (rows[r - 1 + i] ||= [])[c - 1 + j] = v; })); },
      }),
    };
    return sh;
  };
  const handles = {};
  const handleOf = name => handles[name] || (handles[name] = mkSheet(name));
  const ss = {
    getSheetByName: n => (state.sheets[n] ? handleOf(n) : null),
    insertSheet: n => { if (state.sheets[n]) throw new Error("Exception: A sheet with the name \"" + n + "\" already exists."); return handleOf(n); },
  };
  const folder = {
    getId: () => "FOLDER1",
    createFile: blob => { const id = "file" + (++fid); state.files[id] = { trashed: false, bytes: blob.bytes, name: blob.name }; return { getId: () => id }; },
  };
  const ctx = {
    SpreadsheetApp: { getActiveSpreadsheet: () => ss },
    DriveApp: {
      getFileById: id => {
        const f = state.files[id];
        if (!f) throw new Error("Exception: No item with the given ID could be found.");
        return { setTrashed: t => { f.trashed = !!t; }, getBlob: () => ({ getBytes: () => f.bytes }) };
      },
      getFolderById: id => { if (id !== "FOLDER1") throw new Error("Exception: No item with the given ID could be found."); return folder; },
      createFolder: () => folder,
      getFoldersByName: () => ({ hasNext: () => false }),
    },
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => (k in state.props ? state.props[k] : null), setProperty: (k, v) => { state.props[k] = String(v); } }) },
    LockService: { getScriptLock: () => ({ waitLock: () => {}, releaseLock: () => {} }) }, // запросы идут по одному (см. очередь ниже)
    CacheService: { getScriptCache: () => ({ get: k => (k in state.cache ? state.cache[k] : null), put: (k, v) => { state.cache[k] = String(v); } }) },
    ContentService: {
      MimeType: { JSON: "application/json" },
      createTextOutput: t => { const o = { content: String(t), mime: "text/plain", setMimeType(m) { o.mime = m; return o; }, getContent: () => o.content }; return o; },
    },
    Utilities: {
      newBlob: (bytes, type, name) => ({ bytes, type, name }),
      base64Decode: s => Array.from(Buffer.from(String(s), "base64")),
      base64Encode: b => Buffer.from(b).toString("base64"),
    },
    Session: { getActiveUser: () => ({ getEmail: () => "" }) },
    console,
  };
  vm.createContext(ctx); vm.runInContext(src, ctx, { filename: "Code.gs" });

  const users = handleOf("users"); users.appendRow(["name", "key", "active"]);
  (opts.users || []).forEach(u => users.appendRow(u));

  // Вызовы к скрипту. Результат doGet/doPost → {status, mime, body}
  const wrap = out => ({ status: 200, mime: out.mime, body: out.content });
  const call = {
    get: q => { const o = ctx.doGet({ parameter: q }); return JSON.parse(o.content); },
    post: b => { const o = ctx.doPost({ postData: { contents: JSON.stringify(b) } }); return JSON.parse(o.content); },
  };

  // Настоящий скрипт исполняется параллельно, но doPost берёт LockService: пишущие запросы идут по очереди.
  // Здесь все запросы синхронны внутри vm, значит порядок = порядок прихода.
  const server = http.createServer((req, res) => {
    const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "GET,POST,OPTIONS" };
    if (req.method === "OPTIONS") { res.writeHead(204, cors); return res.end(); }
    const u = new URL(req.url, "http://x");
    if (u.pathname !== "/exec") { res.writeHead(404, cors); return res.end("not found"); }
    let data = "";
    req.on("data", c => (data += c));
    req.on("end", () => {
      let out;
      const entry = { method: req.method, query: u.search, body: data };
      state.log.push(entry);
      try {
        if (req.method === "POST") out = wrap(ctx.doPost({ postData: { contents: data } }));
        else out = wrap(ctx.doGet({ parameter: Object.fromEntries(u.searchParams) }));
      } catch (err) {
        out = { status: 500, mime: "text/html", body: "<html>Exception: " + String(err) + "</html>" };
      }
      entry.status = out.status;
      const send = () => { res.writeHead(out.status, Object.assign({ "content-type": out.mime + "; charset=utf-8" }, cors)); res.end(out.body); };
      if (emu.delay) setTimeout(send, emu.delay); else send();
    });
  });
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  const emu = {
    url: "http://127.0.0.1:" + server.address().port + "/exec",
    state, call, delay: 0,
    stop: () => new Promise(r => { server.closeAllConnections?.(); server.close(() => r()); }),
  };
  return emu;
}

/* Отличия от настоящего Apps Script:
 * - POST отвечает сразу 200, без редиректа 302 на script.googleusercontent.com; CORS: access-control-allow-origin: *.
 * - Лист хранит значения как есть. Настоящая Таблица может превращать строки в даты/числа (setValues), здесь типы не меняются.
 * - Из лимитов моделируется только ячейка 50 000 символов. Квот на запросы, время (6 мин) и размер ответа нет.
 * - LockService не блокирует: запросы синхронны в одном процессе, поэтому гонок «двух одновременных doPost» нет.
 * - Задержки холодного старта нет; её можно добавить через emu.delay (мс).
 * - CacheService без TTL (лимит идей 5 за 10 мин сработает, но не «разжимается»).
 * - Автор запроса и ограничения доступа веб-приложения не моделируются: единственная защита — ключ из листа users.
 */
