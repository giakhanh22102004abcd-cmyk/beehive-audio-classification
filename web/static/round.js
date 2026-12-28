// Nghe Tổ, the round of the day: which hives are opened, in which order and at what hour, and the same list as a message to somebody else.

const WALK = 2; // minutes from one hive to the next

export function start(app, K) {
  const { $, esc, wall, pad2 } = app,
    { DAY, FOUND, needOf, everyOf, dayOf, inZone, today, next } = K;
  const each = () => Number($('[data-lab-m]')?.value) || 12, // minutes for a hive, as the keeper set them where he counts his hours
    opened = (r) => r.own && r.checked && r.checked.t.slice(0, 10) === today();
  /**
   * The round of the day: every hive to open, zone after zone, the zone with most of them first. A hive that looked ill last time
   * comes last of all, so that nothing is carried from it to the others. The regular openings, when taken along, follow the red hives.
   */
  const sickLast = (r) => ['brood', 'mite'].includes(r.checked?.found),
    calls = (r, regular) =>
      (r.state === 'alarm' && (!r.wait || opened(r))) || !!r.due || r.lot || (regular && (r.turn || opened(r)));
  function round(rows, zones, regular) {
    const open = rows.filter((r) => calls(r, regular)),
      calm = (r) => r.state !== 'alarm' && !r.due && !r.lot, // there for the regular opening only: after the red ones
      here = (z) => open.filter((r) => r.zone === z && !sickLast(r)).length,
      turn = [...zones].sort((a, b) => here(b) - here(a));
    return open.sort(
      (a, b) =>
        sickLast(a) - sickLast(b) ||
        calm(a) - calm(b) ||
        turn.indexOf(a.zone) - turn.indexOf(b.zone) ||
        rows.indexOf(a) - rows.indexOf(b),
    );
  }
  /**
   * Hives under a green lamp that may be drawn by lot: not opened for two weeks. Only they can show how much the machine
   * misses, for nobody opens a hive that nothing speaks against.
   */
  const forLot = (rows) =>
    rows.filter(
      (r) => r.own && r.state === 'ok' && !r.due && !r.lot && !(r.checked && wall(r.checked.t) > Date.now() - 14 * DAY),
    );
  const spent = (m) => (m < 60 ? `${m} phút` : `${Math.floor(m / 60)} giờ${m % 60 ? ` ${m % 60} phút` : ''}`);
  /** How long a round of so many hives takes, in words. */
  const lasting = (n) => spent(n * each() + (n - 1) * WALK);
  /** The round as a list: a number and an hour for each hive, what to carry, and the way on. */
  function walkList(list_, leaves, lots) {
    const [from] = next(leaves),
      step = each() + WALK;
    return `<li class="fd-group fd-walk__top"><label>Bắt đầu lúc <input class="hv-in" type="time" value="${leaves}" data-walk-from></label><span>Mang theo mũ lưới, bình khói, dao mở thùng, chổi ong, điện thoại. Định cứu tổ mất chúa thì thêm phấn, và một cầu có trứng từ tổ khỏe.</span></li>${list_
      .map((r, i) => {
        const at_ = new Date(+from + i * step * 60e3),
          zone =
            r.zone && r.zone !== list_[i - 1]?.zone
              ? `<li class="fd-walk__zone">${esc(r.zone)}${sickLast(r) ? ': mở sau cùng' : ''}</li>`
              : '';
        return `${zone}<li class="fd-row fd-walk" data-st="${r.state}" data-id="${esc(r.id)}"${opened(r) ? ' data-done' : ''}><b class="fd-walk__n">${opened(r) ? '✓' : i + 1}</b><div>
          <p class="fd-row__name"><b>${esc(r.name)}</b> · khoảng ${at_.getHours()}:${pad2(at_.getMinutes())}</p><p class="fd-row__how">${esc(r.due ? r.due.ask : r.reason ? r.reason : r.lot ? 'Đèn xanh, bốc thăm để soát xem máy có bỏ sót không.' : r.turn ? `${r.idle} ngày chưa mở. Lượt định kỳ: nhìn cả bệnh và ve.` : 'Đã mở hôm nay.')}${sickLast(r) ? ' Lần trước nghi bệnh: rửa dao rồi hãy về.' : ''}</p></div>
          <button type="button" class="hv-btn${i ? '' : ' hv-btn--go'}" data-visit-go="${esc(r.id)}" data-visit-step-to="${r.due ? 4 : 2}" aria-label="${i ? 'Mở' : 'Bắt đầu: mở'} ${esc(r.name)}">${i ? 'Mở' : 'Bắt đầu'}</button></li>`;
      })
      .join('')}${
      lots
        ? `<li class="fd-walk__lot"><button type="button" class="hv-btn hv-btn--sm" data-lot>Bốc thăm thêm một tổ đèn xanh</button><span>Chỉ mở tổ đỏ thì không biết máy bỏ sót bao nhiêu.</span></li>`
        : ''
    }`;
  }
  /** The list as a short message: which hives and where, why, what to do. */
  function letter(rows, way, example) {
    const d = new Date(),
      pick = (s) => rows.filter((r) => needOf(r) === s && !r.wait && !r.due), // each hive once, in the group that says what to do
      small = (t) => t.charAt(0).toLowerCase() + t.slice(1),
      names = (list) => list.map((r) => r.name).join(', '),
      l = [
        `Nghe Tổ${example ? ' (trại ví dụ)' : ''}, ${pad2(d.getDate())}/${pad2(d.getMonth() + 1)} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`,
      ];
    if (pick('hush').length)
      l.push(
        'RA XEM NGAY HÔM NAY, tổ gần như im tiếng:',
        ...pick('hush').map((r) => `- ${inZone(r)}: ${small(r.reason)}`),
        'Xem ong còn ra vào cửa không. Hết ong là đàn đã bỏ đi hoặc đã chết; còn ong thì xem micro.',
      );
    const again = rows.filter((r) => r.due);
    if (pick('alarm').length) {
      // one walk through the yard, the hives whose day has come among the others: nobody goes to a zone twice
      l.push(
        again.length
          ? 'MỞ TỔ hôm nay, đi theo thứ tự:'
          : 'MỞ TỔ hôm nay hoặc ngày mai, nghi ong chúa có vấn đề. Đi theo thứ tự:',
        ...way
          .filter((r) => r.due || pick('alarm').includes(r))
          .map(
            (r, i) =>
              `${i + 1}. ${inZone(r)}: ${r.due ? `TỚI HẸN XEM LẠI. ${r.due.ask}` : small(r.reason)}${sickLast(r) ? ' Lần trước nghi bệnh, mở sau cùng.' : ''}`,
          ),
        again.length
          ? 'Tổ kêu khác lúc khỏe là nghi ong chúa có vấn đề: tìm ong chúa, trứng mới, mũ chúa.'
          : 'Tìm ong chúa, trứng mới, mũ chúa.',
      );
    } else if (again.length) l.push('TỚI HẸN XEM LẠI:', ...again.map((r) => `- ${inZone(r)}: ${r.due.ask}`));
    if (pick('deaf').length)
      l.push(
        'MÁY KHÔNG NGHE ĐƯỢC TỔ, ra xem cửa tổ rồi xem máy ghi:',
        ...pick('deaf').map((r) => `- ${inZone(r)}: ${small(r.reason)}`),
      );
    if (pick('watch').length) l.push(`GHI ÂM THÊM 1–2 ngày: ${pick('watch').map(inZone).join('; ')}.`);
    const wait = rows.filter((r) => r.wait);
    if (wait.length)
      l.push(
        'CHỜ NGÀY HẸN:',
        ...wait.map((r) => `- ${inZone(r)}: ${FOUND[r.checked.found]}, xem lại ${dayOf(r.checked.again)}.`),
      );
    const turn = rows.filter((r) => r.turn);
    const spans = new Set(turn.map(everyOf));
    if (turn.length)
      l.push(
        `TỚI LỊCH MỞ ĐỊNH KỲ${spans.size === 1 ? `, quá ${[...spans][0]} ngày chưa mở` : ''}: ${turn.map(inZone).join('; ')}.`,
      );
    if (pick('native').length) l.push(`Ong nội, mở theo lịch: ${names(pick('native'))}.`);
    if (pick('rest').length)
      l.push(`Đèn nghỉ một ngày, vừa quay mật, cho ăn, thêm cầu hay đặt thuốc: ${names(pick('rest'))}.`);
    if (pick('none').length) l.push(`Chưa đủ bản ghi: ${names(pick('none'))}.`);
    if (pick('ok').length) l.push(`Chưa cần mở: ${names(pick('ok'))}.`);
    l.push('Máy có thể nhầm, nhất là sau mưa to, gió lớn. Mở tổ mới biết chắc.');
    return l.join('\n');
  }
  return { calls, round, forLot, lasting, walkList, letter };
}
