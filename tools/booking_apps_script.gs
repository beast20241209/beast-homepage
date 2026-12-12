/**
 * 비스트 홈페이지 무료 체험 예약 → 구글 시트 자동 저장
 *
 * 사용법 (한 번만 설정)
 * 1. 구글 시트를 새로 만든다 (예: "비스트 체험 예약").
 * 2. 시트 메뉴 [확장 프로그램] → [Apps Script] 를 연다.
 * 3. 기본 코드를 지우고 이 파일 내용을 전부 붙여넣고 저장한다.
 * 4. [배포] → [새 배포] → 유형 선택(톱니바퀴) → [웹 앱]
 *    - 실행 사용자: 나
 *    - 액세스 권한이 있는 사용자: 모든 사용자
 *    → [배포] → 권한 승인 → 나오는 "웹 앱 URL"(https://script.google.com/macros/s/.../exec)을 복사한다.
 * 5. 그 URL을 홈페이지 담당(Claude)에게 전달하면 연결 끝.
 *
 * 예약이 들어오면 시트에 한 줄씩 쌓이고, 시트 주인 계정 메일로 알림이 간다.
 * 메일 알림이 필요 없으면 NOTIFY 를 false 로 바꾼다.
 */
var SHEET_ID = '1-7tfJbtA18LONQW99B5j_fRBHBrClaIONzO9Yc-J8Y8'; // 비워두면 이 스크립트가 붙은 시트를 사용
var SHEET_NAME = '체험예약';
var NOTIFY = true;
// 알림 받을 메일 (여러 개면 쉼표로 구분). 시트 주인 계정 메일에도 함께 보낸다.
var NOTIFY_TO = 'icetime30@naver.com';
var HEADERS = ['접수시각', '체험일', '연락처', '아이 나이', '키(cm)', '발(mm)', '경험', '처리상태', '메모'];

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var p = (e && e.parameter) || {};
    // 간단한 스팸 방지: 숨김 필드가 채워져 있으면 무시
    if (p.website) return out_({ ok: true });
    var clean = function (v, n) { return String(v || '').replace(/[\r\n\t]+/g, ' ').slice(0, n || 60); };
    var phone = clean(p.phone, 20);
    if (!/^01\d-?\d{3,4}-?\d{4}$/.test(phone) || !p.date) return out_({ ok: false, error: 'invalid' });

    var ss = SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sh.getLastRow() === 0) {
      sh.appendRow(HEADERS);
      sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold').setBackground('#141b45').setFontColor('#ffffff');
      sh.setFrozenRows(1);
    }
    // 수식 주입 방지: = + - @ 로 시작하면 앞에 ' 를 붙인다
    var safe = function (v) { v = String(v); return /^[=+\-@]/.test(v) ? "'" + v : v; };
    var row = [new Date(), clean(p.date, 60), "'" + phone, clean(p.age, 20), clean(p.height, 5), clean(p.foot, 5), clean(p.exp, 30), '신규', ''].map(function (v, i) { return i === 0 || i === 2 ? v : safe(v); });
    sh.appendRow(row);

    if (NOTIFY) {
      var tel = phone.replace(/-/g, '');
      var subject = '🏒 [비스트] 새 체험 예약 · ' + row[1] + ' · ' + row[3];
      var text = '[비스트 무료 체험 예약]\n'
        + '체험일: ' + row[1] + '\n연락처: ' + phone + '\n아이 나이: ' + row[3]
        + '\n키/발: ' + row[4] + 'cm / ' + row[5] + 'mm\n경험: ' + row[6]
        + '\n\n예약 시트: ' + ss.getUrl();
      var esc = function (v) { return String(v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
      var html = '<div style="font-family:sans-serif;font-size:15px;line-height:1.6">'
        + '<h2 style="margin:0 0 8px;color:#141b45">🏒 새 체험 예약이 접수되었습니다</h2>'
        + '<table style="border-collapse:collapse">'
        + [['체험일', row[1]], ['연락처', phone], ['아이 나이', row[3]], ['키 / 발', row[4] + 'cm / ' + row[5] + 'mm'], ['경험', row[6]]]
            .map(function (r) { return '<tr><td style="padding:4px 14px 4px 0;color:#6b7194">' + r[0] + '</td><td style="padding:4px 0;font-weight:bold">' + esc(r[1]) + '</td></tr>'; }).join('')
        + '</table><p style="margin:16px 0">'
        + '<a href="tel:' + tel + '" style="background:#141b45;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:6px">📞 바로 전화</a>'
        + '<a href="sms:' + tel + '" style="background:#eef1f8;color:#141b45;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:6px">💬 문자</a>'
        + '<a href="' + ss.getUrl() + '" style="color:#141b45">예약 시트 열기</a></p></div>';
      var to = [NOTIFY_TO, Session.getEffectiveUser().getEmail()].filter(String).join(',');
      MailApp.sendEmail({ to: to, subject: subject, body: text, htmlBody: html, name: '비스트 홈페이지 예약' });
    }
    return out_({ ok: true });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() { return out_({ ok: true, service: 'beast-booking' }); }

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
