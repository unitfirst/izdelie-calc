/**
 * Калькулятор изделия: хранилище заказов в Google Таблице.
 * Развёртывание: Расширения → Apps Script → вставить этот файл → Развернуть → Веб-приложение
 * (выполнять от моего имени, доступ: у всех). Подробно: README.md в репозитории.
 *
 * Лист "orders": id | updated | deleted | date | name | customer | status | cost | sale | profit | note | json
 * Источник истины — колонка json (весь заказ). Остальные колонки только чтобы таблицу было читать глазами.
 */
var SHEET = 'orders';
var HEAD = ['id', 'updated', 'deleted', 'date', 'name', 'customer', 'status', 'cost', 'sale', 'profit', 'note', 'json'];

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.insertSheet(SHEET);
    sh.appendRow(HEAD);
    sh.setFrozenRows(1);
  }
  return sh;
}

function out_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// Все заказы, включая помеченные удалёнными (клиенту нужно знать об удалении).
function doGet() {
  var sh = sheet_();
  var n = sh.getLastRow();
  var list = [];
  if (n > 1) {
    var vals = sh.getRange(2, 12, n - 1, 1).getValues();
    for (var i = 0; i < vals.length; i++) {
      try { if (vals[i][0]) list.push(JSON.parse(vals[i][0])); } catch (e) {}
    }
  }
  return out_({ ok: true, orders: list });
}

// Тело: {orders:[{id, updated, deleted?, ...}]}. Побеждает запись с более поздним updated.
function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var body = JSON.parse(e.postData.contents);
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
        JSON.stringify(o)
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
