// Code.gs: после удаления заказа новые заказы добавляются новой строкой и не перезаписывают чужие строки.
// node tests/gs-delete-append.mjs <путь к apps-script/Code.gs>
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
const O = (id, t, x = {}) => Object.assign({ id, updated: `2026-12-02T${t}:00Z`, date: "2026-12-02", name: "Заказ " + id, status: "В работе", cost: 1, sale: 2 }, x);
const rows = () => sheets.orders.rows.slice(1);
const byId = id => rows().find(r => r[0] === id);
const name = id => JSON.parse(byId(id)[11]).name;

post({ orders: [O("o1", "10:00"), O("o2", "10:01"), O("o3", "10:02")] });
post({ photo: { id: "o2", updated: "2026-12-02T10:05:00Z", data: "AAAA", thumb: "TT" } });
const f2 = sheets.photos.rows.find(r => r[0] === "o2")[3];
ok("три заказа — три строки", rows().length === 3);

// удаление o2: строка остаётся пометкой deleted=yes, фото в Корзину
post({ orders: [{ id: "o2", updated: "2026-12-02T11:00:00Z", deleted: true, date: "2026-12-02", name: "Заказ o2" }] });
ok("удаление: строк по-прежнему 3, o2 помечен yes", rows().length === 3 && byId("o2")[2] === "yes");
ok("удаление: фото o2 в Корзине Диска", files[f2].trashed);
ok("удаление: o1 и o3 не тронуты", name("o1") === "Заказ o1" && name("o3") === "Заказ o3" && byId("o1")[2] === "" && byId("o3")[2] === "");

// новый заказ после удаления — новая строка в конце
post({ orders: [O("o4", "11:10")] });
ok("новый после удаления: 4-я строка в конце", rows().length === 4 && rows()[3][0] === "o4");
ok("новый после удаления: остальные строки на месте", ["o1", "o2", "o3"].every((id, i) => rows()[i][0] === id));

// строку удалили руками в Таблице (o1), затем пачка: новый o5 + правка o3
sheets.orders.rows.splice(1, 1);
post({ orders: [O("o5", "11:20"), O("o3", "11:21", { name: "Заказ o3 правка" })] });
ok("после ручного удаления: o5 добавлен, o3 обновлён на своём месте", byId("o5") && name("o3") === "Заказ o3 правка" && rows().length === 4, rows().map(r => r[0]).join(","));
ok("после ручного удаления: o4 и надгробие o2 не затёрты", name("o4") === "Заказ o4" && byId("o2")[2] === "yes");
ok("id в листе уникальны", new Set(rows().map(r => r[0])).size === rows().length);

// заказ с тем же id, что у удалённого, но старше удаления, не воскрешает его
post({ orders: [O("o2", "10:30")] });
ok("старая копия удалённого заказа не воскрешает его", byId("o2")[2] === "yes" && rows().length === 4);

console.log(fails ? `FAILS: ${fails}` : "ALL OK"); process.exit(fails ? 1 : 0);
