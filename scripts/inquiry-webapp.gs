/**
 * Mugeniki — приём заявок с сайта без сторонних сервисов.
 *
 * Что делает: получает POST с mugeneki.com, кладёт строку в Google-таблицу
 * «Mugeniki — Заявки», отправляет уведомление на andrei@terekhindt.com
 * и короткий автоответ клиенту на английском.
 *
 * Как развернуть (один раз, ~2 минуты):
 * 1. Открыть https://script.google.com → «Новый проект».
 * 2. Вставить этот код целиком, сохранить.
 * 3. Создать таблицу для заявок и вставить её ID в SHEET_ID ниже
 *    (ID — часть адреса docs.google.com/spreadsheets/d/ВОТ_ЭТО/edit).
 * 4. «Развернуть» → «Новое развёртывание» → тип «Веб-приложение»,
 *    «Запуск от имени» — себя, «Доступ» — «Все».
 * 5. Скопировать URL вида https://script.google.com/macros/s/.../exec
 *    и прислать мне: я поставлю его в переменную INQUIRY_WEBHOOK на Vercel.
 */

var SHEET_ID = 'ВСТАВЬТЕ_ID_ТАБЛИЦЫ';
var SHEET_NAME = 'Заявки';
var OWNER_EMAIL = 'andrei@terekhindt.com';

var HEADERS = [
  'Дата', 'Компания', 'Имя', 'Email', 'Отрасль', 'Что ищут', 'Объём',
  'Рынок', 'Срок', 'Требования', 'Сообщение', 'Страница', 'Статус', 'Заметки'
];

function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);
    var sheet = getSheet();

    sheet.appendRow([
      data.at || new Date().toISOString(),
      data.company || '',
      data.name || '',
      data.email || '',
      data.industry || '',
      data.interests || '',
      data.quantity || '',
      data.market || '',
      data.deadline || '',
      data.compliance || '',
      data.message || '',
      data.page || '',
      'новоe',
      ''
    ]);

    MailApp.sendEmail({
      to: OWNER_EMAIL,
      subject: 'Mugeniki — заявка с сайта: ' + (data.company || 'без компании'),
      replyTo: data.email || OWNER_EMAIL,
      htmlBody:
        '<div style="font-family:sans-serif;color:#1a1a1a">' +
        '<p style="font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#6b6b6b">Mugeniki — новая заявка</p>' +
        '<p><b>' + (data.company || '—') + '</b><br>' + (data.name || '—') +
        ' · <a href="mailto:' + (data.email || '') + '">' + (data.email || '—') + '</a></p>' +
        '<p>Отрасль: ' + (data.industry || '—') + '<br>' +
        'Ищут: ' + (data.interests || '—') + '<br>' +
        'Объём: ' + (data.quantity || '—') + '<br>' +
        'Рынок: ' + (data.market || '—') + '<br>' +
        'Срок: ' + (data.deadline || '—') + '<br>' +
        'Требования: ' + (data.compliance || '—') + '<br>' +
        'Страница: ' + (data.page || '—') + '</p>' +
        '<p style="white-space:pre-line;border-left:2px solid #ddd;padding-left:12px">' +
        (data.message || '—') + '</p>' +
        '<p style="color:#6b6b6b;font-size:12px">Строка добавлена в таблицу заявок.</p>' +
        '</div>'
    });

    if (data.email) {
      MailApp.sendEmail({
        to: data.email,
        name: 'Mugeniki',
        replyTo: OWNER_EMAIL,
        subject: 'We have received your inquiry — Mugeniki',
        body:
          'Dear ' + (data.name || '') + ',\n\n' +
          'Thank you for writing to Mugeniki. Your inquiry about ' +
          (data.interests || 'Japanese craft') + ' has reached us.\n\n' +
          'We will reply within two business days with the makers who fit, ' +
          'realistic minimum order quantities and lead times.\n\n' +
          'If anything is urgent, simply reply to this email.\n\n' +
          'Kind regards,\n' +
          'Mugeniki\n' +
          'andrei@terekhindt.com\n' +
          'https://mugeneki.com\n'
      });
    }

    return ContentService
      .createTextOutput(JSON.stringify({ ok: true }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, error: String(err) }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

function getSheet() {
  var ss = SpreadsheetApp.openById(SHEET_ID);
  var sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS);
    sheet.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
    sheet.setFrozenRows(1);
  }
  return sheet;
}

/** Проверка развёртывания: откройте URL в браузере — должно вернуться {"ok":true,"check":true}. */
function doGet() {
  return ContentService
    .createTextOutput(JSON.stringify({ ok: true, check: true }))
    .setMimeType(ContentService.MimeType.JSON);
}