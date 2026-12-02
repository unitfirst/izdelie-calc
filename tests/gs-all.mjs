// Code.gs: один запрос ?all=1 и дельта по since (время записи сервера, запас 2 мин).
// node tests/gs-all.mjs <путь к apps-script/Code.gs>
import fs from "fs"; import vm from "vm";
const src = fs.readFileSync(process.argv[2] || "apps-script/Code.gs", "utf8");
let fails = 0; const ok = (n, v, x = "") => { if (!v) fails++; console.log(v ? "OK  " : "FAIL", n, x); };

// --- заглушки Google ---
const sheets = {};
const mkSheet = name => {
  const rows = [];
  const sh = {
    name, rows,
    getLastRow: () => rows.length,
    appendRow: r => rows.push(r.slice()),
    setFrozenRows: () => {},
    getRange: (r, c, nr = 1, nc = 1) => ({
      getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (rows[r - 1 + i] || [])[c - 1 + j] ?? "")),
      getValue: () => (rows[r - 1] || [])[c - 1] ?? "",
      setValue: v => { (rows[r - 1] ||= [])[c - 1] = v; },
      setValues: vs => vs.forEach((row, i) => row.forEach((v, j) => { (rows[r - 1 + i] ||= [])[c - 1 + j] = v; })),
    }),
  };
  return (sheets[name] = sh);
};
const ss = { getSheetByName: n => sheets[n] || null, insertSheet: n => mkSheet(n) };
const files = {}; let fid = 0;
const folder = { getId: () => "F", createFile: blob => { const id = "file" + (++fid); files[id] = { trashed: false, blob }; return { getId: () => id }; } };
const props = {};
const ctx = {
  SpreadsheetApp: { getActiveSpreadsheet: () => ss },
  DriveApp: {
    getFileById: id => { if (!files[id]) throw new Error("no file"); return { setTrashed: t => { files[id].trashed = t; }, getBlob: () => ({ getBytes: () => [] }) }; },
    getFolderById: () => folder, createFolder: () => folder, getFoldersByName: () => ({ hasNext: () => false }),
  },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] || null, setProperty: (k, v) => { props[k] = v; } }) },
  LockService: { getScriptLock: () => ({ waitLock: () => {}, releaseLock: () => {} }) },
  CacheService: { getScriptCache: () => ({ get: () => null, put: () => {} }) },
  ContentService: { MimeType: { JSON: "json" }, createTextOutput: t => ({ setMimeType: () => JSON.parse(t) }) },
  Utilities: { newBlob: (b, t, n) => ({ b, t, n }), base64Decode: s => s, base64Encode: s => s },
  Session: { getActiveUser: () => ({ getEmail: () => "" }) },
};
vm.createContext(ctx); vm.runInContext(src, ctx);
const users = mkSheet("users"); users.appendRow(["name", "key", "active"]); users.appendRow(["Люда", "abc", ""]);
const post = body => ctx.doPost({ postData: { contents: JSON.stringify(Object.assign({ k: "abc" }, body)) } });
const get = q => ctx.doGet({ parameter: Object.assign({ k: "abc" }, q) });

// старая таблица: заголовок без by/srv и строка без srv
const old = mkSheet("orders");
old.appendRow(["id", "updated", "deleted", "date", "name", "customer", "status", "cost", "sale", "profit", "note", "json"]);
old.appendRow(["o0", "2026-11-01T00:00:00Z", "", "", "Старый", "", "", 0, 0, 0, "", JSON.stringify({ id: "o0", updated: "2026-11-01T00:00:00Z", name: "Старый" })]);

let a = get({ all: "1" });
ok("all без since: полный ответ", a.ok && a.all && a.full && a.orders.length === 1 && a.user === "Люда", JSON.stringify(a).slice(0, 160));
ok("all: настройки и список фото в том же ответе", a.settings === null && Array.isArray(a.photos));
ok("заголовок дополнен by и srv", sheets.orders.rows[0][12] === "by" && sheets.orders.rows[0][13] === "srv", sheets.orders.rows[0].join(","));
const now1 = a.now;

post({ orders: [{ id: "o1", updated: "2026-12-02T10:00:00Z", name: "Зайка", cost: 1, sale: 2 }] });
post({ settings: { updated: "2026-12-02T10:00:00Z", json: '{"tariff":9.9}' } });
post({ photo: { id: "o1", updated: "2026-12-02T10:01:00Z", data: "AAAA", thumb: "TT" } });
ok("у записи есть srv", /^\d{4}-/.test(String(sheets.orders.rows.find(r => r[0] === "o1")[13])));

let d = get({ all: "1", since: now1 });
ok("дельта: только новый заказ, старый без srv не пришёл", !d.full && d.orders.length === 1 && d.orders[0].id === "o1", JSON.stringify(d.orders.map(o => o.id)));
ok("дельта: настройки и фото пришли", d.settings && d.settings.json === '{"tariff":9.9}' && d.photos.length === 1 && d.photos[0].id === "o1");

// запись, сделанная за минуту до since, приходит (запас 2 мин)
const r1 = sheets.orders.rows.find(r => r[0] === "o1");
r1[13] = new Date(Date.parse(d.now) - 60000).toISOString();
let d2 = get({ all: "1", since: d.now });
ok("запас 2 мин: запись минутой раньше since пришла", d2.orders.length === 1);
r1[13] = new Date(Date.parse(d.now) - 180000).toISOString();
let d3 = get({ all: "1", since: d.now });
ok("запись старше запаса не пришла", d3.orders.length === 0);

// удаление заказа приходит в дельте как надгробие
post({ orders: [{ id: "o1", updated: "2026-12-02T11:00:00Z", deleted: true }] });
let d4 = get({ all: "1", since: d3.now });
ok("надгробие в дельте", d4.orders.length === 1 && d4.orders[0].deleted === true);
ok("плохой since = полный ответ", get({ all: "1", since: "ерунда" }).full === true);
ok("без ключа: forbidden", ctx.doGet({ parameter: { all: "1" } }).error === "forbidden");
ok("старые запросы работают", get({}).orders.length === 2 && get({ set: "1" }).settings && get({ ph: "1" }).photos);

console.log(fails ? `FAILS: ${fails}` : "ALL OK"); process.exit(fails ? 1 : 0);
