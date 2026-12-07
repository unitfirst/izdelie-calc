/**
 * Калькулятор изделия: хранилище заказов в Google Таблице.
 * Развёртывание: Расширения → Apps Script → вставить этот файл → Развернуть → Веб-приложение
 * (выполнять от моего имени, доступ: у всех). Подробно: README.md в репозитории.
 *
 * Лист "orders": id | updated | deleted | date | name | customer | status | cost | sale | profit | note | json
 * Источник истины — колонка json (весь заказ). Остальные колонки только чтобы таблицу было читать глазами.
 * Колонка by — кто последним менял заказ (имя из листа users). Колонка srv — время записи по часам сервера:
 * по ней приложение забирает только изменения с прошлой синхронизации (запрос ?all=1&since=...).
 * Лист "suggest": id | date | name | text. Сюда приходят предложения из вкладки «Что улучшить». Сделал — удали строку:
 *   ?all=1 отдаёт калькулятору идеи пользователя, удалённая строка пропадает из его списка.
 *
 * Настройки (принтеры, тарифы, ставки, налог, цели): лист "settings" (key | updated | by | json), одна строка 'main'.
 * Побеждает запись с более поздним updated, поэтому на всех устройствах одни и те же настройки.
 *
 * Фото заказов: лист "photos" (id | updated | deleted | fileId | thumb) и папка в Google Диске
 * «Lucy makes — фото заказов» (создаётся сама при первом фото, id хранится в свойствах скрипта).
 * Файл на диск кладёт браузер уже сжатым (JPEG, квадрат до 720 px, не больше ~90 КБ), миниатюра 120 px лежит в таблице.
 * Один файл на заказ: при замене старый уходит в корзину Диска; удалили заказ — его фото тоже уходит в корзину. После вставки этого файла один раз выполните
 * функцию setup и подтвердите доступ к Диску, затем «Новая версия» развёртывания.
 *
 * Доступ только по ключам. Лист "users": name | key | active. Если листа нет или в нём нет строк с ключом,
 * скрипт отвечает "forbidden" всем (закрыто по умолчанию). Не удаляйте строки: отключайте словом "нет" в active.
 * Отключить человека: в колонке active написать "нет". Один раз запустите функцию setup, чтобы создать лист users.
 */
var SHEET = 'orders';
var SETTINGS_SHEET = 'settings';
var SETTINGS_MAX = 45000; // лимит ячейки Google Таблицы 50 000 символов
var PHOTO_SHEET = 'photos';
var PHOTO_HEAD = ['id', 'updated', 'deleted', 'fileId', 'thumb'];
var PHOTO_FOLDER = 'Lucy makes — фото заказов';
var PHOTO_MAX_B64 = 1100000; // ~800 КБ в base64 (приложение сжимает до 600 КБ): защита от случайно огромных файлов
var HEAD = ['id', 'updated', 'deleted', 'date', 'name', 'customer', 'status', 'cost', 'sale', 'profit', 'note', 'json', 'by', 'srv'];
var SINCE_OVERLAP = 120000; // запас 2 мин: запись, начатая до прошлого чтения, всё равно придёт

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.insertSheet(SHEET);
    sh.appendRow(HEAD);
    sh.setFrozenRows(1);
  } else if (sh.getRange(1, 14).getValue() !== 'srv') {
    sh.getRange(1, 13, 1, 2).setValues([['by', 'srv']]);
  }
  return sh;
}

function settingsSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SETTINGS_SHEET);
  if (!sh) { sh = ss.insertSheet(SETTINGS_SHEET); sh.appendRow(['key', 'updated', 'by', 'json']); sh.setFrozenRows(1); }
  return sh;
}

function settingsRead_() {
  var sh = settingsSheet_();
  if (sh.getLastRow() < 2) return null;
  var v = sh.getRange(2, 1, 1, 4).getValues()[0];
  return { updated: String(v[1]), json: String(v[3] || '') };
}

function photoSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(PHOTO_SHEET);
  if (!sh) { sh = ss.insertSheet(PHOTO_SHEET); sh.appendRow(PHOTO_HEAD); sh.setFrozenRows(1); }
  return sh;
}

function photoFolder_() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('PHOTO_FOLDER');
  if (id) { try { return DriveApp.getFolderById(id); } catch (e) {} }
  var f = DriveApp.createFolder(PHOTO_FOLDER);
  props.setProperty('PHOTO_FOLDER', f.getId());
  return f;
}

// Строки листа photos: {id: {row, upd, del, fileId}}
function photoRows_(sh) {
  var n = sh.getLastRow(), map = {};
  if (n > 1) {
    var v = sh.getRange(2, 1, n - 1, 4).getValues();
    for (var i = 0; i < v.length; i++) map[String(v[i][0])] = { row: i + 2, upd: String(v[i][1]), del: v[i][2] === 'yes', fileId: String(v[i][3] || '') };
  }
  return map;
}

// Заказ удалён: его фото уходит в Корзину Диска, строка в листе photos помечается удалённой.
// id файла остаётся в строке: если заказ вернут правкой с другого устройства, фото достаём из Корзины.
function photoDropForOrder_(id, upd) {
  var sh = photoSheet_(), ex = photoRows_(sh)[String(id)];
  if (!ex || ex.del) return;
  trashFile_(ex.fileId);
  var thumb = String(sh.getRange(ex.row, 5).getValue() || '');
  sh.getRange(ex.row, 1, 1, 5).setValues([[String(id), upd > ex.upd ? upd : ex.upd, 'yes', ex.fileId, thumb]]);
}

// Удалённый заказ вернули (правка новее удаления): фото из Корзины обратно, если файл ещё там.
function photoRestoreForOrder_(id, upd) {
  var sh = photoSheet_(), ex = photoRows_(sh)[String(id)];
  if (!ex || !ex.del || !ex.fileId) return;
  try { DriveApp.getFileById(ex.fileId).setTrashed(false); } catch (e) { return; }
  sh.getRange(ex.row, 1, 1, 3).setValues([[String(id), upd > ex.upd ? upd : ex.upd, '']]);
}

function trashFile_(fileId) {
  if (!fileId) return;
  try { DriveApp.getFileById(fileId).setTrashed(true); } catch (e) {}
}

// Принять фото заказа. ph: {id, updated, data(base64 JPEG), thumb(base64 JPEG) | deleted:true}
function photoPut_(ph, userName) {
  var id = String(ph.id || ''), upd = String(ph.updated || '');
  if (!id) return { ok: false, error: 'no_id' };
  var sh = photoSheet_(), rows = photoRows_(sh), ex = rows[id];
  if (ex && ex.upd > upd) return { ok: true, photo: true, kept: true }; // на сервере новее
  if (ph.deleted) {
    if (ex) { trashFile_(ex.fileId); sh.getRange(ex.row, 1, 1, 5).setValues([[id, upd, 'yes', '', '']]); }
    else sh.appendRow([id, upd, 'yes', '', '']);
    return { ok: true, photo: true };
  }
  var data = String(ph.data || '');
  if (!data || data.length > PHOTO_MAX_B64) return { ok: false, error: 'bad_photo' };
  var blob = Utilities.newBlob(Utilities.base64Decode(data), 'image/jpeg', id + '.jpg');
  var file = photoFolder_().createFile(blob);
  if (ex) trashFile_(ex.fileId);
  var line = [id, upd, '', file.getId(), String(ph.thumb || '').slice(0, 40000)];
  if (ex) sh.getRange(ex.row, 1, 1, 5).setValues([line]); else sh.appendRow(line);
  return { ok: true, photo: true };
}

// Запустить один раз вручную: создаёт листы users, suggest, photos и папку фото на Диске.
function setup() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  photoSheet_();
  settingsSheet_();
  photoFolder_();
  if (!ss.getSheetByName('suggest')) {
    var g = ss.insertSheet('suggest');
    g.appendRow(['id', 'date', 'name', 'text']);
    g.setFrozenRows(1);
  }
  if (!ss.getSheetByName('users')) {
    var u = ss.insertSheet('users');
    u.appendRow(['name', 'key', 'active']);
    u.setFrozenRows(1);
  }
}

// Возвращает {name} для верного ключа, null для неверного и когда пользователей нет.
function auth_(k) {
  var u = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('users');
  if (!u || u.getLastRow() < 2) return null; // пустой лист users = доступ закрыт для всех
  var rows = u.getRange(2, 1, u.getLastRow() - 1, 3).getValues();
  for (var i = 0; i < rows.length; i++) {
    var off = String(rows[i][2]).toLowerCase();
    if (String(rows[i][1]) === String(k || '') && String(rows[i][1]) !== '' && off !== 'нет' && off !== 'no') {
      return { name: String(rows[i][0]) };
    }
  }
  return null;
}

function out_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// Все заказы, включая помеченные удалёнными (клиенту нужно знать об удалении).
function doGet(e) {
  var user = auth_(e && e.parameter && e.parameter.k);
  if (!user) return out_({ ok: false, error: 'forbidden' });
  var q = (e && e.parameter) || {};
  if (q.all) return out_(all_(user, q.since));
  if (q.set) return out_({ ok: true, settings: true, doc: settingsRead_() });
  if (q.ph) { // список фото без самих картинок
    var ps = photoSheet_(), rows = photoRows_(ps), plist = [];
    Object.keys(rows).forEach(function (k) { plist.push({ id: k, updated: rows[k].upd, deleted: rows[k].del }); });
    return out_({ ok: true, photos: true, list: plist });
  }
  if (q.photo) { // одна картинка: миниатюра из таблицы + полный файл с Диска
    var ps2 = photoSheet_(), r2 = photoRows_(ps2)[String(q.photo)];
    if (!r2 || r2.del || !r2.fileId) return out_({ ok: false, error: 'no_photo' });
    var thumb = String(ps2.getRange(r2.row, 5).getValue() || '');
    var full = '';
    try { full = Utilities.base64Encode(DriveApp.getFileById(r2.fileId).getBlob().getBytes()); } catch (err) { return out_({ ok: false, error: 'no_file' }); }
    return out_({ ok: true, photos: true, id: String(q.photo), updated: r2.upd, data: full, thumb: thumb });
  }
  var sh = sheet_();
  var n = sh.getLastRow();
  var list = [];
  if (n > 1) {
    var vals = sh.getRange(2, 12, n - 1, 1).getValues();
    for (var i = 0; i < vals.length; i++) {
      try { if (vals[i][0]) list.push(JSON.parse(vals[i][0])); } catch (e) {}
    }
  }
  return out_({ ok: true, user: user.name, orders: list });
}

// Всё за один запрос: заказы (все или изменённые после since), настройки и список фото.
function all_(user, since) {
  var now = new Date().toISOString(), from = '';
  if (since) { var t = new Date(String(since)).getTime(); if (!isNaN(t)) from = new Date(t - SINCE_OVERLAP).toISOString(); }
  var sh = sheet_(), n = sh.getLastRow(), list = [];
  if (n > 1) {
    var vals = sh.getRange(2, 12, n - 1, 3).getValues(); // json | by | srv
    for (var i = 0; i < vals.length; i++) {
      if (from && !(String(vals[i][2] || '') > from)) continue;
      try { if (vals[i][0]) list.push(JSON.parse(vals[i][0])); } catch (err) {}
    }
  }
  var rows = photoRows_(photoSheet_()), plist = [];
  Object.keys(rows).forEach(function (k) { plist.push({ id: k, updated: rows[k].upd, deleted: rows[k].del }); });
  return { ok: true, all: true, full: !from, now: now, user: user.name, orders: list, settings: settingsRead_(), photos: plist, suggest: suggestFor_(user.name) };
}

// Идеи «Что улучшить» этого пользователя (новые сверху, до 50). Автор удаляет строку в листе suggest, когда сделал,
// и при следующей синхронизации идея пропадает из калькулятора на всех устройствах.
function suggestFor_(name) {
  var g = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('suggest'), out = [];
  if (!g || g.getLastRow() < 1) return out;
  // с первой строки: заголовок id | date | name | text могли удалить (так было в Таблице 07.12)
  var v = g.getRange(1, 1, g.getLastRow(), 4).getValues();
  for (var i = v.length - 1; i >= 0 && out.length < 50; i--) {
    if (!v[i][0] || String(v[i][0]) === 'id' || String(v[i][2]) !== String(name)) continue;
    var d = v[i][1];   // Таблица могла сама превратить ISO-строку в дату
    out.push({ id: String(v[i][0]), ts: d instanceof Date ? d.toISOString() : String(d || ''), text: String(v[i][3] || '').slice(0, 1000) });
  }
  return out;
}

// Тело: {orders:[{id, updated, deleted?, ...}]}. Побеждает запись с более поздним updated.
function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var body = JSON.parse(e.postData.contents);
    var user = auth_(body.k);
    if (!user) return out_({ ok: false, error: 'forbidden' });
    if (body.settings) {
      var st = body.settings, js = String(st.json || ''), upd = String(st.updated || '');
      if (!js || js.length > SETTINGS_MAX) return out_({ ok: false, error: 'bad_settings' });
      var ssh = settingsSheet_(), cur = settingsRead_();
      if (cur && (st.first || cur.updated > upd)) return out_({ ok: true, settings: true, kept: true });
      var row = ['main', upd, user.name, js];
      if (cur) ssh.getRange(2, 1, 1, 4).setValues([row]); else ssh.appendRow(row);
      return out_({ ok: true, settings: true });
    }
    if (body.photo) return out_(photoPut_(body.photo, user.name));
    if (body.suggest) {
      var ss = SpreadsheetApp.getActiveSpreadsheet();
      var g = ss.getSheetByName('suggest');
      if (!g) { g = ss.insertSheet('suggest'); g.appendRow(['id', 'date', 'name', 'text']); g.setFrozenRows(1); }
      var sid = String(body.suggest.id || '');
      var last = g.getLastRow();
      var have = last > 0 ? g.getRange(1, 1, last, 1).getValues() : [];   // с первой строки: заголовка может не быть
      for (var j = 0; j < have.length; j++) if (String(have[j][0]) === sid) return out_({ ok: true, suggest: true, saved: 0 });
      // простой лимит частоты: не больше 5 идей за 10 минут с одного пользователя
      var cache = CacheService.getScriptCache(), rk = 'sg_' + user.name, used = parseInt(cache.get(rk) || '0', 10);
      if (used >= 5) return out_({ ok: false, error: 'too_many', suggest: true });
      cache.put(rk, String(used + 1), 600);
      g.appendRow([sid, String(body.suggest.ts || ''), user.name, String(body.suggest.text || '').slice(0, 5000)]);
      return out_({ ok: true, suggest: true, saved: 1 });
    }
    var incoming = body.orders || [];
    var sh = sheet_();
    var n = sh.getLastRow();
    var ids = n > 1 ? sh.getRange(2, 1, n - 1, 3).getValues() : [];
    var rowOf = {};
    for (var i = 0; i < ids.length; i++) rowOf[String(ids[i][0])] = { row: i + 2, upd: String(ids[i][1]), del: ids[i][2] === 'yes' };
    var saved = 0;
    incoming.forEach(function (o) {
      if (!o || !o.id) return;
      var id = String(o.id);
      var upd = String(o.updated || o.date || '');
      var line = [
        id, upd, o.deleted ? 'yes' : '', o.date || '', o.name || '', o.customer || '', o.status || '',
        o.cost || 0, o.sale || 0, Math.round(((o.sale || 0) - (o.cost || 0)) * 100) / 100, o.note || '',
        JSON.stringify(o), user.name, new Date().toISOString()
      ];
      var ex = rowOf[id];
      var applied = false;
      if (ex) {
        if (upd >= ex.upd) { sh.getRange(ex.row, 1, 1, HEAD.length).setValues([line]); saved++; applied = true; }
      } else {
        sh.appendRow(line);
        rowOf[id] = { row: sh.getLastRow(), upd: upd };
        saved++; applied = true;
      }
      if (applied && o.deleted) { try { photoDropForOrder_(id, upd); } catch (e) {} }
      else if (applied && ex && ex.del) { try { photoRestoreForOrder_(id, upd); } catch (e) {} }
      if (applied) rowOf[id] = { row: rowOf[id].row, upd: upd, del: !!o.deleted };
    });
    return out_({ ok: true, saved: saved });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
