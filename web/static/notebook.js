// Nghe Tổ, the page of one hive: its lamp from the first day until now, why, what to do, and what the keeper found when he opened it.

const TRIED = 30; // days: the oldest healthy sound in the data (scripts/experiments/healthy_sound_age.py)

export function start(app, K) {
  const { R, $, esc, stamp, wall, KEY, monitorLocal } = app,
    {
      DAY,
      HOUR,
      LAMP,
      FACT,
      DO,
      first,
      needOf,
      askOf,
      html,
      readAt,
      bars,
      deeds,
      squeeze,
      reasonAt,
      FOUND,
      lostQueen,
      today,
      stateOf,
      dayOf,
      inZone,
    } = K;
  function found(h, what, { way = 0, again = '', ask = '', well = false } = {}) {
    const s = stateOf(h),
      yard = { alarm: 0, watch: 0, ok: 0, none: 0 };
    for (const x of app.hives()) yard[x === h ? s.state : stateOf(x).state]++;
    (h.checks ??= []).push({
      t: app.B.localTime(Date.now()),
      found: what,
      st: s.hush ? 'hush' : s.state,
      score: s.mon.score ?? null,
      yard, // how many hives stood under each lamp: without it nobody can say how much the lamps miss (docs/thu_o_trai.md)
      ...(h.lot === today() ? { pick: 1 } : {}), // drawn by lot, not by its lamp
      ...(again ? { way, again, ask } : {}), // the day to look again, and what for
      ...(well ? { well: 1 } : {}), // its healthy sound is taken from now on
    });
    if (well) for (const e of h.entries) e.mark = false;
    app.save(h);
    app.tellStation?.();
  }
  /** What else was done to one hive or to many (WORKS in src/beehive/keeper.py): into their notebooks, with the day of the next look; the healthy
   *  sound goes where it is now another colony's, or another place's. */
  function did(hives, what) {
    const w = K.WORKS[what],
      t = app.B.localTime(Date.now()),
      day = new Date();
    day.setDate(day.getDate() + w.days);
    for (const h of hives) {
      const s = stateOf(h);
      (h.checks ??= []).push({
        t,
        found: what,
        st: needOf(s) === 'hush' ? 'hush' : s.state,
        score: s.mon.score ?? null,
        ...(w.days ? { way: 0, again: app.B.localTime(day.getTime()).slice(0, 10), ask: w.ask } : {}),
      });
      if (!w.anew) continue;
      for (const e of h.entries) e.mark = false;
      h.told = 'ok';
    }
    app.save(hives.length === 1 ? hives[0] : null);
    app.redraw();
    app.tellStation?.();
  }
  /** Another microphone, or another place for it, hears another sound: the healthy sound of before says nothing any more.
   *  Only then. After an inspection the first healthy sound stays (docs/phan_bien.md, question 28). */
  function startAgain(h) {
    for (const e of h.entries) e.mark = false;
    h.told = 'ok';
    app.save(h);
    app.redraw();
  }
  /** The only honest measure of "right": the lamp against what the keeper found when he opened. */
  function kept(all_) {
    const list = all_.filter((c) => !app.B.isWork(c)), // taking honey says nothing of what the lamp was worth
      still = list.filter((c) => c.st === 'hush' && c.found !== 'unsure'), // not a call about the queen: counted by itself
      gone = still.filter((c) => c.found === 'empty').length,
      all = list.filter((c) => !['unsure', 'empty'].includes(c.found) && c.st !== 'none' && c.st !== 'hush'),
      warned = all.filter((c) => c.st !== 'ok'),
      hit = warned.filter(lostQueen).length,
      ill = all.filter((c) => ['brood', 'mite', 'dead'].includes(c.found)).length,
      quiet = all.filter((c) => c.st === 'ok'),
      miss = quiet.filter(lostQueen).length;
    const silent = still.length ? `báo im tiếng ${still.length} lần, ${gone} lần đúng là thùng trống` : '';
    return all.length
      ? `${silent ? `${silent}; ` : ''}${warned.length ? `mở theo lời nhắc ${warned.length} lần, đúng ${hit} lần` : 'chưa lần nào mở theo lời nhắc'}${quiet.length ? `; mở khi đèn xanh ${quiet.length} lần, ${miss ? `${miss} lần máy để sót` : 'không sót lần nào'}` : ''}${ill ? `; ${ill} lần thấy bệnh, loại máy chưa nghe ra` : ''}`
      : silent;
  }
  function notebook() {
    const box = $('[data-lampday]');
    if (!box) return;
    let h = null, // a hive of the keeper's
      d = null, // or a sample notebook
      shown = '', // the hive whose page was painted last
      sure = ''; // what the keeper is being asked to confirm: 'gone', the whole hive; 'micro', its healthy sound
    box.innerHTML = `<div data-one-say></div><div class="fd-one__line" data-one-line hidden><p class="hv-block__t">Đèn của tổ từ đầu tới giờ</p><div class="fd-play__line"><div class="fd-track" data-one-track aria-hidden="true"></div><input type="range" data-one-range aria-label="Thời điểm xem sổ"><div class="fd-play__days" data-one-days aria-hidden="true"></div></div><p class="hv-hint" data-one-log></p></div><div data-one-rest></div>`;
    const say = $('[data-one-say]', box),
      line = $('[data-one-line]', box),
      track = $('[data-one-track]', box),
      range = $('[data-one-range]', box),
      log = $('[data-one-log]', box),
      rest = $('[data-one-rest]', box);
    new ResizeObserver(() => squeeze(track)).observe(track);
    const words = (r) =>
      `<div class="fd-one__lamp" data-st="${r.state}"><i class="fd-lamp"></i><div><p>${esc(r.name)}</p><p class="fd-one__t">${esc(r.title)}</p></div></div>
      <dl class="fd-means">${r.reason ? `<div><dt>Vì sao</dt><dd>${esc(r.reason)}</dd></div>` : ''}<div><dt>Làm gì</dt><dd>${esc(r.how)}</dd></div></dl>`;
    /** The bar of lamps between two moments, days written under it. */
    function draw(t0, t1, state, over = '') {
      if (t1 - t0 < DAY) t0 = t1 - DAY;
      html(track, bars(t0, t1, state) + over);
      const step =
        Math.max(
          1,
          Math.ceil((t1 - t0) / DAY / Math.min(7, Math.max(2, Math.floor((track.clientWidth || 300) / 66)))),
        ) * DAY; // as many dates as the line has room for
      let days = '';
      for (let t = Math.ceil(t0 / DAY) * DAY; t <= t1; t += step)
        days += `<span style="left:clamp(21px, ${(((t - t0) / (t1 - t0)) * 100).toFixed(2)}%, 100% - 21px)">${stamp(t).slice(0, 5)}</span>`; // half a date in from either end
      html($('[data-one-days]', box), days);
      squeeze(track);
      return [t0, t1];
    }
    function paint() {
      if (d) {
        const ms = wall(d.entries[d.at].t),
          r = readAt(d, ms);
        html(
          say,
          words({
            state: r.state,
            name: `${d.name}, dữ liệu thật`,
            title: r.state === 'none' ? 'Chưa đủ bản ghi' : first(DO[r.state][0]),
            reason: reasonAt(d, r),
            how: r.state === 'none' ? `Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.` : DO[r.state][1],
          }),
        );
        line.hidden = false;
        const [t0, t1] = draw(
          d.line[0].ms,
          wall(d.demo.to),
          (t) => readAt(d, t).state,
          deeds(d, d.line[0].ms, wall(d.demo.to)),
        );
        range.hidden = false;
        range.min = t0;
        range.max = t1;
        range.step = HOUR;
        range.value = ms;
        range.setAttribute('aria-valuetext', `${stamp(ms)}, đèn ${LAMP[r.state].toLowerCase()}`);
        html(log, `Kéo để xem lúc khác. Lúc <b>${stamp(ms)}</b> sổ nuôi thật ghi: <b>${FACT[r.fact] || ''}</b>.`);
        html(
          rest,
          '<p class="hv-hint">Đây là sổ mẫu của một tổ thật, để xem đèn chạy thế nào. Bấm “Thêm tổ” để mở sổ cho tổ của bạn; sổ nằm trong máy này, không cần tài khoản.</p>',
        );
        return;
      }
      const s = stateOf(h),
        all = h.entries.slice().sort((a, b) => wall(b.t) - wall(a.t)),
        marks = all.filter((e) => e.mark).length,
        since = marks ? wall(all.find((e) => e.mark).t) : Infinity, // the healthy sound that the lamps of now are held against
        age = marks ? Math.floor((wall(all[0].t) - since) / DAY) : 0,
        fromStation = h.id.startsWith('tram:'), // its notebook is the station's: what is changed here would be gone with the next recording
        // without a healthy sound the rule counts nothing yet; the keeper still wants to see what he has brought
        lately = marks
          ? s.mon.recordings || 0
          : app.B.counting(h).filter((e) => e.score_raw != null && wall(e.t) > wall(all[0].t) - R.monitor_hours * HOUR)
              .length,
        done = h.checks || [], // all that was written of it
        c = done.filter((x) => !app.B.isWork(x)), // the times somebody looked into it
        score = kept(c),
        queen = done.filter((x) => x.found === 'requeened' || !app.B.isWork(x)),
        after = queen.slice(queen.map((x) => lostQueen(x) || x.found === 'requeened').lastIndexOf(true) + 1), // the openings since the last queen trouble, or since she was changed
        calm = after.at(-1)?.found === 'queen',
        reds = after.filter((x) => x.st === 'alarm' && wall(x.t) > since).slice(-2),
        // eggs again after queen trouble: the sound comes back later than the queen, at one hive the lamp was lit until the fifth day (question 28)
        healing =
          calm &&
          after.length < queen.length &&
          reds.at(-1)?.found === 'queen' &&
          wall(reds.at(-1).t) - wall(after.find((x) => x.found === 'queen').t) <= 7 * DAY,
        twice = calm && !healing && reds.length === 2 && reds.every((x) => x.found === 'queen'), // wrong twice running: then the healthy sound itself is in doubt (rounds 34 to 36)
        unfolded = (shown === h.id && $('.fd-one__recs', rest)?.open) || !!sure; // painting again must not fold what the keeper has opened, nor hide a question
      shown = h.id;
      const { title, how, due, wait } = askOf(h, s);
      html(say, words({ state: s.state, name: inZone(h), title, reason: s.reason || '', how }));
      const lamps = h.bee
        ? []
        : monitorLocal(app.B.counting(h)).series.map((x) => ({
            ms: wall(x.t),
            state: x.recordings < R.monitor_min_recordings ? 'none' : KEY[x.level],
          }));
      line.hidden = lamps.length < 2;
      range.hidden = true;
      if (lamps.length > 1)
        draw(lamps[0].ms, lamps.at(-1).ms + HOUR, (t) => {
          let i = lamps.length - 1;
          while (i >= 0 && lamps[i].ms > t) i--;
          return i >= 0 && t - lamps[i].ms < 6 * HOUR ? lamps[i].state : 'none';
        });
      html(log, '');
      html(
        rest,
        `<dl class="hv-facts"><div><dt>Bản ghi 24 giờ cuối</dt><dd>${lately}<span> bản, cần ${R.monitor_min_recordings}</span></dd></div><div><dt>Tiếng lúc khỏe</dt><dd>${marks}<span> bản, ${marks < R.mark_hours ? `cần đủ ${R.mark_hours}` : 'đủ rồi'}</span></dd></div><div><dt>Bản ghi cuối</dt><dd>${all[0] ? stamp(all[0].t) : '–'}</dd></div></dl>
        ${age > TRIED ? `<p class="hv-hint">Tiếng lúc khỏe đã ${age} ngày. Nhóm mới thử tới ${TRIED} ngày; lâu hơn thì chưa ai biết đèn còn đúng tới đâu, nên vẫn mở tổ theo lịch.</p>` : ''}
        <div class="fd-one__do"><button type="button" class="hv-btn hv-btn--go" data-one-visit="1">Mở tổ ra xem</button><button type="button" class="hv-btn" data-one-visit="4">Đã mở, ghi điều thấy</button><button type="button" class="hv-btn" data-one-work>Ghi việc vừa làm</button></div>
        ${s.checked?.again && !due && !wait ? `<p class="hv-hint"><b>Hẹn xem lại ${dayOf(s.checked.again)}:</b> ${esc(s.checked.ask)}</p>` : ''}
        ${
          done.length
            ? `<div class="hv-block"><p class="hv-block__t">Những lần đã mở, những việc đã làm</p><ul class="fd-one__log">${done
                .slice(-4)
                .reverse()
                .map(
                  (x) =>
                    `<li><i class="fd-lamp" data-st="${x.st === 'hush' ? 'alarm' : x.st}"></i><span>${stamp(x.t)}</span><b>${FOUND[x.found]}${x.well ? ', lấy tiếng khỏe từ đó' : ''}</b></li>`,
                )
                .join('')}</ul>${score ? `<p class="hv-hint">Ở tổ này: ${score}.</p>` : ''}${
                twice
                  ? `<p class="hv-hint" data-one-twice><b>Hai lần đỏ gần nhất, mở ra tổ đều khỏe.</b> Đàn mới nhận chúa trong tuần thì cứ chờ. Không phải thì xem lưới micro có bị keo bịt không, chỗ đặt có ồn không. Rồi nhớ lại lúc ghi tiếng khỏe: có mưa to, có máy nổ hay loa chạy gần, hay chưa đủ ${R.mark_hours} bản? Có thì ${fromStation ? 'xóa các tệp trong thư mục “khoe” của tổ rồi ghi lại' : '<button type="button" class="fd-link" data-one-micro="ask">ghi lại tiếng khỏe</button>'}. Không thì giữ nguyên.</p>`
                  : healing
                    ? '<p class="hv-hint" data-one-healing><b>Vừa có chúa mới, đèn còn đỏ thêm vài ngày là thường.</b> Tiếng về lại như cũ chậm hơn đàn: ở một tổ thật, đèn còn sáng tới ngày thứ năm sau khi đàn nhận chúa. Đã thấy trứng thì cứ chờ, đừng ghi lại tiếng khỏe.</p>'
                    : ''
              }</div>`
            : ''
        }
        <details class="fd-one__recs"${unfolded || (all.length && all.length < 4) ? ' open' : ''}><summary>${all.length} bản ghi trong sổ</summary><ul>${all
          .slice(0, 60)
          .map((e) =>
            fromStation
              ? `<li><span>${stamp(e.t)}</span>${e.mark ? '<b>Lúc khỏe</b>' : ''}</li>`
              : `<li><span>${stamp(e.t)}</span><button type="button" class="hv-btn hv-btn--sm" data-one-mark="${esc(e.id)}" aria-pressed="${!!e.mark}">Lúc khỏe</button><button type="button" class="hv-btn hv-btn--sm" data-one-del="${esc(e.id)}" aria-label="Xóa bản ghi ${stamp(e.t)}">Xóa</button></li>`,
          )
          .join(
            '',
          )}</ul>${all.length > 60 ? `<p class="hv-hint">Còn ${all.length - 60} bản cũ hơn, xem ở <a href="#vi-du">phần kỹ thuật</a>.</p>` : ''}
          ${fromStation ? '<p class="hv-hint">Tổ này do trạm nghe. Đổi sang micro loại khác thì thay các tệp trong thư mục “khoe” của tổ; cùng loại, đúng chỗ cũ thì để nguyên.</p>' : ''}
          <div class="fd-one__do">${
            sure === 'gone'
              ? `<span>Xóa ${esc(h.name)} cùng ${all.length} bản ghi?</span><button type="button" class="hv-btn hv-btn--sm" data-one-gone="yes">Xóa</button><button type="button" class="hv-btn hv-btn--sm" data-one-gone="no">Giữ lại</button>`
              : sure === 'micro'
                ? '<span>Chỉ làm khi đã đổi sang micro loại khác, đã dời chỗ micro, hoặc tiếng khỏe cũ ghi lúc mưa gió, có máy nổ, loa chạy gần. Thay micro cùng loại, đúng chỗ cũ thì giữ nguyên. Bỏ tiếng cũ, ghi lại như một tổ mới?</span><button type="button" class="hv-btn hv-btn--sm" data-one-micro="yes">Bỏ tiếng cũ</button><button type="button" class="hv-btn hv-btn--sm" data-one-micro="no">Giữ lại</button>'
                : `<button type="button" class="hv-btn hv-btn--sm" data-one-csv>Tải sổ ra tệp</button>${marks && !fromStation ? '<button type="button" class="hv-btn hv-btn--sm" data-one-micro="ask">Ghi lại tiếng khỏe</button>' : ''}<button type="button" class="hv-btn hv-btn--sm" data-one-gone="ask">Xóa tổ này</button>`
          }</div></details>`,
      );
    }
    document.addEventListener('nghe-to:day', (ev) => {
      if (h !== ev.detail.hive) sure = '';
      h = ev.detail.hive;
      d = ev.detail.demo;
      if (h || d) paint();
    });
    range.addEventListener('input', () => app.moveDemo(Number(range.value)));
    box.addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b || !h) return;
      const k = b.dataset;
      if (k.oneVisit) app.goVisit(h.id, Number(k.oneVisit));
      else if ('oneWork' in k) K.card?.open('work', h.id);
      else if (k.oneMark) app.toggleMark(h, k.oneMark);
      else if (k.oneDel) app.removeEntry(h, k.oneDel);
      else if ('oneCsv' in k) app.saveCsv(h);
      else if (k.oneGone === 'yes') app.removeHive(h);
      else if (k.oneMicro === 'yes') {
        sure = '';
        startAgain(h);
      } else if (k.oneGone || k.oneMicro) {
        sure = k.oneGone === 'ask' ? 'gone' : k.oneMicro === 'ask' ? 'micro' : '';
        paint();
        $(sure ? `[data-one-${sure}="no"]` : `[data-one-${k.oneGone ? 'gone' : 'micro'}="ask"]`, rest)?.focus(); // the button that was pressed is no longer there
      }
    });
    app.redraw();
  }
  notebook();
  return { found, did, kept };
}
