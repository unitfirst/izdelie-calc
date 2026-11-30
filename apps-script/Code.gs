/**
 * Калькулятор изделия: хранилище заказов в Google Таблице.
 * Развёртывание: Расширения → Apps Script → вставить этот файл → Развернуть → Веб-приложение
 * (выполнять от моего имени, доступ: у всех). Подробно: README.md в репозитории.
 *
 * Лист "orders": id | updated | deleted | date | name | customer | status | cost | sale | profit | note | json
 * Источник истины — колонка json (весь заказ). Остальные колонки только чтобы таблицу было читать глазами.
 * Колонка by — кто последним менял заказ (имя из листа users).
 * Лист "suggest": id | date | name | text. Сюда приходят предложения из вкладки «Что улучшить».
 *
 * Доступ только по ключам. Лист "users": name | key | active. Если листа нет или в нём нет строк с ключом,
 * скрипт отвечает "forbidden" всем (закрыто по умолчанию). Не удаляйте строки: отключайте словом "нет" в active.
 * Отключить человека: в колонке active написать "нет". Один раз запустите функцию setup, чтобы создать лист users.
 */
var SHEET = 'orders';
var HEAD = ['id', 'updated', 'deleted', 'date', 'name', 'customer', 'status', 'cost', 'sale', 'profit', 'note', 'json', 'by'];

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.insertSheet(SHEET);
    sh.appendRow(HEAD);
    sh.setFrozenRows(1);
  } else if (sh.getRange(1, 13).getValue() !== 'by') {
    sh.getRange(1, 13).setValue('by');
  }
  return sh;
}

// Запустить один раз вручную: создаёт листы users и suggest.
function setup() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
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

// Тело: {orders:[{id, updated, deleted?, ...}]}. Побеждает запись с более поздним updated.
function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var body = JSON.parse(e.postData.contents);
    var user = auth_(body.k);
    if (!user) return out_({ ok: false, error: 'forbidden' });
    if (body.suggest) {
      var ss = SpreadsheetApp.getActiveSpreadsheet();
      var g = ss.getSheetByName('suggest');
      if (!g) { g = ss.insertSheet('suggest'); g.appendRow(['id', 'date', 'name', 'text']); g.setFrozenRows(1); }
      var sid = String(body.suggest.id || '');
      var last = g.getLastRow();
      var have = last > 1 ? g.getRange(2, 1, last - 1, 1).getValues() : [];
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
    var ids = n > 1 ? sh.getRange(2, 1, n - 1, 2).getValues() : [];
    var rowOf = {};
    for (var i = 0; i < ids.length; i++) rowOf[String(ids[i][0])] = { row: i + 2, upd: String(ids[i][1]) };
    var saved = 0;
    incoming.forEach(function (o) {
      if (!o || !o.id) return;
      var id = String(o.id);
      var upd = String(o.updated || o.date || '');
      var line = [
        id, upd, o.deleted ? 'yes' : '', o.date || '', o.name || '', o.customer || '', o.status || '',
        o.cost || 0, o.sale || 0, Math.round(((o.sale || 0) - (o.cost || 0)) * 100) / 100, o.note || '',
        JSON.stringify(o), user.name
      ];
      var ex = rowOf[id];
      if (ex) {
        if (upd >= ex.upd) { sh.getRange(ex.row, 1, 1, HEAD.length).setValues([line]); saved++; }
      } else {
        sh.appendRow(line);
        rowOf[id] = { row: sh.getLastRow(), upd: upd };
        saved++;
      }
    });
    return out_({ ok: true, saved: saved });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
