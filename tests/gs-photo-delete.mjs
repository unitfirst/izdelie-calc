// Code.gs на поддельной Таблице и Диске: удаление заказа убирает его фото с Диска.
// node tests/gs-photo-delete.mjs <путь к apps-script/Code.gs>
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

// заказ и его фото
post({ orders: [{ id: "o1", updated: "2026-12-02T10:00:00Z", date: "2026-12-02", name: "Зайка", cost: 1, sale: 2 }] });
post({ orders: [{ id: "o2", updated: "2026-12-02T10:00:00Z", date: "2026-12-02", name: "Ваза", cost: 1, sale: 2 }] });
ok("фото o1 сохранено", post({ photo: { id: "o1", updated: "2026-12-02T10:01:00Z", data: "AAAA", thumb: "TT" } }).photo);
post({ photo: { id: "o2", updated: "2026-12-02T10:01:00Z", data: "BBBB", thumb: "TT" } });
const f1 = sheets.photos.rows.find(r => r[0] === "o1")[3];
ok("файл o1 на Диске", f1 && !files[f1].trashed, f1);

// удаляем заказ o1 (только надгробие заказа, без отдельной команды на фото)
post({ orders: [{ id: "o1", updated: "2026-12-02T11:00:00Z", deleted: true, date: "2026-12-02", name: "Зайка" }] });
ok("файл o1 в Корзине Диска", files[f1].trashed);
const r1 = sheets.photos.rows.find(r => r[0] === "o1");
ok("строка фото o1 помечена удалённой (id файла остаётся, чтобы вернуть фото, если заказ вернут)", r1[2] === "yes", JSON.stringify(r1));
const f2 = sheets.photos.rows.find(r => r[0] === "o2")[3];
ok("фото o2 не тронуто", !files[f2].trashed);

// клиент следом присылает удаление фото — сервер отвечает без ошибок, повторного удаления нет
const resp = post({ photo: { id: "o1", updated: "2026-12-02T11:00:01Z", deleted: true } });
ok("повторное удаление фото без ошибок", resp.ok && resp.photo);
ok("строк фото по-прежнему 2", sheets.photos.rows.length === 3);

// удалённый заказ без фото не плодит строки в photos
post({ orders: [{ id: "o3", updated: "2026-12-02T12:00:00Z", deleted: true, date: "2026-12-02" }] });
ok("заказ без фото: в photos ничего не добавлено", sheets.photos.rows.length === 3);

// старое надгробие (раньше фото) не применяется к заказу и не трогает фото
post({ orders: [{ id: "o2", updated: "2026-12-01T00:00:00Z", deleted: true }] });
ok("старое надгробие не удаляет фото o2", !files[f2].trashed);

console.log(fails ? `FAILS: ${fails}` : "ALL OK"); process.exit(fails ? 1 : 0);
