// Nghe Tổ, the keeper's part: the hive in 3D driven by one real hive, today's list, the reminders,
// the score a keeper keeps at his own yard, and the hours saved.
//
// app.js starts this file and hands over what it shares: the page's data, the notebook, the day's rule.
// The numbers shown here come from there or from the page's own data attributes; none is written in this file.

const DAY = 24 * 3600e3,
  HOUR = 3600e3;
const RANK = { alarm: 0, watch: 1, none: 2, ok: 3 };
const DO = {
  alarm: ['Mở ra xem', 'Trong 1-2 ngày tới. Tìm ong chúa, trứng mới, mũ chúa.'],
  watch: ['Ghi âm thêm', 'Tiếng đã lệch so với lúc khỏe. Ghi thêm 1-2 ngày; đèn chuyển đỏ thì mở.'],
  ok: ['Chưa cần mở', 'Tiếng vẫn giống lúc khỏe. Giữ lịch mở định kỳ.'],
};
const LAMP = { alarm: 'Đỏ', watch: 'Vàng', ok: 'Xanh', none: 'Chưa sáng' };
const FACT = { 0: 'chúa còn trong tổ', 1: 'đã mất chúa', 2: 'đã thả chúa mới, đàn chưa nhận', 3: 'đàn đã nhận chúa mới' };
const trouble = (status) => status === 1 || status === 2;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const touch = matchMedia('(pointer: coarse)').matches;
const thin = !!navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));

const two = (n) => String(n).padStart(2, '0');
const clock = (x) => `${x.getFullYear()}${two(x.getMonth() + 1)}${two(x.getDate())}T${two(x.getHours())}${two(x.getMinutes())}00`;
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

export function start(app) {
  const { D, R, $, $$, esc, num, stamp, wall, pad2, KEY, demos, monitorLocal, at } = app;
  const html = (el, s) => {
    if (el && el.dataset.was !== s) {
      el.innerHTML = s;
      el.dataset.was = s;
    }
  }; // touch the page only when something changed

  // ================================================================ the four real hives, hour by hour
  for (const d of demos) {
    d.line = (d.whole ??= monitorLocal(d.entries).series).map((s) => ({
      ...s,
      ms: wall(s.t),
      state: s.recordings < R.monitor_min_recordings ? 'none' : KEY[s.level],
    }));
    d.marks = d.entries.filter((e) => e.mark).length;
    d.log = d.demo.t.map((t, i) => [wall(t), d.demo.status[i]]);
    d.lost = wall(d.demo.events.find((e) => e.kind === 'queen_removed').t);
  }
  /** What the lamp showed at a moment, and what the keeper's log says was true. */
  function readAt(d, ms) {
    let s = null;
    for (const x of d.line) {
      if (x.ms > ms) break;
      s = x;
    }
    let fact = null;
    for (const [t, v] of d.log) {
      if (t > ms) break;
      fact = v;
    }
    if (fact != null && ms >= d.lost && fact === 0) fact = 1;
    const fresh = s && ms - s.ms < 6 * HOUR;
    return { state: fresh ? s.state : 'none', day: fresh ? s.day : null, recordings: fresh ? s.recordings : 0, fact };
  }

  // ================================================================ 3D: fetched when it is about to be seen
  let lib = null;
  const scenes = () => (lib ??= import(at(D.files.scenes)));
  const base = new URL('hive/', document.baseURI).href,
    tag = D.files.hive;
  function lazy3d(host, make, { fallback } = {}) {
    if (!host) return { with() {} };
    let stage = null,
      busy = false,
      wants = [];
    const open = async () => {
      if (stage || busy) return;
      busy = true;
      try {
        const S = await scenes();
        if (!S.canDraw()) throw new Error('no graphics');
        stage = await make(S);
        host.dataset.live = '';
        for (const f of wants) f(stage);
        stage.on('lost', () => {
          shut();
        });
      } catch (e) {
        host.dataset.flat = '';
        fallback?.(e);
      }
      busy = false;
    };
    const shut = () => {
      if (!stage) return;
      stage.close();
      stage = null;
      delete host.dataset.live;
    };
    const near = new IntersectionObserver(
        (e) => {
          if (e.at(-1).isIntersecting) open();
        },
        { rootMargin: '50% 0px' },
      ),
      far = new IntersectionObserver(
        (e) => {
          if (!e.at(-1).isIntersecting && touch) shut();
        },
        { rootMargin: '220% 0px' },
      ); // a phone keeps one scene at a time
    if (thin) {
      // a slow or metered line: the picture stands, the model waits for a tap
      const b = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'hv-btn fd-load',
        textContent: 'Xem mô hình 3D (1,7 MB)',
      });
      host.append(b);
      b.addEventListener('click', () => {
        b.remove();
        near.observe(host);
      });
    } else (window.requestIdleCallback || setTimeout)(() => near.observe(host), { timeout: 1200 });
    far.observe(host);
    return {
      with(f) {
        wants = [f, ...wants.filter((x) => x !== f)];
        if (stage) f(stage);
      },
      get stage() {
        return stage;
      },
    };
  }

  // ================================================================ hero: one hive, nine days, one lamp
  function hero() {
    const box = $('[data-hive3d]'),
      play = $('[data-play]');
    if (!box || !play) return;
    const d = demos.find((x) => x.demo.id === D.demo),
      range = $('[data-play-range]'),
      track = $('[data-play-track]'),
      run = $('[data-play-run]'),
      sound = $('[data-play-sound]'),
      note = $('.fd-play__note'),
      noteText = note.textContent;
    const t0 = d.lost - 15 * HOUR,
      t1 = Math.min(d.lost + 9.5 * DAY, d.line.at(-1).ms),
      place = (ms) => `${(((ms - t0) / (t1 - t0)) * 100).toFixed(2)}%`;
    range.min = 0;
    range.max = Math.round((t1 - t0) / HOUR);
    range.step = 1;
    let bars = '',
      from = t0,
      was = readAt(d, t0).state;
    for (let t = t0 + HOUR; t <= t1; t += HOUR) {
      const s = readAt(d, t).state;
      if (s !== was || t + HOUR > t1) {
        bars += `<i data-st="${was}" style="left:${place(from)};width:${(((t - from) / (t1 - t0)) * 100).toFixed(2)}%"></i>`;
        from = t;
        was = s;
      }
    }
    const names = { queen_removed: 'Bắt chúa', queen_introduced: 'Thả chúa mới', queen_accepted: 'Đàn nhận chúa' };
    track.innerHTML =
      bars +
      d.demo.events
        .filter((e) => wall(e.t) < t1)
        .map(
          (e) =>
            `<b style="left:${place(wall(e.t))}" data-t="${names[e.kind]}" data-s="${{ queen_removed: 'Bắt chúa', queen_introduced: 'Thả mới', queen_accepted: 'Đàn nhận' }[e.kind]}"${wall(e.t) > t0 + 0.72 * (t1 - t0) ? ' data-edge="r"' : ''}></b>`,
        )
        .join('');
    let days = '';
    for (let t = Math.ceil(t0 / DAY) * DAY; t < t1; t += DAY) days += `<span style="left:${place(t)}">${stamp(t).slice(0, 5)}</span>`;
    $('[data-play-days]').innerHTML = days;
    const thinDays = () => {
      const w = track.clientWidth,
        all = $$('[data-play-days] span'),
        step = Math.max(1, Math.ceil((all.length * 46) / Math.max(w, 1)));
      all.forEach((s, i) => {
        s.hidden = i % step !== 0;
        s.style.display = i % step ? 'none' : '';
      });
      track.classList.toggle('is-tight', w < 520);
    };
    thinDays();
    new ResizeObserver(thinDays).observe(track);

    let at_ = 0,
      live = null,
      playing = false,
      last = 0,
      frac = 0,
      mark = null;
    const say = $('[data-play-say]'),
      when = $('[data-play-at]');
    function show(h) {
      at_ = Math.max(0, Math.min(Number(range.max), Math.round(h)));
      range.value = at_;
      const ms = t0 + at_ * HOUR,
        r = readAt(d, ms),
        after = Math.round((ms - d.lost) / HOUR),
        word = r.state === 'none' ? 'Chưa đủ bản ghi' : DO[r.state][0];
      when.textContent = stamp(ms);
      say.dataset.st = r.state;
      const where =
        after < 0
          ? `Trước khi bắt chúa ${-after} giờ`
          : after < 1
            ? 'Vừa bắt chúa ra'
            : after < 48
              ? `${after} giờ sau khi bắt chúa`
              : `${Math.floor(after / 24)} ngày sau khi bắt chúa`;
      html(say, `<i class="fd-lamp"></i><b>${LAMP[r.state]}: ${word.toLowerCase()}</b><span>${where}; ${r.fact == null ? '' : FACT[r.fact]}</span>`);
      range.setAttribute('aria-valuetext', `${stamp(ms)}, đèn ${LAMP[r.state].toLowerCase()}, ${where}`);
      box.dataset.lamp = r.state;
      if (live) {
        live.lamp(r.state);
        live.queen(r.fact !== 1);
        live.mood(r.day == null ? 0.2 : Math.max(0, Math.min(1, (r.day + 0.02) / 0.36)));
      }
      if (mark) mark(r);
      if (voice.on) voice.tune(r.fact);
    }
    const tick = (now) => {
      if (!playing) return;
      frac += (Math.min(now - last, 100) / 1000) * 5;
      last = now;
      if (frac >= 1) {
        const n = Math.floor(frac);
        frac -= n;
        if (at_ + n >= Number(range.max)) {
          show(Number(range.max));
          go(false);
          return;
        }
        show(at_ + n);
      }
      requestAnimationFrame(tick);
    }; // five hours of the hive in one second
    function go(on) {
      if (on && at_ >= Number(range.max)) show(0);
      playing = on;
      run.setAttribute('aria-pressed', String(on));
      run.textContent = on ? 'Dừng' : 'Chạy';
      if (on) {
        last = performance.now();
        requestAnimationFrame(tick);
      }
    }
    range.addEventListener('input', () => {
      go(false);
      show(Number(range.value));
    });
    run.addEventListener('click', () => go(!playing));

    // the hive's own sound for the same moment
    const voice = {
      on: false,
      el: null,
      fact: null,
      tune(f) {
        const key = { 0: 'queenright0', 1: 'queenless1', 2: 'rejecting2', 3: 'queenright3' }[f ?? 0];
        if (key === this.fact) return;
        this.fact = key;
        const s = D.samples.find((x) => x.hive === d.demo.id && x.id.includes(key));
        if (!s) return;
        const next = new Audio(at(s.file));
        next.loop = true;
        next.volume = 0;
        const prev = this.el;
        this.el = next;
        next
          .play()
          .then(() => {
            let v = 0;
            const f2 = setInterval(() => {
              v = Math.min(1, v + 0.08);
              next.volume = v * 0.9;
              if (prev) prev.volume = Math.max(0, (1 - v) * 0.9);
              if (v >= 1) {
                clearInterval(f2);
                prev?.pause();
              }
            }, 40);
            note.textContent = `Đang phát tiếng thật của tổ ${d.demo.id}, ghi lúc ${stamp(s.time)}: ${FACT[f ?? 0]}.`;
          })
          .catch(() => {
            this.stop();
            note.textContent = 'Trình duyệt chưa cho phát tiếng. Bấm “Nghe tiếng tổ” lần nữa.';
          });
      },
      stop() {
        this.on = false;
        this.fact = null;
        this.el?.pause();
        this.el = null;
        sound.setAttribute('aria-pressed', 'false');
        sound.textContent = 'Nghe tiếng tổ';
        note.textContent = noteText;
      },
    };
    sound.addEventListener('click', () => {
      if (voice.on) {
        voice.stop();
        return;
      }
      voice.on = true;
      sound.setAttribute('aria-pressed', 'true');
      sound.textContent = 'Tắt tiếng';
      show(at_);
    });

    // the model
    const marks = Object.fromEntries($$('[data-mark3d]', box).map((el) => [el.dataset.mark3d, el])),
      views = $$('[data-go3d]', play),
      text = $('.fd-hero__text');
    const safe = () => {
      const b = box.getBoundingClientRect(),
        p = play.getBoundingClientRect(),
        t = text.getBoundingClientRect();
      return innerWidth >= 1024
        ? [Math.min(t.right - b.left + 12, b.width * 0.5), 8, b.width - Math.max(16, b.width * 0.03), p.top - b.top - 6]
        : [10, 6, b.width - 10, b.height * 0.93];
    };
    const pressed = (v) => {
      box.dataset.view = v;
      for (const b of views) b.setAttribute('aria-pressed', String(b.dataset.go3d === v));
      const fact = readAt(d, t0 + at_ * HOUR).fact;
      marks.queen.lastElementChild.textContent = fact === 1 ? 'Mất chúa' : fact === 2 ? 'Chúa mới' : 'Ong chúa';
      marks.queen.hidden = v !== 'queen';
      marks.lamp.hidden = v !== 'open' && v !== 'closed';
      marks.recorder.hidden = v !== 'open';
    };
    mark = () => pressed(live ? live.view : 'open');
    marks.recorder.dataset.side = 'left';
    let wish = 'open'; // the view asked for before the model was there
    play.toggleAttribute('data-flat', thin);
    const scene = lazy3d(box, (S) => S.mountHive(box, { base, tag, view: wish, state: readAt(d, t0).state, safe, marks }), {
      fallback: () => play.setAttribute('data-flat', ''),
    });
    scene.with((s) => {
      live = s;
      play.removeAttribute('data-flat');
      s.on('view', pressed);
      show(at_);
      pressed(s.view);
      if (!reduced && !started) {
        started = true;
        setTimeout(() => {
          if (!touched) go(true);
        }, 1600);
      }
    });
    let started = false,
      touched = false;
    for (const ev of ['pointerdown', 'keydown'])
      play.addEventListener(ev, () => {
        touched = true;
      });
    document.addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-go3d]');
      if (!b) return;
      const v = b.dataset.go3d;
      wish = v;
      if (live) live.go(v);
      else pressed(v);
    });
    new IntersectionObserver((e) => {
      if (!e.at(-1).isIntersecting) {
        if (playing) go(false);
        if (voice.on) voice.stop();
      }
    }).observe(play);
    show(reduced || thin ? Math.round((d.lost + DAY - t0) / HOUR) : 13);
    pressed('open');
  }

  // ================================================================ after the hive was opened: what the keeper found
  const FOUND = { queen: 'thấy chúa hoặc trứng mới', none: 'không thấy chúa', unsure: 'chưa rõ' };
  const lastDay = (h) => {
    const last = Math.max(...h.entries.map((e) => wall(e.t)));
    return h.entries.filter((e) => wall(e.t) > last - DAY && Number.isFinite(e.score_raw));
  };
  let remark = null; // the hive whose last day may become its new healthy sound
  function found(h, what) {
    const s = stateOf(h),
      d = new Date();
    (h.checks ??= []).push({
      t: `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}`,
      found: what,
      st: s.state,
      score: s.mon.score ?? null,
    });
    remark = what === 'queen' && h.entries.length && lastDay(h).length >= R.mark_min_recordings ? h.id : null;
    app.save();
  }
  function renew(h) {
    const fresh = new Set(lastDay(h).map((e) => e.id));
    for (const e of h.entries) e.mark = fresh.has(e.id);
    h.told = 'ok';
    remark = null;
    app.save();
    app.redraw();
    return fresh.size;
  }
  const askHTML = (id) =>
    remark === id
      ? '<p>Tổ đang khỏe. Dùng các bản ghi trong 24 giờ qua làm tiếng lúc khỏe mới?</p><div><button type="button" class="hv-btn hv-btn--go" data-remark="yes">Dùng làm mốc mới</button><button type="button" class="hv-btn" data-remark="no">Giữ mốc cũ</button></div>'
      : '<p>Bạn thấy gì khi mở tổ?</p><div><button type="button" class="hv-btn" data-found="queen">Thấy chúa hoặc trứng mới</button><button type="button" class="hv-btn" data-found="none">Không thấy chúa</button><button type="button" class="hv-btn" data-found="unsure">Chưa rõ</button></div>';
  /** The only honest measure of "right": the lamp against what the keeper found when he opened. */
  function kept(list) {
    const all = list.filter((c) => c.found !== 'unsure' && c.st !== 'none'),
      warned = all.filter((c) => c.st !== 'ok'),
      hit = warned.filter((c) => c.found === 'none').length,
      quiet = all.filter((c) => c.st === 'ok'),
      miss = quiet.filter((c) => c.found === 'none').length;
    return all.length
      ? `${warned.length ? `mở theo lời nhắc ${warned.length} lần, đúng ${hit} lần` : 'chưa lần nào mở theo lời nhắc'}${quiet.length ? `; mở khi đèn xanh ${quiet.length} lần, ${miss ? `${miss} lần máy để sót` : 'không sót lần nào'}` : ''}`
      : '';
  }
  function checks() {
    const box = $('[data-check]');
    if (!box) return;
    let h = null;
    const paint = () => {
      if (!h) {
        html(
          box,
          '<p class="fd-check__t">Sau khi mở tổ</p><p>Với tổ của bạn, mỗi lần mở xong hãy bấm một nút ở đây: thấy chúa, không thấy chúa, hay chưa rõ. Sổ sẽ đếm máy nhắc đúng mấy lần ở chính trại của bạn.</p>',
        );
        return;
      }
      const c = h.checks || [],
        line = kept(c);
      html(
        box,
        `<p class="fd-check__t">Đã mở ${esc(h.name)}?</p>${askHTML(h.id)}${line ? `<p>Ở tổ này: ${line}.</p>` : ''}${
          c.length
            ? `<ul>${c
                .slice(-4)
                .reverse()
                .map((x) => `<li>${stamp(x.t)}: đèn ${LAMP[x.st].toLowerCase()}, <b>${FOUND[x.found]}</b></li>`)
                .join('')}</ul>`
            : ''
        }`,
      );
    };
    document.addEventListener('nghe-to:day', (ev) => {
      h = ev.detail.hive;
      paint();
    });
    box.addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b || !h) return;
      if (b.dataset.found) found(h, b.dataset.found);
      else if (b.dataset.remark === 'yes') renew(h);
      else remark = null;
      paint();
    });
    app.redraw();
  }

  // ================================================================ today: which hive first
  function stateOf(h, now = Date.now()) {
    // a hive of the keeper's own notebook, in words he can act on
    const mon = monitorLocal(h.entries.map((e) => ({ t: e.t, score_raw: e.score_raw, mark: !!e.mark }))),
      last = h.entries.reduce((a, e) => Math.max(a, wall(e.t) || 0), 0),
      local = now - new Date(now).getTimezoneOffset() * 60e3,
      old = (local - last) / DAY;
    const checked = (h.checks || []).at(-1);
    if (mon.status === 'need_mark')
      return {
        state: 'none',
        mon,
        words: [
          'Ghi tiếng lúc khỏe',
          `Mở tổ thấy chúa và trứng mới thì đậy nắp, chờ ong yên lại, ghi ít nhất ${R.mark_min_recordings} bản và đánh dấu “Tổ đang khỏe”.`,
        ],
      };
    if (mon.status === 'need_recordings')
      return { state: 'none', mon, words: ['Ghi tiếng hôm nay', `Đã có tiếng lúc khỏe. Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.`] };
    if (old > 1.5) return { state: 'none', mon, words: ['Ghi lại hôm nay', `Bản cuối đã ${Math.round(old)} ngày trước, đèn cũ không còn đúng.`] };
    if (mon.recordings < R.monitor_min_recordings)
      return { state: 'none', mon, words: ['Ghi cho đủ', `24 giờ qua mới có ${mon.recordings} bản, cần ${R.monitor_min_recordings}.`] };
    const state = KEY[mon.status],
      [what, how] = DO[state];
    return {
      state,
      mon,
      checked,
      words: [
        what,
        mon.confident
          ? how
          : `${how} Chưa chắc: ${mon.mark_recordings < R.mark_min_recordings ? `tiếng lúc khỏe mới có ${mon.mark_recordings} bản` : 'điểm nằm sát vạch'}.`,
      ],
    };
  }
  // an appointment with a hive: what its button says, and what the calendar will say
  const BOOK = {
    alarm: ['Hẹn giờ mở', (n) => `Mở ${n}: tìm ong chúa, trứng mới, mũ chúa`],
    watch: ['Hẹn giờ ghi', (n) => `Ghi âm thêm ${n}`],
  };
  function today() {
    const box = $('[data-today]');
    if (!box) return;
    const list = $('[data-today-rows]'),
      sum = $('[data-today-sum]'),
      hourIn = $('[data-today-hour]'),
      whenBox = $('[data-today-when]'),
      whenAt = $('[data-today-at]'),
      msg = $('[data-today-msg]'),
      score = $('[data-score]'),
      tagBox = $('[data-yard-tags]'),
      speak = $('[data-today-say]');
    let farm = app.hives().length ? 'own' : 'sample',
      seen = farm === 'own',
      asking = null,
      rows = [];
    const tags = Array.from({ length: 12 }, () => {
      const t = document.createElement('div');
      t.className = 'fd-tag';
      t.setAttribute('data-out', '');
      tagBox.append(t);
      return t;
    });
    function sampleRows() {
      const h = Number(hourIn.value);
      return demos.map((d) => {
        const r = readAt(d, d.lost + h * HOUR),
          bad = trouble(r.fact),
          right = r.state === 'none' ? '' : r.state === 'ok' ? (bad ? 'Máy chưa nhận ra.' : 'Máy đúng.') : bad ? 'Máy nhắc đúng.' : 'Máy nhắc nhầm.';
        return {
          id: d.id,
          name: `Tổ ${d.demo.id}`,
          state: r.state,
          words:
            r.state === 'none'
              ? ['Chưa đủ bản ghi', `Lúc này máy mới có ${r.recordings} bản trong 24 giờ, cần ${R.monitor_min_recordings}.`]
              : [
                  DO[r.state][0],
                  d.marks < R.mark_min_recordings ? `${DO[r.state][1]} Chưa chắc: tiếng lúc khỏe mới có ${d.marks} bản.` : DO[r.state][1],
                ],
          score: r.day,
          truth: r.fact == null ? '' : `Sổ nuôi: <b>${FACT[r.fact]}</b>. ${right}`,
        };
      });
    }
    function ownRows() {
      return app.hives().map((h) => {
        const s = stateOf(h);
        return { id: h.id, name: h.name, state: s.state, words: s.words, score: s.mon.score, own: true, checked: (h.checks || []).at(-1) };
      });
    }
    function draw() {
      rows = farm === 'own' ? ownRows() : sampleRows();
      const order = rows.slice().sort((a, b) => RANK[a.state] - RANK[b.state] || (b.score ?? -9) - (a.score ?? -9)),
        n = (s) => rows.filter((r) => r.state === s).length;
      for (const b of $$('[data-farm]', box)) {
        const on = b.dataset.farm === farm;
        b.setAttribute('aria-pressed', String(on));
        if (b.dataset.farm === 'own') b.textContent = `Trại của tôi${app.hives().length ? ` (${app.hives().length})` : ''}`;
      }
      whenBox.hidden = farm === 'own';
      const h = Number(hourIn.value);
      whenAt.textContent =
        h < 0
          ? `${-h} giờ trước khi bắt chúa`
          : h === 0
            ? 'đúng lúc bắt chúa'
            : h < 48
              ? `${h} giờ sau khi bắt chúa`
              : `${Math.floor(h / 24)} ngày ${h % 24 ? `${h % 24} giờ ` : ''}sau khi bắt chúa`;
      hourIn.setAttribute('aria-valuetext', whenAt.textContent);
      sum.textContent = rows.length
        ? [
            n('alarm') && `${n('alarm')} tổ cần mở`,
            n('watch') && `${n('watch')} tổ ghi âm thêm`,
            n('none') && `${n('none')} tổ chưa đủ bản ghi`,
            n('ok') && `${n('ok')} tổ chưa cần mở`,
          ]
            .filter(Boolean)
            .join(', ')
            .replace(/^./, (c) => c.toUpperCase()) + '.'
        : 'Trại của bạn chưa có tổ nào.';
      html(
        list,
        rows.length
          ? order
              .map(
                (
                  r,
                ) => `<li class="fd-row" data-st="${r.state}" data-id="${esc(r.id)}"><i class="fd-lamp" role="img" aria-label="Đèn ${LAMP[r.state].toLowerCase()}"></i><div><p class="fd-row__name"><b>${esc(r.name)}</b></p><p class="fd-row__do">${esc(r.words[0])}</p><p class="fd-row__how">${esc(r.words[1])}</p>${r.truth ? `<p class="fd-row__truth">${r.truth}</p>` : ''}${r.checked ? `<p class="fd-row__truth">Mở lần cuối ${stamp(r.checked.t)}: <b>${FOUND[r.checked.found]}</b>.</p>` : ''}</div>
        <div class="fd-row__act">${r.own ? `<button type="button" class="hv-btn" data-opened="${esc(r.id)}" aria-expanded="${asking === r.id}">Đã mở tổ</button>` : ''}${r.own && BOOK[r.state] ? `<button type="button" class="hv-btn" data-plan="${esc(r.id)}">${BOOK[r.state][0]}</button>` : ''}<button type="button" class="hv-btn" data-open-book="${esc(r.id)}">Mở sổ</button></div>${asking === r.id ? `<div class="fd-ask">${askHTML(r.id)}</div>` : ''}</li>`,
              )
              .join('')
          : `<li class="fd-none"><p>Thêm tổ đầu tiên, ghi ${R.mark_min_recordings} bản lúc tổ khỏe là máy bắt đầu theo dõi. Sổ nằm ngay trong máy này, không cần tài khoản.</p><button type="button" class="hv-btn hv-btn--go" data-first-hive>Thêm tổ đầu tiên</button></li>`,
      );
      tags.forEach((t, i) => {
        const r = rows[i];
        html(t, r ? `<span data-st="${r.state}"><i class="fd-lamp"></i>${esc(r.name)}</span>` : '');
      });
      yard.with(paint);
      tellScore();
    }
    const paint = (s) => {
      s.set(rows.length ? rows.map((r) => ({ state: r.state })) : [{ state: 'none' }]);
    };
    function tellScore() {
      const line = kept(app.hives().flatMap((h) => h.checks || []));
      score.textContent =
        farm !== 'own'
          ? ''
          : line
            ? `Ở trại của bạn: ${line}.`
            : 'Máy đúng hay sai ở trại của bạn, chỉ mở tổ mới biết. Mỗi lần mở, bấm “Đã mở tổ” rồi chọn điều bạn thấy; sổ sẽ đếm giúp.';
    }
    box.addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b) return;
      msg.textContent = '';
      if (b.dataset.farm) {
        farm = b.dataset.farm;
        asking = null;
        draw();
      } else if (b.dataset.openBook) app.openHive(b.dataset.openBook);
      else if ('firstHive' in b.dataset) app.newHive();
      else if (b.dataset.opened) {
        asking = asking === b.dataset.opened ? null : b.dataset.opened;
        remark = null;
        draw();
      } else if (b.dataset.plan) {
        const r = rows.find((x) => x.id === b.dataset.plan),
          when = next($('[data-cal-time]')?.value);
        calendar(
          {
            title: BOOK[r.state][1](r.name),
            note: `${r.words[1]} Mở xong, vào Nghe Tổ bấm “Đã mở tổ” để sổ đếm máy đúng hay sai.`,
            at: when,
          },
          'nghe-to-hen',
        );
        msg.textContent = `Đã hẹn ${pad2(when[0].getHours())}:${pad2(when[0].getMinutes())} ngày ${pad2(when[0].getDate())}/${pad2(when[0].getMonth() + 1)}: ${BOOK[r.state][1](r.name)}. Mở tệp vừa tải để thêm vào lịch của điện thoại.`;
      } else if (b.dataset.found) {
        const h = app.hives().find((x) => x.id === asking);
        if (!h) return;
        found(h, b.dataset.found);
        if (!remark) asking = null;
        app.redraw();
        draw();
      } else if (b.dataset.remark) {
        const h = app.hives().find((x) => x.id === asking);
        if (h && b.dataset.remark === 'yes')
          msg.textContent = `Đã đặt ${renew(h)} bản ghi trong 24 giờ qua làm mốc mới của ${h.name}. Đèn sáng lại khi có ${R.monitor_min_recordings} bản ghi mới.`;
        asking = remark = null;
        app.redraw();
        draw();
      }
    });
    hourIn.addEventListener('input', draw);
    $('[data-today-send]').addEventListener('click', async () => {
      msg.textContent = await share(letter());
    });
    $('[data-today-print]').addEventListener('click', () => paper(rows));
    const place = () => (farm === 'own' ? '' : ' (trại mẫu)');
    /** The list as a short message: which hive, what to do, by when. */
    function letter() {
      const d = new Date(),
        pick = (s) =>
          rows
            .filter((r) => r.state === s)
            .map((r) => r.name)
            .join(', '),
        l = [`Nghe Tổ${place()}, ${pad2(d.getDate())}/${pad2(d.getMonth() + 1)} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`];
      if (pick('alarm')) l.push(`MỞ RA XEM trong 1-2 ngày: ${pick('alarm')}. Tìm ong chúa, trứng mới, mũ chúa.`);
      if (pick('watch')) l.push(`GHI ÂM THÊM 1-2 ngày: ${pick('watch')}.`);
      if (pick('none')) l.push(`Chưa đủ bản ghi: ${pick('none')}.`);
      if (pick('ok')) l.push(`Chưa cần mở: ${pick('ok')}.`);
      l.push('Đây là lời nhắc, có thể sai. Mở tổ mới biết chắc.');
      return l.join('\n');
    }
    app.letter = letter;
    if ('speechSynthesis' in window) {
      // for wet hands and tired eyes: the phone reads the list, where it has a Vietnamese voice
      const find = () => speechSynthesis.getVoices().find((v) => /^vi/i.test(v.lang)),
        up = () => {
          speak.hidden = !find();
        };
      up();
      speechSynthesis.addEventListener?.('voiceschanged', up);
      speak.addEventListener('click', () => {
        if (speechSynthesis.speaking) {
          speechSynthesis.cancel();
          return;
        }
        const u = new SpeechSynthesisUtterance(
          rows
            .slice()
            .sort((a, b) => RANK[a.state] - RANK[b.state])
            .map((r) => `${r.name}. ${r.words[0]}. ${r.state === 'alarm' ? r.words[1] : ''}`)
            .join(' '),
        );
        u.voice = find();
        u.lang = 'vi-VN';
        u.rate = 0.95;
        speechSynthesis.speak(u);
      });
    }
    const host = $('[data-yard3d]', box),
      yard = lazy3d(host, (S) =>
        S.mountYard(host, {
          base,
          tag,
          hives: rows.map((r) => ({ state: r.state })),
          tags,
          max: touch ? 24 : 60,
          onPick: (i) => {
            const el = rows[i] && list.querySelector(`[data-id="${CSS.escape(rows[i].id)}"]`);
            if (el) {
              el.scrollIntoView({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' });
              el.animate?.(
                [
                  { outline: '3px solid #fff', outlineOffset: '-3px' },
                  { outline: '3px solid transparent', outlineOffset: '-3px' },
                ],
                { duration: 1100 },
              );
            }
          },
        }),
      );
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
  }

  // ================================================================ reminders that reach the keeper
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
  async function tell(title, body, tag, state) {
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
      data: { url: at('./#hom-nay') },
    };
    try {
      const reg = await navigator.serviceWorker?.getRegistration();
      if (reg) await reg.showNotification(title, o);
      else new Notification(title, o);
      return true;
    } catch {
      return false;
    }
  }
  /** The next time the clock shows this hour, and a quarter of an hour later. */
  function next(time) {
    const [h, m] = (time || '06:30').split(':').map(Number),
      d = new Date();
    d.setHours(h, m, 0, 0);
    if (d < new Date()) d.setDate(d.getDate() + 1);
    return [d, new Date(+d + 15 * 60e3)];
  }
  function calendar(event, name) {
    const l = Object.assign(document.createElement('a'), {
      href: URL.createObjectURL(new Blob([invite(event)], { type: 'text/calendar;charset=utf-8' })),
      download: `${name}.ics`,
    });
    l.click();
    setTimeout(() => URL.revokeObjectURL(l.href), 3000);
  }
  function alerts() {
    const on = $('[data-note-on]'),
      test = $('[data-note-test]'),
      msg = $('[data-note-msg]'),
      shareMsg = $('[data-share-msg]'),
      time = $('[data-cal-time]');
    if (!on) return;
    const can = 'Notification' in window,
      ios = /iP(hone|ad|od)/.test(navigator.userAgent) && !matchMedia('(display-mode: standalone)').matches;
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
              ? ios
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
      const ok = await tell('Thử: Tổ 4, mở ra xem', DO.alarm[1], 'nghe-to-thu', 'alarm');
      msg.textContent = ok
        ? 'Đã gửi. Không thấy gì thì kiểm tra xem điện thoại có đang tắt thông báo của trình duyệt không.'
        : 'Chưa gửi được thông báo trên máy này.';
    });
    const text = () => (app.letter ? app.letter() : '');
    $('[data-note-share]').addEventListener('click', async () => {
      shareMsg.textContent = await share(text());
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
        worse = { ok: 0, none: 0, watch: 1, alarm: 2 },
        before = worse[h.told] || 0;
      if (s.state !== 'none' && worse[s.state] !== before) {
        h.told = s.state;
        app.save();
        if (worse[s.state] > before) tell(`${h.name}: ${s.words[0].toLowerCase()}`, s.words[1], `nghe-to-${h.id}`, s.state);
        else if (s.state === 'ok') tell(`${h.name}: đèn đã xanh lại`, DO.ok[1], `nghe-to-${h.id}`, 'ok');
      }
    });
    paint();
  }

  /** The list on paper, with two boxes to tick beside each hive. */
  function paper(rows) {
    $('.fd-paper')?.remove();
    const d = new Date(),
      el = document.createElement('div');
    el.className = 'fd-paper';
    el.innerHTML = `<h1>Việc hôm nay ở trại, ${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}/${d.getFullYear()}</h1><p>Máy chỉ nhắc, có thể sai. Mở tổ xong, đánh dấu vào ô để so lại.</p><table><thead><tr><th>Tổ</th><th>Đèn</th><th>Việc cần làm</th><th class="fd-tick">Thấy chúa, trứng mới</th><th class="fd-tick">Không thấy chúa</th></tr></thead><tbody>${rows
      .slice()
      .sort((a, b) => RANK[a.state] - RANK[b.state])
      .map(
        (r) =>
          `<tr><td><b>${esc(r.name)}</b></td><td>${LAMP[r.state]}</td><td><b>${esc(r.words[0])}.</b> ${esc(r.words[1])}</td><td></td><td></td></tr>`,
      )
      .join('')}</tbody></table>`;
    document.body.append(el);
    document.documentElement.classList.add('fd-print');
    const done = () => {
      document.documentElement.classList.remove('fd-print');
      el.remove();
    };
    addEventListener('afterprint', done, { once: true });
    print();
  }

  // ================================================================ hours saved, counted with the keeper's own numbers
  function labour() {
    const box = $('[data-lab]');
    if (!box) return;
    const lo = Number(box.dataset.lo) / 100,
      hi = Number(box.dataset.hi) / 100,
      red = Number(box.dataset.red) / 100,
      get = (k) => $(`[data-lab-${k}]`),
      out = $('[data-lab-out]'),
      key = $('[data-lab-key]'),
      cap = $('[data-lab-cap]'),
      host = $('[data-lab3d]'),
      most = touch ? 60 : 150;
    let hives = [];
    const yard = lazy3d(host, (S) => S.mountYard(host, { base, tag, hives, max: most, el: 0.62, az: 0.5, bees: 0 })),
      put = (s) => s.set(hives);
    const h = (x) => (x >= 10 ? String(Math.round(x)).replace(/\B(?=(\d{3})+$)/g, '.') : String(Math.round(x * 2) / 2).replace('.', ',')),
      span = (a, b) => (h(a) === h(b) ? h(a) : `${h(a)} đến ${h(b)}`);
    function draw() {
      const n = Number(get('n').value),
        m = Number(get('m').value),
        r = Number(get('r').value);
      $('[data-lab-n-out]').textContent = n;
      $('[data-lab-m-out]').textContent = `${m} phút`;
      $('[data-lab-r-out]').textContent = `${r} lượt`;
      const full = (n * m * r) / 60,
        some = (f) => (n * m * (1 + (r - 1) * f)) / 60,
        a = Math.round(n * lo),
        b = Math.round(n * hi);
      html(out, saved({ n, r, full, best: some(lo), worst: some(hi), a, b, h, span }));
      key.textContent =
        r > 1
          ? `Trại ${n} tổ, mở ${r} lượt mỗi tháng: đỡ khoảng ${span(full - some(hi), full - some(lo))} giờ mỗi tháng.`
          : 'Mỗi tháng chỉ mở một lượt thì không đỡ giờ nào; cái được là biết sớm hơn giữa hai lần mở.';
      const each = Math.ceil(n / most),
        shown = Math.round(n / each),
        flagged = Math.round(shown * lo),
        alarmed = Math.round(shown * red),
        pick = Array.from({ length: shown }, (_, i) => [(i * 0.754877666 + 0.31) % 1, i])
          .sort((p, q) => p[0] - q[0])
          .map((p) => p[1]),
        turn = new Map(pick.map((i, k) => [i, k]));
      hives = Array.from({ length: shown }, (_, i) => ({ state: turn.get(i) < alarmed ? 'alarm' : turn.get(i) < flagged ? 'watch' : 'ok' }));
      yard.with(put);
      cap.innerHTML = `Một lượt: máy nhắc <b>${a === b ? a : `${a} đến ${b}`} tổ</b>, không phải mở cả ${n} tổ.${each > 1 ? ` Mỗi thùng trong hình là ${each} tổ.` : ''}`;
    }
    for (const k of ['n', 'm', 'r']) get(k).addEventListener('input', draw);
    draw();
  }

  // ================================================================ out in the sun, and out of reach of a network
  function light() {
    const b = $('button[data-sun]'),
      root = document.documentElement;
    if (!b) return;
    const set = (on) => {
      root.dataset.sun = on ? 'on' : 'off';
      b.setAttribute('aria-pressed', String(on));
      $('meta[name="theme-color"]').content = on ? '#ffffff' : '#111111';
      document.dispatchEvent(new Event('nghe-to:light'));
    };
    b.addEventListener('click', () => {
      const on = root.dataset.sun !== 'on';
      set(on);
      try {
        localStorage.setItem('nghe-to:nang', on ? 'on' : 'off');
      } catch {
        /* the choice lasts for this visit */
      }
    });
    b.setAttribute('aria-pressed', String(root.dataset.sun === 'on'));
  }
  function offline() {
    if (
      app.server ||
      !('serviceWorker' in navigator) ||
      !/^(https:|http:\/\/(127\.0\.0\.1|localhost)[:/])/.test(location.href) ||
      window.top !== window
    )
      return;
    const go = () =>
      navigator.serviceWorker.register('sw.js').catch(() => {
        /* the page works without it, only not offline */
      });
    // on a metered line the copy waits until someone really keeps a notebook here
    if (thin && !app.hives().length) document.addEventListener('nghe-to:entry', go, { once: true });
    else if (document.readyState === 'complete') go();
    else addEventListener('load', go, { once: true });
  }

  /** Served by a yard's own station: its hives come into the notebook by themselves, every minute. */
  function station() {
    if (!app.server) return;
    const pull = async () => {
      try {
        const r = await fetch('api/yard');
        if (r.ok) app.fromStation((await r.json()).hives);
      } catch {
        /* the station is asleep: the last hives stand */
      }
    };
    pull();
    setInterval(() => {
      if (!document.hidden) pull();
    }, 60e3);
  }

  hero();
  today();
  checks();
  alerts();
  labour();
  light();
  offline();
  station();
}

/** The answer of the hours: what a month takes now, what it takes with the reminders, and what is left over. */
export function saved({ n, r, full, best, worst, h, span }) {
  const w = (x) => `${Math.max(1, (x / full) * 100).toFixed(1)}%`;
  return `<p class="fd-save"><b>${r > 1 ? `${span(full - worst, full - best)} giờ` : '0 giờ'}</b><span>đỡ được mỗi tháng cho trại ${n} tổ</span></p><ul class="fd-bars"><li><p><span>Mở cả trại mọi lượt</span><b>${h(full)} giờ</b></p><div class="fd-bar"><i style="--w:100%"></i></div></li><li><p><span>Một lượt cả trại, còn lại mở theo lời nhắc</span><b>${span(best, worst)} giờ</b></p><div class="fd-bar fd-bar--with"><u style="--w:${w(worst)}"></u><i style="--w:${w(best)}"></i></div></li></ul>`;
}
