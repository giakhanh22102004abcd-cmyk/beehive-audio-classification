// Nghe Tổ, the yard of today: its list, its 3D picture and its map, the round of the day, and everything that is pressed there.

export function start(app, K) {
  const { D, $, $$, esc, stamp, wall, pad2, at } = app,
    {
      DAY,
      LAMP,
      reduced,
      touch,
      iosTab,
      DO,
      first,
      needOf,
      html,
      lit,
      FOUND,
      reader,
      BOOK,
      EVERY,
      everyOf,
      dayOf,
      inZone,
      today,
      kept,
    } = K,
    {
      lazy3d,
      base,
      tag,
      share,
      next,
      calendar,
      sampleRows,
      ownRows,
      byNeed,
      dayOfYard,
      calls,
      round,
      forLot,
      lasting,
      walkList,
      letter,
    } = K;
  const box = $('[data-today]');
  if (!box) return;
  const list = $('[data-today-rows]'),
    rest = $('[data-today-rest]'),
    sum = $('[data-today-sum]'),
    zoneBox = $('[data-today-zones]'),
    msg = $('[data-today-msg]'),
    score = $('[data-score]'),
    note = $('[data-yard-note]'),
    key = $('[data-board-key]'),
    keyText = key.textContent, // what the example yard shows
    tagBox = $('[data-yard-tags]'),
    plan = $('[data-yard-plan]'),
    whole = $('[data-yard-all]'),
    speak = $('[data-today-say]'),
    walkOn = $('[data-today-walk]'),
    cardOn = $('[data-card-go]', box),
    foot = $('.fd-board__foot', box);
  let walking = false, // the list stands in the order of the round, and the yard shows the way
    regular = false, // the round takes along the hives whose regular opening has come
    leaves = '08:30'; // when the round begins: bees are out by then
  let farm = app.hives().length ? 'own' : 'sample',
    seen = farm === 'own',
    zones = [],
    rows = [],
    drawn = []; // the hives the 3D yard has room for: all of them, but in a very large yard
  const most = touch ? 80 : 160,
    tags = Array.from({ length: most }, () => {
      const t = document.createElement('div');
      t.className = 'fd-tag';
      t.setAttribute('data-out', '');
      tagBox.append(t);
      return t;
    });
  // the painted boards in the scene are too small to read: each zone carries its name in letters
  const signs = Array.from({ length: 12 }, () => {
    const t = document.createElement('div');
    t.className = 'fd-sign';
    t.setAttribute('data-out', '');
    tagBox.append(t);
    return t;
  });
  const chip = (r) =>
    `<button type="button" class="fd-chip" data-visit-go="${esc(r.id)}" data-st="${r.state}"><i class="fd-lamp"></i>${esc(r.name)}</button>`;
  /** One group of quiet hives, zone by zone, folded away until somebody asks. One that has a day agreed stands with that day in the list above. */
  const fold = (state, words) => {
    const here = rows.filter((r) => needOf(r) === state && !r.wait && !r.due);
    if (!here.length) return '';
    return `<details><summary><i class="fd-lamp" data-st="${state === 'ok' ? 'ok' : 'none'}"></i><b>${here.length} tổ</b> ${words}</summary>${state === 'native' ? `<p><span>${DO.native[1]}</span></p>` : ''}${zones
      .concat('')
      .map((z) => {
        const some = here.filter((r) => r.zone === z);
        return some.length ? `<p>${z ? `<span>${esc(z)}</span>` : ''}${some.map(chip).join('')}</p>` : '';
      })
      .join('')}${
      state === 'ok' && forLot(rows).length
        ? '<p><span>Chỉ mở tổ đỏ thì không biết máy bỏ sót bao nhiêu.</span><button type="button" class="hv-btn hv-btn--sm" data-lot>Bốc thăm một tổ để soát máy</button></p>'
        : ''
    }</details>`;
  };
  /** The regular opening: the hives whose turn has come, the longest unopened first; or how many days are left. */
  const schedule = () => {
    const known = rows.filter((r) => r.idle != null);
    if (!known.length) return '';
    const late = known.filter((r) => r.turn).sort((a, b) => b.idle - a.idle),
      left = Math.min(...known.map((r) => everyOf(r) - r.idle).filter((d) => d > 0)),
      native = rows.every((r) => r.bee),
      now_ = K.every ?? (native ? 7 : 30);
    return `<details data-regular${$('[data-regular]', rest)?.open ? ' open' : ''}><summary><svg class="fd-cal" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6.5h16v13H4zM4 10.5h16M8.5 4v4M15.5 4v4"/></svg>${
      late.length
        ? `<b>${late.length} tổ</b> tới lịch mở định kỳ`
        : `<b>Lịch mở định kỳ</b> ${known.every((r) => r.idle >= everyOf(r)) ? 'đã tới, đi cùng tổ đỏ' : `còn ${left} ngày`}`
    }</summary><p><span>${
      native
        ? 'Ong nội không có đèn, nên đây là lời nhắc chính. FAO khuyên mỗi tuần soi mũ chúa một lần để biết đàn sắp chia.'
        : `Đèn xanh không thay được lượt này: máy không nghe ra bệnh và ve, và có lúc để sót.${!K.every && rows.some((r) => r.bee) ? ' Tổ ong nội không có đèn, nên tới lượt sau 7 ngày.' : ''}`
    }</span></p>${
      late.length
        ? `<p>${late.map((r) => `<button type="button" class="fd-chip" data-visit-go="${esc(r.id)}" data-st="${r.state}"><i class="fd-lamp"></i>${esc(r.name)}<small>${r.idle} ngày</small></button>`).join('')}</p>`
        : ''
    }<p><label class="fd-every">Mở cả trại mỗi <select class="hv-in" data-every>${EVERY.map((d) => `<option value="${d}"${d === now_ ? ' selected' : ''}>${d} ngày</option>`).join('')}</select></label>${
      late.length && !(walking && regular)
        ? '<button type="button" class="hv-btn hv-btn--sm" data-turn>Xếp vào lượt đi hôm nay</button>'
        : ''
    }</p></details>`;
  };
  const trying = () => app.hives().some((h) => h.trial); // the yard on show was put up to try things in
  /** The keeper's own yard above everything else: what the day asks for, which hives and where, before he has scrolled at all. */
  function tellMine() {
    const mine = farm === 'own' ? rows : app.hives().length ? ownRows() : [],
      on = mine.length > 0,
      root = document.documentElement;
    if (on !== (root.dataset.mine === 'on')) {
      if (on) root.dataset.mine = 'on';
      else delete root.dataset.mine;
    }
    try {
      localStorage.setItem('nghe-to:trai', on ? 'on' : 'off'); // the next visit keeps the room from the first paint
    } catch {
      /* no storage: the line comes in a moment later */
    }
    if (!on) return app.call(0);
    const line = $('.fd-mine'),
      some = (test) => mine.filter(test).sort(byNeed),
      calls = (hush) => some((r) => r.state === 'alarm' && r.hush === hush && !r.due && !r.wait),
      must = [...calls(true), ...mine.filter((r) => r.due), ...calls(false)],
      say = must.length ? must : some((r) => (r.state === 'watch' || r.deaf) && !r.wait),
      where = new Map(),
      last = Math.max(0, ...mine.map((r) => (r.hive.entries.length ? wall(r.hive.entries.at(-1).t) : 0)));
    for (const r of say.slice(0, 6)) where.set(r.zone, [...(where.get(r.zone) || []), r.name]);
    app.call(must.length);
    $('.fd-lamp', line).dataset.st = must.length
      ? 'alarm'
      : say.length
        ? 'watch'
        : some((r) => r.state === 'ok').length
          ? 'ok'
          : 'none';
    $('b', line).textContent = `${trying() ? 'Trại thử: ' : ''}${dayOfYard(mine)}`;
    $('span', line).textContent = say.length
      ? `${[...where].map(([z, names]) => (z ? `${z}: ` : '') + names.join(', ')).join('; ')}${say.length > 6 ? ` và ${say.length - 6} tổ khác` : ''}.`
      : `${last ? `Bản ghi mới nhất: ${stamp(last)}.` : ''}${some((r) => r.state !== 'none' || r.native).length ? '' : ' Đưa bản ghi hôm nay vào thì đèn mới sáng.'}`;
    $('a', line).textContent = must.length > 1 ? 'Mở tổ nào trước' : must.length ? 'Xem vì sao' : 'Xem cả trại';
  }
  function draw() {
    const own = farm === 'own';
    rows = own ? ownRows() : sampleRows();
    const named = [...new Set(rows.map((r) => r.zone).filter(Boolean))];
    zones = farm === 'own' ? named : D.yard.zones.slice();
    if (zones.length) for (const r of rows) r.zone ||= farm === 'own' ? 'Chưa chia khu' : '';
    if (rows.some((r) => r.zone === 'Chưa chia khu')) zones.push('Chưa chia khu');
    const asks = (r) => (lit(r) || r.deaf) && !r.wait,
      must = (r) => calls(r, regular) || asks(r); // whatever else is left out of the picture, not a hive that needs somebody
    let room = most - rows.filter(must).length;
    drawn = rows.length <= most ? rows : rows.filter((r) => must(r) || room-- > 0);
    const due = rows.filter((r) => r.due),
      waiting = rows.filter((r) => r.wait),
      order = rows.filter((r) => asks(r) && !r.due).sort(byNeed),
      n = (s, z) => rows.filter((r) => r.state === s && r.zone === z && !r.wait).length;
    for (const b of $$('[data-farm]', box)) {
      const on = b.dataset.farm === farm;
      b.setAttribute('aria-pressed', String(on));
      if (b.dataset.farm === 'own')
        b.textContent = `Trại của tôi${app.hives().length ? ` (${app.hives().length})` : ''}`;
    }
    note.hidden = own;
    key.textContent = own
      ? `${rows.length && rows.every((r) => r.bee) ? 'Ong nội không có đèn xanh, vàng, đỏ: mở theo lịch. Tổ gần như im tiếng thì trang báo ngay.' : 'Mở tổ đèn đỏ trước. Đèn xanh vẫn có thể sót, nên giữ lịch mở định kỳ.'}${drawn.length < rows.length ? ` Hình vẽ ${drawn.length} tổ, đủ mọi tổ đỏ và vàng; ${rows.length - drawn.length} tổ khác xem ở danh sách.` : ''}`
      : keyText;
    $('[data-key-watch]', box).textContent = rows.some((r) => r.deaf && !r.wait && !r.due)
      ? 'Vàng: ghi thêm, hoặc xem máy'
      : 'Vàng: ghi âm thêm';
    for (const el of $$('[data-own]', box)) el.hidden = !own || !rows.length;
    const ios = $('[data-ios]', box);
    ios.hidden = !own || !iosTab;
    ios.lastElementChild.hidden = !rows.length;
    foot.hidden = !rows.length;
    $('[data-trial]', box).hidden = !own || !trying();
    sum.textContent = dayOfYard(rows);
    tellMine();
    const goes = (r) => (r.state === 'alarm' && !r.wait) || !!r.due; // red, or its day has come
    html(
      zoneBox,
      zones
        .map((z, k) => {
          const red = n('alarm', z),
            amber = n('watch', z),
            deaf = rows.filter((r) => r.zone === z && r.deaf && !r.wait && !r.due).length,
            green = n('ok', z),
            later = waiting.filter((r) => r.zone === z).length,
            called = due.filter((r) => r.zone === z).length,
            open = rows.filter((r) => r.zone === z && goes(r)).length,
            some = (is) => rows.some((r) => r.zone === z && r[is]);
          return `<li><button type="button" data-zone="${k}" data-st="${open ? 'alarm' : amber || deaf ? 'watch' : green && !later ? 'ok' : 'none'}"><b>${esc(z)}</b><span>${red ? `${open} tổ<i> cần mở</i>` : called ? `${called} tổ<i> tới hẹn</i>` : deaf ? `${deaf} tổ<i> không nghe được</i>` : amber ? `${amber} tổ<i> ghi thêm</i>` : later ? `${later} tổ<i> chờ hẹn</i>` : green ? 'yên' : some('native') ? '<i>mở </i>theo lịch' : some('rest') ? 'đèn nghỉ' : 'chưa đủ<i> bản ghi</i>'}</span></button></li>`;
        })
        .join(''),
    );
    zoneBox.hidden = !zones.length;
    const line = (r) =>
      `<li class="fd-row"${r.wait ? ' data-wait' : ''} data-st="${r.state}" data-id="${esc(r.id)}"><i class="fd-lamp" role="img" aria-label="Đèn ${LAMP[r.state].toLowerCase()}"></i><div>
          <p class="fd-row__name"><b>${esc(r.name)}</b>${r.zone ? ` · ${esc(r.zone)}` : ''}</p><p class="fd-row__how">${r.due ? `<b>${r.due.late ? `Quá hẹn ${r.due.late} ngày` : 'Hẹn hôm nay'}:</b> ${esc(r.due.ask)}${r.reason ? '<br>' : ''}` : ''}${esc(r.reason.replace(/ so với lúc khỏe\.$/, '.'))}</p>${r.checked ? `<p class="fd-row__truth">${app.B.isWork(r.checked) ? '' : 'Mở lần cuối '}${stamp(r.checked.t)}: <b>${FOUND[r.checked.found]}</b>.${r.checked.again && !r.due ? ` Hẹn xem lại ${dayOf(r.checked.again)}.` : ''}</p>` : ''}</div>
          <button type="button" class="hv-btn${goes(r) ? ' hv-btn--go' : ''}" data-visit-go="${esc(r.id)}"${r.due ? ' data-visit-step-to="4"' : ''} aria-label="${goes(r) ? 'Mở ra xem' : 'Nghe thử'} ${esc(r.name)}">${goes(r) ? 'Mở ra xem' : 'Nghe thử'}</button>
          ${r.own ? `<p class="fd-row__more">${BOOK[needOf(r)] && !r.wait ? `<button type="button" data-plan="${esc(r.id)}">${BOOK[needOf(r)][0]}</button>` : ''}<button type="button" data-open-book="${esc(r.id)}">Mở sổ của tổ</button></p>` : ''}</li>`;
    const group = (state) => {
      const some = order.filter((r) => needOf(r) === state);
      return some.length
        ? `<li class="fd-group">${first(DO[state][0])}: ${some.length} tổ<span>${DO[state][1]}</span></li>${some.map(line).join('')}`
        : '';
    };
    const way = turns();
    walkOn.hidden = !way.length;
    cardOn.classList.toggle('hv-btn--go', !way.length); // one thing to do first: the round, or else new recordings
    if (!way.length) walking = false;
    walkOn.setAttribute('aria-pressed', String(walking));
    walkOn.textContent = walking ? 'Cất lượt đi' : 'Xếp lượt đi';
    box.toggleAttribute('data-walking', walking);
    if (walking) sum.textContent = `Lượt đi: ${way.length} tổ, chừng ${lasting(way.length)}.`;
    html(
      list,
      walking
        ? walkList(way, leaves, forLot(rows).length > 0)
        : rows.length
          ? `${group('hush')}${due.length ? `<li class="fd-group">Tới hẹn xem lại: ${due.length} tổ<span>Đã hẹn từ lần trước.</span></li>${due.map(line).join('')}` : ''}${group('alarm')}${group('deaf')}${group('watch')}${waiting.length ? `<li class="fd-group">Chờ ngày hẹn: ${waiting.length} tổ<span>Tới ngày, trang sẽ nhắc.</span></li>${waiting.map(line).join('')}` : ''}`
          : `<li class="fd-none"><p>Sổ nằm ngay trong máy này, không cần tài khoản. Bắt đầu bằng một trong bốn cách:</p><ul class="fd-begin"><li><button type="button" class="hv-btn hv-btn--go" data-card-go="setup">Lập trại</button><span>Khai mấy khu, mỗi khu mấy tổ.</span></li><li><button type="button" class="hv-btn" data-card-go="pick">Đưa bản ghi vào</button><span>Đã có thẻ nhớ: chọn cả thư mục, trang tự nhận tổ và giờ ghi.</span></li><li><button type="button" class="hv-btn" data-book-open>Mở sổ đã lưu</button><span>Chuyển từ máy khác sang.</span></li>${app.server ? '' : '<li><button type="button" class="hv-btn" data-trial-on>Mượn trại thử</button><span>Chưa có gì để đưa vào: mười hai tổ có số đo thật, bấm nút nào cũng được.</span></li>'}</ul></li>`,
    );
    if (own) {
      const old = app.backup() ? Math.floor((new Date(today()) - new Date(app.backup())) / DAY) : null,
        much = !trying() && rows.reduce((n, r) => n + r.hive.entries.length, 0) > 40,
        late =
          !much || (old != null && old < 7) ? '' : old == null ? 'chưa sao lưu lần nào' : `sao lưu ${old} ngày trước`; // said outside the fold too
      $('[data-more] summary', box).textContent = `Việc khác${late ? `: sổ ${late}` : ''}`;
      $('[data-book-save]', box).textContent = `Sao lưu sổ${late ? ` (${late.replace('sao lưu ', '')})` : ''}`;
    }
    html(
      rest,
      `${own ? schedule() : ''}${fold('native', 'ong nội, mở theo lịch')}${fold('rest', 'vừa bị xáo động, đèn nghỉ một ngày')}${fold('none', 'chưa đủ bản ghi')}${fold('ok', 'chưa cần mở')}`,
    );
    tags.forEach((t, i) => {
      const r = drawn[i];
      html(
        t,
        !r || !(walking ? way.includes(r) : asks(r))
          ? ''
          : `<span data-st="${r.state}">${walking ? `<b>${way.indexOf(r) + 1}</b>` : ''}<i><em>${esc(kindOf(r.name))}</em>${esc(r.name.slice(kindOf(r.name).length))}</i></span>`,
      );
    });
    signs.forEach((t, k) => html(t, zones[k] ? `<span>${esc(zones[k])}</span>` : ''));
    ground();
    yard.with(paint);
    tellScore();
    K.visit?.refresh();
    K.card?.refresh();
  }
  function drawLot() {
    const some = forLot(rows),
      r = some[Math.floor(Math.random() * some.length)];
    if (!r) return;
    r.hive.lot = today();
    walking = true;
    app.save(r.hive);
  }
  /** What stands before the number or the word that tells a hive from the next: "Tổ 12", "thùng số 7", "Đàn 3". Where room is short only the rest is shown. */
  const kindOf = (name) => /^(?:(?:tổ|thùng|đàn|hộp|số)\s+)+(?=\S)/i.exec(name)?.[0] ?? '';
  /** The ring round a hive says what to do, not what its sound is like: one whose day has come is to be opened, whatever its lamp. */
  const ring = (r) => (r.wait ? 'none' : r.due ? 'alarm' : r.deaf ? 'watch' : r.state);
  /** One's own yard from above, drawn flat: it stands where the 3D yard is not here yet, or cannot be. */
  function ground() {
    plan.hidden = farm !== 'own';
    if (plan.hidden) return;
    plan.toggleAttribute('data-few', rows.length <= 24); // room for larger squares
    const hive_ = (r) =>
      `<button type="button" data-visit-go="${esc(r.id)}" data-st="${ring(r)}" aria-label="${esc(r.name)}, đèn ${LAMP[r.state].toLowerCase()}${r.wait ? ', chờ ngày hẹn' : r.due ? ', tới hẹn xem lại' : ''}">${esc(r.name.slice(kindOf(r.name).length).slice(0, 5))}</button>`;
    html(
      plan,
      rows.length
        ? (zones.length ? zones : [''])
            .map((z) => {
              const here = rows.filter((r) => !zones.length || r.zone === z);
              return `<div data-st="${['alarm', 'watch'].find((k) => here.some((r) => ring(r) === k)) || 'none'}">${z ? `<b>${esc(z)}</b>` : ''}<p>${here.map(hive_).join('')}</p></div>`;
            })
            .join('')
        : '<p class="fd-plan__none">Trại của bạn sẽ hiện ở đây.</p>',
    );
  }
  const plain = () =>
    drawn.map((r) => ({
      state: ring(r),
      zone: Math.max(0, zones.indexOf(r.zone)),
      still: !!r.hush, // no bees at its door
    }));
  const paint = (s) => {
    s.set(rows.length ? plain() : [{ state: 'none' }], zones);
    s.route(
      walking
        ? turns()
            .map((r) => drawn.indexOf(r))
            .filter((i) => i >= 0)
        : [],
    );
  };
  /** The camera goes to a hive, to a zone, or back to the whole yard. */
  function look(to) {
    whole.hidden = to == null;
    yard.stage?.look(to);
  }
  app.rowsNow = () => rows;
  app.letter = () => letter(rows, turns(), farm !== 'own');
  /** The keeper's own yard comes forward: hives or recordings are being put into it. */
  app.own = () => {
    seen = true;
    if (farm === 'own') return;
    farm = 'own';
    walking = false;
    look(null);
    draw();
  };
  /** From anywhere on the page to one hive, opened; the yard on show changes when the hive is in the other one. */
  app.goVisit = (id, step = 1) => {
    let r = rows.find((x) => x.id === id);
    if (!r) {
      farm = farm === 'own' ? 'sample' : 'own';
      draw();
      r = rows.find((x) => x.id === id);
    }
    if (r) K.visit?.open(r, { scroll: true, step });
  };
  function tellScore() {
    const line = kept(app.hives().flatMap((h) => h.checks || []));
    score.textContent =
      farm !== 'own'
        ? ''
        : line
          ? `Ở trại của bạn: ${line}.`
          : 'Máy đúng hay sai ở trại của bạn, chỉ mở tổ mới biết. Mở xong, bấm điều bạn thấy ở mục “Mở tổ”; sổ sẽ đếm giúp.';
  }
  box.addEventListener('click', (ev) => {
    const b = ev.target.closest('button');
    if (!b) return;
    msg.textContent = '';
    if (b.dataset.farm) {
      farm = b.dataset.farm;
      look(null);
      draw();
    } else if (b.dataset.cardGo) K.card?.open(b.dataset.cardGo);
    else if ('trialOn' in b.dataset) K.tryOut();
    else if ('trialOff' in b.dataset) app.dropTrial();
    else if ('bookSave' in b.dataset) K.card?.save().then((t) => (msg.textContent = t));
    else if ('bookOpen' in b.dataset) K.card?.unpack((t) => (msg.textContent = t));
    else if ('lot' in b.dataset) drawLot();
    else if (b.dataset.visitGo) {
      const i = drawn.findIndex((r) => r.id === b.dataset.visitGo);
      look(i < 0 ? null : i);
      app.goVisit(b.dataset.visitGo, Number(b.dataset.visitStepTo) || 1);
    } else if (b === walkOn || 'turn' in b.dataset) {
      walking = b !== walkOn || !walking;
      regular = b !== walkOn;
      if (regular) $('[data-regular]', rest).open = false; // the round needs the room
      look(null);
      draw();
      list.parentElement.scrollTop = 0;
      if (regular && innerWidth < 1024) sum.scrollIntoView({ block: 'start' }); // on a phone the button lies below the list
    } else if (b.dataset.zone) look({ zone: Number(b.dataset.zone) });
    else if (b === whole) look(null);
    else if (b.dataset.openBook) app.openHive(b.dataset.openBook);
    else if (b.dataset.plan) {
      const r = rows.find((x) => x.id === b.dataset.plan),
        when = next($('[data-cal-time]')?.value);
      calendar(
        {
          title: BOOK[needOf(r)][1](inZone(r)),
          note: `${r.reason} ${r.how} Mở xong, vào Nghe Tổ bấm điều bạn thấy để sổ đếm máy đúng hay sai.`,
          at: when,
        },
        'nghe-to-hen',
      );
      msg.textContent = `Đã hẹn ${pad2(when[0].getHours())}:${pad2(when[0].getMinutes())} ngày ${pad2(when[0].getDate())}/${pad2(when[0].getMonth() + 1)}: ${BOOK[needOf(r)][1](inZone(r))}. Mở tệp vừa tải để thêm vào lịch của điện thoại.`;
    }
  });
  list.addEventListener('change', (ev) => {
    if (!ev.target.matches('[data-walk-from]') || !ev.target.value) return;
    leaves = ev.target.value;
    draw();
  });
  rest.addEventListener('change', (ev) => {
    if (!ev.target.matches('[data-every]')) return;
    K.setEvery(Number(ev.target.value));
    draw();
    $('[data-every]', rest)?.focus(); // the list was written anew under the hand
  });
  $('[data-today-send]').addEventListener('click', async () => {
    msg.textContent = await share(app.letter());
  });
  // on the station's own computer: a code that opens this very page on a phone of the same Wi-Fi
  $('[data-door-go]').addEventListener('click', async (ev) => {
    const go = ev.currentTarget,
      door = $('[data-door]');
    if (door.hidden) {
      const { drawn } = await import(at(D.files.qr));
      const ma = app.doorCode;
      door.innerHTML = `${drawn(`${app.door}/${ma ? `?ma=${ma}` : ''}`, 'Mã mở trang này trên điện thoại')}<p><b>Điện thoại cùng Wi-Fi: quét mã này là vào.</b> Hoặc gõ <b>${esc(app.door)}</b> vào trình duyệt${ma ? `, rồi nhập mã <b>${ma.slice(0, 3)} ${ma.slice(3)}</b>. Mỗi điện thoại chỉ nhập một lần` : ''}. Không mở được thì trong Tường lửa của Windows, cho phép Python.</p>`;
    }
    door.hidden = !door.hidden;
    go.setAttribute('aria-expanded', !door.hidden);
    if (!door.hidden) door.scrollIntoView({ block: 'nearest' });
  });
  box.addEventListener('click', async (ev) => {
    const what = ev.target.closest('[data-print]')?.dataset.print;
    if (!what) return;
    const p = await K.paper();
    if (what === 'list') await p.list(rows, turns());
    else if (what === 'sheet') await p.sheet();
    else msg.textContent = await p.labels(rows);
  });
  $('[data-lab-m]')?.addEventListener('input', () => {
    if (walking) draw();
  });
  document.addEventListener('click', (ev) => {
    if (ev.target.closest('[data-own-go]')) K.card?.open('pick'); // "put the whole card in", from anywhere on the page
    if (ev.target.closest('[data-visit-miss] [data-book-open]')) K.card?.unpack((t) => (msg.textContent = t));
  });
  /** Read aloud is what stands on the page, in the page's own order: the line of the day, then the list, every instruction once. */
  function inWords() {
    const parts =
      '.fd-walk__top label, .fd-group:not(.fd-walk__top), .fd-group span, .fd-walk__zone, .fd-row p:not(.fd-row__more)';
    return [sum, ...$$(parts, list)]
      .map((el) => {
        const own = el.matches('.fd-group, label')
            ? el.firstChild.textContent + (el.control?.value ?? '')
            : el.textContent,
          t = own.trim().replace(/\s*·\s*/g, ', ');
        return /[.?!]$/.test(t) ? t : `${t}.`;
      })
      .join(' ');
  }
  reader.ready(() => {
    speak.hidden = !reader.can();
  });
  speak.addEventListener('click', () => {
    if (reader.talking()) reader.stop();
    else reader.say(inWords());
  });
  const host = $('[data-yard3d]', box),
    yard = lazy3d(host, (S) =>
      S.mountYard(host, {
        base,
        tag,
        hives: plain(),
        zones,
        tags,
        signs,
        el: 0.56,
        az: 0.18,
        max: most,
        safe: () => [0, 0, host.clientWidth, host.clientHeight - 56],
        onPick: (i) => {
          if (!drawn[i]) return;
          look(i);
          const el = list.querySelector(`[data-id="${CSS.escape(drawn[i].id)}"]`);
          if (el) {
            el.scrollIntoView({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' });
            el.animate?.(
              [
                { outline: '3px solid #fff', outlineOffset: '-3px' },
                { outline: '3px solid transparent', outlineOffset: '-3px' },
              ],
              { duration: 1100 },
            );
          } else K.visit?.open(drawn[i]);
        },
      }),
    );
  $('.fd-mine a').addEventListener('click', () => app.own()); // the line speaks of his own yard, so the list below does too
  document.addEventListener('nghe-to:book', () => {
    if (app.hives().length && !seen) {
      farm = 'own';
      seen = true;
    }
    draw();
  }); // the first hive of one's own brings its list forward, once
  draw();
  setInterval(() => {
    if (farm === 'own' && !document.hidden) draw();
  }, 60e3);
  /** The hives of the round as the yard stands now. */
  function turns() {
    return round(rows, zones, regular);
  }
}
