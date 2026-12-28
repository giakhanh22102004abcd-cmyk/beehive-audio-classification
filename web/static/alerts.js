// Nghe Tổ, the reminders that reach the keeper: a notice on this phone, a message to somebody else, an hour in the calendar.

const two = (n) => String(n).padStart(2, '0');
const clock = (x) =>
  `${x.getFullYear()}${two(x.getMonth() + 1)}${two(x.getDate())}T${two(x.getHours())}${two(x.getMinutes())}00`;
/** A calendar file: the phone rings by itself, without a network and with the page closed. */
export function invite({ title, note, at: [from, to], daily }) {
  const enc = new TextEncoder(),
    clean = (s) => s.replace(/([,;\\])/g, '\\$1');
  const fold = (l) => {
    // the format allows 75 bytes in a line, and a Vietnamese letter takes up to three
    let out = '',
      n = 0;
    for (const c of l) {
      const k = enc.encode(c).length;
      if (n + k > 74) {
        out += '\r\n ';
        n = 1;
      }
      out += c;
      n += k;
    }
    return out;
  };
  const lines = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Nghe To//Lich ra trai//VI',
    'BEGIN:VEVENT',
    `UID:nghe-to-${Date.now()}@nghe-to`,
    `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, '')}`,
    `DTSTART:${clock(from)}`,
    `DTEND:${clock(to)}`,
    ...(daily ? ['RRULE:FREQ=DAILY'] : []),
    `SUMMARY:${clean(title)}`,
    `DESCRIPTION:${clean(note)}`,
    'BEGIN:VALARM',
    'ACTION:DISPLAY',
    'TRIGGER:PT0M',
    `DESCRIPTION:${clean(title)}`,
    'END:VALARM',
    'END:VEVENT',
    'END:VCALENDAR',
  ];
  return lines.map(fold).join('\r\n') + '\r\n';
}

/** The next time the clock shows this hour, and a quarter of an hour later. */
function next(time) {
  const [h, m] = (time || '06:30').split(':').map(Number),
    d = new Date();
  d.setHours(h, m, 0, 0);
  if (d < new Date()) d.setDate(d.getDate() + 1);
  return [d, new Date(+d + 15 * 60e3)];
}

/** The appointment as a file: the calendar of the phone takes it from there. */
function calendar(event, name) {
  const l = Object.assign(document.createElement('a'), {
    href: URL.createObjectURL(new Blob([invite(event)], { type: 'text/calendar;charset=utf-8' })),
    download: `${name}.ics`,
  });
  l.click();
  setTimeout(() => URL.revokeObjectURL(l.href), 3000);
}

export function start(app, K) {
  const { R, $, at } = app,
    { touch, iosTab, DO, needOf, stateOf, waits, inZone } = K;
  async function share(text) {
    if (navigator.share && touch) {
      try {
        await navigator.share({ title: 'Nghe Tổ', text });
        return 'Đã mở bảng gửi của điện thoại.';
      } catch (e) {
        if (e.name === 'AbortError') return '';
      }
    }
    try {
      await navigator.clipboard.writeText(text);
      return 'Đã chép lời nhắc. Mở Zalo hay tin nhắn rồi dán vào.';
    } catch {
      return text;
    }
  }
  /** The sheet for the wall of the shed as one picture: few keepers have a printer, and what goes round in a chat is a picture. */
  async function pass() {
    const got = await fetch(at('img/to-treo.jpg')).catch(() => null);
    if (!got?.ok) return 'Chưa tải được ảnh. Có mạng thì bấm lại.';
    const file = new File([await got.blob()], 'to-huong-dan-nghe-to.jpg', { type: 'image/jpeg' });
    if (touch && navigator.canShare?.({ files: [file] })) {
      try {
        await navigator.share({ files: [file] });
        return 'Đã mở bảng gửi của điện thoại.';
      } catch (e) {
        if (e.name === 'AbortError') return '';
      }
    }
    const l = Object.assign(document.createElement('a'), { href: URL.createObjectURL(file), download: file.name });
    l.click();
    setTimeout(() => URL.revokeObjectURL(l.href), 3000);
    return 'Đã lưu ảnh vào máy. Mở Zalo, chọn ảnh đó rồi gửi.';
  }
  async function tell(title, body, tag, state, id = '') {
    if (!('Notification' in window) || Notification.permission !== 'granted') return false;
    const o = {
      body,
      tag,
      lang: 'vi',
      renotify: true,
      requireInteraction: state === 'alarm',
      icon: at('icons/icon-192.png'),
      badge: at('icons/badge-96.png'),
      vibrate: state === 'alarm' ? [300, 120, 300, 120, 300] : [200],
      data: { url: at(id ? `./?to=${encodeURIComponent(id)}#mo-to` : './#hom-nay') },
    };
    try {
      const reg = await navigator.serviceWorker?.getRegistration();
      if (reg) await reg.showNotification(title, o);
      else
        new Notification(title, o).onclick = () => {
          window.focus();
          app.follow?.(o.data.url);
        };
      return true;
    } catch {
      return false;
    }
  }
  function alerts() {
    const on = $('[data-note-on]'),
      test = $('[data-note-test]'),
      msg = $('[data-note-msg]'),
      shareMsg = $('[data-share-msg]'),
      time = $('[data-cal-time]');
    if (!on) return;
    const can = 'Notification' in window;
    const paint = () => {
      const p = can ? Notification.permission : 'none';
      on.hidden = p === 'granted' || p === 'none';
      test.hidden = p !== 'granted';
      msg.textContent =
        p === 'granted'
          ? 'Đã bật. Khi trang đang mở, tổ nào chuyển vàng hay đỏ là máy báo.'
          : p === 'denied'
            ? 'Trình duyệt đang chặn thông báo của trang này. Mở phần cài đặt của trang và cho phép lại.'
            : p === 'none'
              ? iosTab
                ? 'Trên iPhone: bấm nút Chia sẻ, chọn “Thêm vào MH chính”, rồi mở Nghe Tổ từ màn hình chính để bật thông báo.'
                : 'Trình duyệt này không có thông báo. Hãy dùng cách gửi tin nhắn hay lịch ở dưới.'
              : '';
    };
    on.addEventListener('click', async () => {
      await Notification.requestPermission();
      paint();
      if (Notification.permission === 'granted')
        tell('Nghe Tổ đã bật thông báo', 'Tổ nào chuyển vàng hay đỏ, bạn sẽ thấy ở đây.', 'nghe-to-bat', 'ok');
    });
    test.addEventListener('click', async () => {
      const ok = await tell(
        'Thử: Tổ 4, khu B: ong chúa có vấn đề',
        `Vì sao: 20 giờ nay đàn kêu khác rõ so với lúc khỏe. ${DO.alarm[1]}`,
        'nghe-to-thu',
        'alarm',
      );
      msg.textContent = ok
        ? 'Đã gửi. Không thấy gì thì kiểm tra xem điện thoại có đang tắt thông báo của trình duyệt không.'
        : 'Chưa gửi được thông báo trên máy này.';
    });
    const text = () => (app.letter ? app.letter() : '');
    $('[data-note-share]').addEventListener('click', async () => {
      shareMsg.textContent = await share(text());
    });
    $('[data-sheet-share]').addEventListener('click', async () => {
      shareMsg.textContent = await pass();
    });
    const sms = $('[data-note-sms]');
    sms.addEventListener('click', () => {
      sms.href = `sms:?&body=${encodeURIComponent(text())}`;
    });
    const TITLE = 'Ra trại: ghi tiếng ong, xem đèn',
      NOTE = `Mỗi tổ ít nhất ${R.monitor_min_recordings} bản trong 24 giờ. Đỏ: mở ra xem. Vàng: ghi thêm. Xanh: chưa cần mở.`;
    $('[data-cal-file]').addEventListener('click', () =>
      calendar({ title: TITLE, note: NOTE, at: next(time.value), daily: true }, 'nghe-to-ra-trai'),
    );
    const google = $('[data-cal-google]'),
      link = () => {
        const q = new URLSearchParams({
          action: 'TEMPLATE',
          text: TITLE,
          details: NOTE,
          dates: next(time.value).map(clock).join('/'),
          recur: 'RRULE:FREQ=DAILY',
          ctz: Intl.DateTimeFormat().resolvedOptions().timeZone || 'Asia/Ho_Chi_Minh',
        });
        google.href = `https://calendar.google.com/calendar/render?${q}`;
      };
    link();
    time.addEventListener('input', link);
    // the lamp of a hive has just turned worse: say so once
    document.addEventListener('nghe-to:entry', (ev) => {
      const h = ev.detail.hive,
        s = stateOf(h),
        worse = { ok: 0, none: 0, watch: 1, alarm: 2, hush: 3 },
        need = needOf(s),
        before = worse[h.told] || 0;
      if (waits(app.B.agreed(h.checks), s)) return; // the list says "waits for its day", and so must the phone
      if (need in worse && need !== 'none' && worse[need] !== before) {
        const was = h.told;
        h.told = need;
        app.save(h);
        if (worse[need] > before || (was === 'hush' && s.state !== 'ok'))
          tell(
            `${inZone(h)}: ${DO[need][0]}`,
            `Vì sao: ${s.reason.charAt(0).toLowerCase()}${s.reason.slice(1)} ${DO[need][1]}`,
            `nghe-to-${h.id}`,
            s.state,
            h.id,
          );
        else if (s.state === 'ok') tell(`${inZone(h)}: đèn đã xanh lại`, DO.ok[1], `nghe-to-${h.id}`, 'ok', h.id);
      }
    });
    paint();
  }
  alerts();
  return { share, next, calendar };
}
