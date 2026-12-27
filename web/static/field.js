// Nghe Tổ, the keeper's part: the hive in 3D driven by one real hive, today's list, the reminders,
// the score a keeper keeps at his own yard, and the hours saved.
//
// app.js starts this file and hands over what it shares: the page's data, the notebook, the day's rule.
// The numbers shown here come from there or from the page's own data attributes; none is written in this file.

const DAY = 24 * 3600e3,
  HOUR = 3600e3;
const RANK = { hush: -1, alarm: 0, watch: 1, none: 2, native: 2, ok: 3 }; // hush: the lamp is red as well, for another reason (src/beehive/hush.py)
const LAMP = { alarm: 'Đỏ', watch: 'Vàng', ok: 'Xanh', none: 'Chưa sáng' };
const FACT = {
  0: 'chúa còn trong tổ',
  1: 'đã mất chúa',
  2: 'đã thả chúa mới, đàn chưa nhận',
  3: 'đàn đã nhận chúa mới',
};
const trouble = (status) => status === 1 || status === 2;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const touch = matchMedia('(pointer: coarse)').matches;
/** A tab on an iPhone or iPad: no notices there, and Safari may clear the notebook. Opened from the home screen, neither holds. */
const iosTab =
  (/iP(hone|ad|od)/.test(navigator.userAgent) ||
    (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1)) &&
  !navigator.standalone &&
  !matchMedia('(display-mode: standalone)').matches;
const thin =
  !!navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));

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

export function start(app) {
  const { D, R, $, $$, esc, stamp, wall, pad2, KEY, demos, monitorLocal, at } = app;
  // what a lamp means and what to do about it, in words without a measure (src/beehive/keeper.py, as the station says it)
  const DO = D.keeper;
  const first = (t) => t.charAt(0).toUpperCase() + t.slice(1);
  /** How different the colony sounds from its healthy days: the day's score against the red line. */
  const farWord = (score) => D.keeper.far.find(([times]) => score >= times * R.monitor_threshold)?.[1] || '';
  const sinceWord = (h) => (h < 2 ? 'hôm nay' : h < 48 ? `${h} giờ nay` : `${Math.floor(h / 24)} ngày nay`);
  /** For how many hours the lamp has not been green, from the day's replay up to its last recording. */
  function sinceOf(line, ok) {
    let k = line.length - 1;
    if (k < 0 || !ok(line[k])) return null;
    while (k > 0 && ok(line[k - 1])) k--;
    return Math.round((line.at(-1).ms - line[k].ms) / HOUR);
  }
  const reasonOf = (score, since) =>
    `${first(sinceWord(Math.max(1, since ?? 1)))} đàn kêu ${farWord(score)} so với lúc khỏe.`;
  /** Why a hive is called silent, as the station says it (keeper.silence): ten decibels are a tenth of the power. */
  const silenceOf = (softer, since) =>
    `${first(sinceWord(since))} tiếng ong chưa bằng một phần ${softer >= 20 ? 'trăm' : 'mười'} lúc khỏe, dù máy vẫn ghi đều.`;
  /** What a hive asks for: the colour of its lamp, or that it has fallen silent. */
  const needOf = (s) => (s.hush ? 'hush' : s.native ? 'native' : s.state);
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
    return {
      state: fresh ? s.state : 'none',
      day: fresh ? s.day : null,
      recordings: fresh ? s.recordings : 0,
      fact,
      ms: fresh ? s.ms : null,
    };
  }
  const lit = (s) => s.state === 'alarm' || s.state === 'watch';
  /** The lamp over a stretch of time as coloured pieces; ``state`` says the colour at a moment. */
  function bars(t0, t1, state) {
    let out = '',
      from = t0,
      was = state(t0);
    for (let t = t0 + HOUR; t - HOUR < t1; t += HOUR) {
      const end = t >= t1,
        s = end ? null : state(t);
      if (s === was) continue;
      const to = Math.min(t, t1);
      out += `<i data-st="${was}" style="left:${(((from - t0) / (t1 - t0)) * 100).toFixed(2)}%;width:${(((to - from) / (t1 - t0)) * 100).toFixed(2)}%"></i>`;
      from = to;
      was = s;
    }
    return out;
  }
  const EVENT = {
    queen_removed: ['Bắt chúa', 'Bắt chúa'],
    queen_introduced: ['Thả chúa mới', 'Thả mới'],
    queen_accepted: ['Đàn nhận chúa', 'Đàn nhận'],
  };
  /** What the keeper did to a sample hive, as lines over its bar of lamps. */
  const deeds = (d, t0, t1) =>
    d.demo.events
      .map((e) => [wall(e.t), EVENT[e.kind]])
      .filter(([t]) => t > t0 && t < t1)
      .map(
        ([t, [long, short]]) =>
          `<b style="left:${(((t - t0) / (t1 - t0)) * 100).toFixed(2)}%" data-t="${long}" data-s="${short}"${t > t0 + 0.72 * (t1 - t0) ? ' data-edge="r"' : ''}></b>`,
      )
      .join('');
  /** The names over the bar: whole while they fit, then short, then short with the second one a row higher. */
  let ruler;
  function squeeze(track) {
    ruler ??= document.createElement('canvas').getContext('2d');
    const marks = $$('b', track).map((b) => ({ b, f: getComputedStyle(b, '::before') })),
      meet = (key) => {
        let end = -Infinity;
        return marks.some(({ b, f }) => {
          ruler.font = `${f.fontWeight} ${f.fontSize} ${f.fontFamily}`;
          const x = (parseFloat(b.style.left) / 100) * track.clientWidth,
            wide = ruler.measureText(b.dataset[key]).width + 6,
            from = b.dataset.edge === 'r' ? x - wide : x,
            hit = from < end + 5;
          end = Math.max(x, from + wide);
          return hit;
        });
      };
    track.dataset.names = !meet('t') ? 'whole' : !meet('s') ? 'short' : 'rows';
    track.parentElement.toggleAttribute('data-rows', track.dataset.names === 'rows'); // the line makes room for the second row
  }
  /** Why the lamp of a sample hive is not green at a moment, in the keeper's words; '' when it is. */
  function reasonAt(d, r) {
    if (r.day == null || !lit(r)) return '';
    return reasonOf(
      r.day,
      sinceOf(
        d.line.filter((s) => s.ms <= r.ms),
        lit,
      ),
    );
  }

  // ================================================================ 3D: fetched when it is about to be seen
  let lib = null;
  const scenes = () => (lib ??= import(at(D.files.scenes)));
  const base = new URL('hive/', document.baseURI).href,
    tag = D.files.hive;
  /** WebGL drawn by the processor, for want of a graphics card: the whole page would crawl. */
  let soft;
  const software = () => {
    if (soft === undefined) {
      const g = document.createElement('canvas').getContext('webgl2'),
        name = g?.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL;
      soft = !!name && /swiftshader|llvmpipe|softpipe|basic render|software/i.test(g.getParameter(name));
      g?.getExtension('WEBGL_lose_context')?.loseContext();
    }
    return soft;
  };
  const offers = [];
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
    // a slow or metered line, or no graphics card: the picture stands, the model waits for a tap
    const offer = (textContent) => {
      const b = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'hv-btn fd-load',
        textContent,
      });
      host.append(b);
      const take = () => {
        b.remove();
        near.observe(host);
      };
      offers.push(take);
      // over a metered line one yes is for all: the scenes share their files
      b.addEventListener('click', () => (thin ? offers : [take]).forEach((f) => f()));
      queueMicrotask(() => fallback?.());
    };
    if (thin) offer('Xem mô hình 3D (1,7 MB)');
    else
      (window.requestIdleCallback || setTimeout)(() => (software() ? offer('Xem mô hình 3D') : near.observe(host)), {
        timeout: 1200,
      });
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
    track.innerHTML = bars(t0, t1, (t) => readAt(d, t).state) + deeds(d, t0, t1);
    let days = '';
    for (let t = Math.ceil(t0 / DAY) * DAY; t < t1; t += DAY)
      days += `<span style="left:${place(t)}">${stamp(t).slice(0, 5)}</span>`;
    $('[data-play-days]').innerHTML = days;
    const thinDays = () => {
      const w = track.clientWidth,
        all = $$('[data-play-days] span'),
        step = Math.max(1, Math.ceil((all.length * 46) / Math.max(w, 1)));
      all.forEach((s, i) => {
        s.hidden = i % step !== 0;
        s.style.display = i % step ? 'none' : '';
      });
      squeeze(track);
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
      because = $('[data-play-why]'),
      when = $('[data-play-at]');
    function show(h) {
      at_ = Math.max(0, Math.min(Number(range.max), Math.round(h)));
      range.value = at_;
      const ms = t0 + at_ * HOUR,
        r = readAt(d, ms),
        after = Math.round((ms - d.lost) / HOUR),
        word =
          r.state === 'none' ? 'chưa đủ bản ghi' : { alarm: 'mở ra xem', watch: 'ghi âm thêm', ok: DO.ok[0] }[r.state];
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
      html(
        say,
        `<i class="fd-lamp"></i><b>${LAMP[r.state]}: ${word}</b><span>${where}; ${r.fact == null ? '' : FACT[r.fact]}</span>`,
      );
      range.setAttribute('aria-valuetext', `${stamp(ms)}, đèn ${LAMP[r.state].toLowerCase()}, ${where}`);
      box.dataset.lamp = r.state;
      const reason = reasonAt(d, r);
      because.hidden = !reason;
      if (reason)
        html(because, `Vì sao: ${reason.charAt(0).toLowerCase()}${reason.slice(1)} <a href="#mo-to">Mở tổ ra xem</a>`);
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
    const player = app.S.voice();
    const voice = {
      on: false,
      fact: null,
      async tune(f) {
        const key = { 0: 'queenright0', 1: 'queenless1', 2: 'rejecting2', 3: 'queenright3' }[f ?? 0];
        if (key === this.fact) return;
        this.fact = key;
        const s = D.samples.find((x) => x.hive === d.demo.id && x.id.includes(key));
        if (!s) return;
        try {
          if (await player.to(at(s.file)))
            note.textContent = `Đang phát tiếng thật của tổ ${d.demo.id}, ghi lúc ${stamp(s.time)}: ${FACT[f ?? 0]}.`;
        } catch (e) {
          if (!this.on || this.fact !== key) return; // stopped, or already at the next sound
          this.stop();
          note.textContent =
            e.name === 'NotAllowedError'
              ? 'Trình duyệt chưa cho phát tiếng. Bấm “Nghe tiếng tổ” lần nữa.'
              : 'Chưa phát được tiếng này. Kiểm tra kết nối rồi bấm lại.';
        }
      },
      stop() {
        this.on = false;
        this.fact = null;
        player.stop();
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
      player.wake();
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
    let wish = 'open', // the view asked for before the model was there
      started = false,
      touched = false;
    const red = Math.round((d.lost + DAY - t0) / HOUR); // a day after the queen was gone: the moment a still picture tells
    const scene = lazy3d(
      box,
      (S) => S.mountHive(box, { base, tag, view: wish, state: readAt(d, t0).state, safe, marks }),
      {
        fallback: () => {
          play.setAttribute('data-flat', '');
          if (!touched) show(red);
        },
      },
    );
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
    show(reduced || thin ? red : 13);
    pressed('open');
  }

  // ================================================================ after the hive was opened: what the keeper found
  const FOUND = D.keeper.found;
  const lostQueen = (c) => ['none', 'cells', 'laying'].includes(c.found);
  const today_ = () => app.B.localTime(Date.now()).slice(0, 10);
  function found(h, what, { way = 0, again = '', ask = '' } = {}) {
    const s = stateOf(h),
      yard = { alarm: 0, watch: 0, ok: 0, none: 0 };
    for (const x of app.hives()) yard[x === h ? s.state : stateOf(x).state]++;
    (h.checks ??= []).push({
      t: app.B.localTime(Date.now()),
      found: what,
      st: needOf(s),
      score: s.mon.score ?? null,
      yard, // how many hives stood under each lamp: without it nobody can say how much the lamps miss (docs/thu_o_trai.md)
      ...(h.lot === today_() ? { pick: 1 } : {}), // drawn by lot, not by its lamp
      ...(again ? { way, again, ask } : {}), // the day to look again, and what for
    });
    app.save(h);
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
  function kept(list) {
    const still = list.filter((c) => c.st === 'hush' && c.found !== 'unsure'), // not a call about the queen: counted by itself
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
  const TRIED = 30; // days: the oldest healthy sound in the data (scripts/experiments/healthy_sound_age.py)
  /** One hive's own page: its lamp, why, what to do, how the lamp went, and its recordings. */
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
          : all.filter((e) => e.score_raw != null && wall(e.t) > wall(all[0].t) - R.monitor_hours * HOUR).length,
        c = h.checks || [],
        score = kept(c),
        after = c.slice(c.map(lostQueen).lastIndexOf(true) + 1), // the openings since the last queen trouble
        calm = after.at(-1)?.found === 'queen',
        reds = after.filter((x) => x.st === 'alarm' && wall(x.t) > since).slice(-2),
        // eggs again after queen trouble: the sound comes back later than the queen, at one hive the lamp was lit until the fifth day (question 28)
        healing =
          calm &&
          after.length < c.length &&
          reds.at(-1)?.found === 'queen' &&
          wall(reds.at(-1).t) - wall(after.find((x) => x.found === 'queen').t) <= 7 * DAY,
        twice = calm && !healing && reds.length === 2 && reds.every((x) => x.found === 'queen'), // wrong twice running: then the healthy sound itself is in doubt (rounds 34 to 36)
        unfolded = (shown === h.id && $('.fd-one__recs', rest)?.open) || !!sure; // painting again must not fold what the keeper has opened, nor hide a question
      shown = h.id;
      html(say, words({ state: s.state, name: inZone(h), title: s.words[0], reason: s.reason || '', how: s.words[1] }));
      const lamps = h.bee
        ? []
        : monitorLocal(h.entries).series.map((x) => ({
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
        <div class="fd-one__do"><button type="button" class="hv-btn hv-btn--go" data-one-visit="1">Mở tổ ra xem</button><button type="button" class="hv-btn" data-one-visit="4">Đã mở, ghi điều thấy</button></div>
        ${c.at(-1)?.again ? `<p class="hv-hint"><b>Hẹn xem lại ${dayOf(c.at(-1).again)}:</b> ${esc(c.at(-1).ask)}</p>` : ''}
        ${
          c.length
            ? `<div class="hv-block"><p class="hv-block__t">Những lần đã mở</p><ul class="fd-one__log">${c
                .slice(-4)
                .reverse()
                .map(
                  (x) =>
                    `<li><i class="fd-lamp" data-st="${x.st === 'hush' ? 'alarm' : x.st}"></i><span>${stamp(x.t)}</span><b>${FOUND[x.found]}</b></li>`,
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
          ${fromStation ? '<p class="hv-hint">Tổ này do trạm nghe. Đổi micro thì thay các tệp trong thư mục “khoe” của tổ.</p>' : ''}
          <div class="fd-one__do">${
            sure === 'gone'
              ? `<span>Xóa ${esc(h.name)} cùng ${all.length} bản ghi?</span><button type="button" class="hv-btn hv-btn--sm" data-one-gone="yes">Xóa</button><button type="button" class="hv-btn hv-btn--sm" data-one-gone="no">Giữ lại</button>`
              : sure === 'micro'
                ? '<span>Chỉ làm khi đã đổi micro, hoặc tiếng khỏe cũ ghi lúc mưa gió, có máy nổ, loa chạy gần. Bỏ tiếng cũ, ghi lại như một tổ mới?</span><button type="button" class="hv-btn hv-btn--sm" data-one-micro="yes">Bỏ tiếng cũ</button><button type="button" class="hv-btn hv-btn--sm" data-one-micro="no">Giữ lại</button>'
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

  // ================================================================ today: which hive first
  const heard = new WeakMap(); // a hive -> what its recordings say, kept until they change
  /** The day of one hive, worked out once: a hundred hives over three months are 216,000 recordings, and the list is drawn anew
   *  every minute and at every recording that comes in. */
  function hearing(h) {
    let marks = 0,
      scores = 0;
    h.entries.forEach((e, i) => {
      if (e.mark) marks += i + 1;
      scores += ((Number(e.score_raw) || 0) + (Number(e.loud) || 0) / 7) * ((i % 89) + 1); // two recordings that change places change the sum
    });
    const key = `${h.entries.length} ${marks} ${scores} ${h.entries.at(-1)?.t}`;
    let d = heard.get(h);
    if (d?.key !== key) {
      const { series, ...mon } = monitorLocal(h.entries), // the line of all its days is heavy, and only the opened hive shows it
        line = series.map((x) => ({
          ms: wall(x.t),
          state: x.recordings < R.monitor_min_recordings ? 'none' : KEY[x.level],
        }));
      d = {
        key,
        mon,
        since: sinceOf(line, lit),
        last: h.entries.reduce((a, e) => Math.max(a, wall(e.t) || 0), 0),
        clear: h.entries.reduce((a, e) => (e.score_raw == null ? a : Math.max(a, wall(e.t) || 0)), 0), // the last one in which bees were heard
        hush: app.hushed(h.entries),
        well: h.entries.reduce((a, e) => (e.mark && e.t > a ? e.t : a), ''), // when its healthy sound was taken
        pressed: !!app.pressedOf(h),
      };
      heard.set(h, d);
    }
    return d;
  }
  function stateOf(h, now = Date.now()) {
    // a hive of the keeper's own notebook, in words he can act on
    const { mon, since, last, clear, hush, pressed } = hearing(h),
      local = now - new Date(now).getTimezoneOffset() * 60e3,
      old = (local - last) / DAY;
    const checked = (h.checks || []).at(-1);
    if (mon.status === 'need_mark')
      return {
        state: 'none',
        mon,
        words: [
          'Ghi tiếng lúc khỏe',
          `Chọn ngày khô ráo, tắt máy nổ và loa ở gần. Mở tổ thấy chúa và trứng mới thì đậy nắp, chờ ong yên lại, ghi mỗi giờ một bản, đủ ${R.mark_hours} bản, rồi đánh dấu “Tổ đang khỏe”.`,
        ],
      };
    if (hush && old <= 1.5) {
      const hours = Math.round((last - wall(hush.since)) / HOUR);
      return {
        state: 'alarm',
        hush: true,
        mon,
        checked,
        since: hours,
        softer: hush.softer,
        reason: silenceOf(hush.softer, hours),
        words: [first(DO.hush[0]), DO.hush[1]],
      };
    }
    if (old <= 1.5 && last - clear > 1.5 * DAY)
      return {
        state: 'none',
        mon,
        words: [
          'Không nghe rõ ong',
          `Vẫn có bản ghi mới, mà từ ${stamp(clear)} không bản nào nghe rõ tiếng ong. Ra xem ong còn ra vào cửa tổ không, micro có bị rơi, bị bít không.`,
        ],
      };
    if (h.bee === 'noi')
      return {
        state: 'none',
        native: true, // no lamp: the model has only heard the western bee (reports/tables/round31_higher_hum.csv)
        mon,
        checked,
        words: [
          first(DO.native[0]),
          old > 1.5
            ? `${DO.native[1]} Bản cuối đã ${Math.round(old)} ngày trước: có ghi đều thì máy mới biết tổ im tiếng.`
            : DO.native[1],
        ],
      };
    if (mon.status === 'need_recordings')
      return {
        state: 'none',
        mon,
        words: ['Ghi tiếng hôm nay', `Đã có tiếng lúc khỏe. Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.`],
      };
    if (old > 1.5)
      return {
        state: 'none',
        mon,
        words: ['Ghi lại hôm nay', `Bản cuối đã ${Math.round(old)} ngày trước, đèn cũ không còn đúng.`],
      };
    if (mon.recordings < R.monitor_min_recordings)
      return {
        state: 'none',
        mon,
        words: ['Ghi cho đủ', `24 giờ qua mới có ${mon.recordings} bản, cần ${R.monitor_min_recordings}.`],
      };
    const state = KEY[mon.status],
      doubt = pressed
        ? `tệp ghi bị nén mạnh quá. ${app.B.KEEP_WHOLE}`
        : mon.mark_recordings * 2 < R.mark_hours // round 36: two healthy sounds of three recordings disagree in 48 of 100 hours, of twelve in 36
          ? `tiếng lúc khỏe mới có ${mon.mark_recordings} trong ${R.mark_hours} bản.`
          : mon.confident
            ? ''
            : 'mới lệch vừa tới mức báo.';
    return {
      state,
      mon,
      checked,
      since,
      reason: lit({ state }) ? reasonOf(mon.score, since) : '',
      words: [first(DO[state][0]), doubt ? `${DO[state][1]} Chưa chắc lắm: ${doubt}` : DO[state][1]],
    };
  }
  /** Words as they are said: "3-4 cm" is "3 đến 4 xăng ti mét". */
  const said = (t) =>
    t
      .replace(/<[^>]+>/g, '')
      .replace(/(\d) ?[-–] ?(?=\d)/g, '$1 đến ')
      .replace(/(\d) (cm|mm|ml)\b/g, (_, n, u) => `${n} ${{ cm: 'xăng ti mét', mm: 'mi li mét', ml: 'mi li lít' }[u]}`);
  /** The phone reads aloud where it has a Vietnamese voice: for wet hands and tired eyes. */
  const reader = (() => {
    const on = 'speechSynthesis' in window,
      find = () => (on ? speechSynthesis.getVoices().find((v) => /^vi/i.test(v.lang)) : null);
    return {
      can: () => !!find(),
      talking: () => on && speechSynthesis.speaking,
      stop() {
        if (on) speechSynthesis.cancel();
      },
      say(text) {
        speechSynthesis.cancel();
        // one sentence at a time: a long text in one piece is cut off after some seconds in Chrome
        for (const part of said(text).match(/[^.?!]+[.?!]*/g) || []) {
          const u = new SpeechSynthesisUtterance(part.trim());
          u.voice = find();
          u.lang = 'vi-VN';
          u.rate = 0.95;
          speechSynthesis.speak(u);
        }
      },
      /** Now, and again whenever the list of voices has come in. */
      ready(f) {
        f();
        if (on) speechSynthesis.addEventListener?.('voiceschanged', f);
      },
    };
  })();
  // an appointment with a hive: what its button says, and what the calendar will say
  const BOOK = {
    hush: ['Hẹn giờ ra xem', (n) => `Ra xem ${n}: còn ong không, micro có rơi không`],
    alarm: ['Hẹn giờ mở', (n) => `Mở ${n}: tìm ong chúa, trứng mới, mũ chúa`],
    watch: ['Hẹn giờ ghi', (n) => `Ghi âm thêm ${n}`],
  };
  /** A day agreed at the last opening: due once it has come. */
  const dueOf = (c) => {
    if (!c?.again) return null;
    const left = Math.round((new Date(`${c.again}T00:00`) - new Date(new Date().toDateString())) / DAY);
    return left <= 0 ? { ask: c.ask, late: -left } : null;
  };
  // ---- the regular opening, which a green lamp does not replace: the page counts the days, so that nobody has to
  const EVERY = [7, 10, 14, 21, 30, 45, 60];
  let every = null; // days, as the keeper has set them
  // until he does: the month in which mites want to be counted once; for native bees, which have no lamp, the week of FAO's look for queen cells
  const everyOf = (r) => every ?? (r.bee ? 7 : 30);
  try {
    every = EVERY.find((d) => d === Number(localStorage.getItem('nghe-to:lich'))) || null;
  } catch {
    /* a browser that keeps nothing: a month, then */
  }
  /** Days since somebody looked into a hive: its last opening in the notebook, or its healthy sound, for which it was opened too. */
  const idleOf = (h) => {
    const t = [(h.checks || []).at(-1)?.t || '', hearing(h).well].sort().at(-1),
      noon = (date) => new Date(`${date}T12:00`);
    return t ? Math.round((noon(today_()) - noon(t.slice(0, 10))) / DAY) : null;
  };
  const dayOf = (date) => `${date.slice(8)}/${date.slice(5, 7)}`;
  let visit = null, // opening a hive (visit.js), once it is here
    card = null; // a memory card, a new yard, the notebook in a file (card.js)
  const lower = (z) => z.replace(/^Khu /, 'khu ');
  const inZone = (r) => `${r.name}${r.zone ? `, ${lower(r.zone)}` : ''}`;
  function today() {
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
    /** The example yard: every sample recording is one hive, with the lamp its real hive showed at that hour. */
    function sampleRows() {
      return D.yard.hives.map((y) => {
        const s = D.samples.find((x) => x.id === y.id),
          bad = trouble(y.fact),
          lamp = lit({ state: y.st });
        return {
          id: y.id,
          name: `Tổ ${y.n}`,
          zone: D.yard.zones[y.zone],
          state: y.st,
          score: y.score ?? null,
          since: y.since ?? null,
          reason: lamp ? reasonOf(y.score, y.since) : '',
          title: y.st === 'none' ? 'Mới lắp máy, chưa đủ bản ghi' : first(DO[y.st][0]),
          how: y.st === 'none' ? `Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.` : DO[y.st][1],
          sample: s,
          at: y.at,
          truth: FACT[y.fact],
          right: String(lamp === bad),
          verdict:
            y.st === 'none'
              ? 'Lúc này máy chưa đủ bản ghi để nói gì.'
              : lamp
                ? bad
                  ? 'Máy báo đúng.'
                  : 'Máy báo nhầm.'
                : bad
                  ? 'Máy để sót.'
                  : 'Máy đúng.',
        };
      });
    }
    /** The keeper's own hives, zone after zone as they came into the notebook, by number inside a zone. */
    function ownRows() {
      const turn = [...new Set(app.hives().map((h) => h.zone || ''))],
        inOrder = [...app.hives()].sort(
          (a, b) =>
            turn.indexOf(a.zone || '') - turn.indexOf(b.zone || '') ||
            a.name.localeCompare(b.name, 'vi', { numeric: true }),
        );
      return inOrder.map((h) => {
        const s = stateOf(h),
          last = (h.checks || []).at(-1),
          due = s.hush && last?.st !== 'hush' ? null : dueOf(last), // silent since that opening: the day agreed then can wait
          idle = idleOf(h);
        return {
          id: h.id,
          name: h.name,
          zone: h.zone || '',
          state: s.state,
          hush: !!s.hush,
          native: !!s.native,
          bee: h.bee || '',
          softer: s.softer,
          score: s.mon.score,
          since: s.since ?? null,
          reason: s.reason || '',
          title: s.words[0],
          how: s.words[1],
          need: s.words[1],
          own: true,
          station: h.id.startsWith('tram:'),
          hive: h,
          ver: `${h.entries.length}:${h.entries.at(-1)?.id}:${needOf(s)}`, // changes when a recording comes in or the lamp turns: the opened hive is then told anew
          checked: last,
          due,
          // opened for this very lamp, and a day agreed for the next look: until then nobody is sent there again. A lamp
          // that has turned worse since that opening is news, and calls.
          wait: !due && lit(s) && !!last?.again && RANK[last.st] <= RANK[needOf(s)],
          idle,
          turn: !due && s.state !== 'alarm' && idle >= everyOf(h), // not opened for longer than the keeper's own schedule
          lot: h.lot === today_(),
        };
      });
    }
    const chip = (r) =>
      `<button type="button" class="fd-chip" data-visit-go="${esc(r.id)}" data-st="${r.state}"><i class="fd-lamp"></i>${esc(r.name)}</button>`;
    /** One group of quiet hives, zone by zone, folded away until somebody asks. */
    const fold = (state, words) => {
      const here = rows.filter((r) => needOf(r) === state);
      if (!here.length) return '';
      return `<details><summary><i class="fd-lamp" data-st="${state === 'native' ? 'none' : state}"></i><b>${here.length} tổ</b> ${words}</summary>${state === 'native' ? `<p><span>${DO.native[1]}</span></p>` : ''}${zones
        .concat('')
        .map((z) => {
          const some = here.filter((r) => r.zone === z);
          return some.length ? `<p>${z ? `<span>${esc(z)}</span>` : ''}${some.map(chip).join('')}</p>` : '';
        })
        .join('')}${
        state === 'ok' && forLot().length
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
        now_ = every ?? (native ? 7 : 30);
      return `<details data-regular${$('[data-regular]', rest)?.open ? ' open' : ''}><summary><svg class="fd-cal" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6.5h16v13H4zM4 10.5h16M8.5 4v4M15.5 4v4"/></svg>${
        late.length
          ? `<b>${late.length} tổ</b> tới lịch mở định kỳ`
          : `<b>Lịch mở định kỳ</b> ${known.every((r) => r.idle >= everyOf(r)) ? 'đã tới, đi cùng tổ đỏ' : `còn ${left} ngày`}`
      }</summary><p><span>${
        native
          ? 'Ong nội không có đèn, nên đây là lời nhắc chính. FAO khuyên mỗi tuần soi mũ chúa một lần để biết đàn sắp chia.'
          : `Đèn xanh không thay được lượt này: máy không nghe ra bệnh và ve, và có lúc để sót.${!every && rows.some((r) => r.bee) ? ' Tổ ong nội không có đèn, nên tới lượt sau 7 ngày.' : ''}`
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
    /** What stands first wherever hives are named: the silent, red before amber, then the sound that has moved furthest. */
    const byNeed = (a, b) => RANK[needOf(a)] - RANK[needOf(b)] || (b.score ?? -9) - (a.score ?? -9);
    /** The day of a yard in one sentence: the list opens with it, and so does the page of a keeper with hives of his own. */
    function dayOfYard(rows) {
      const n = (s) => rows.filter((r) => r.state === s && !r.wait).length,
        due = rows.filter((r) => r.due).length,
        late = rows.filter((r) => r.turn).length,
        wait = rows.filter((r) => r.wait).length,
        some = (hush) => rows.filter((r) => r.state === 'alarm' && !!r.hush === hush && !r.due && !r.wait).length, // a hive that is due stands in its own group
        still = some(true),
        red = some(false),
        native = rows.filter((r) => r.native && !r.wait).length,
        dark = n('none') - native; // too few recordings
      if (!rows.length) return 'Trại của bạn chưa có tổ nào.';
      return [
        still ? `${still} tổ gần như im tiếng, ra xem ngay.` : '',
        due ? `${due} tổ tới hẹn xem lại.` : '',
        red
          ? `${red} tổ kêu khác lúc khỏe, cần mở ra xem.`
          : due || still
            ? ''
            : native && native === rows.filter((r) => !r.wait).length
              ? `Ong nội: không tổ nào im tiếng${late ? '' : ', chưa tổ nào tới lịch mở'}.`
              : dark === rows.length
                ? 'Chưa tổ nào sáng đèn.' // an unlit lamp is not a calm hive
                : n('watch')
                  ? `Chưa tổ nào phải mở. ${n('watch')} tổ cần ghi âm thêm.`
                  : `${late ? 'Hôm nay không tổ nào kêu lạ' : 'Hôm nay chưa tổ nào phải mở'}${dark ? `; ${dark} tổ chưa biết, vì chưa đủ bản ghi` : ''}.`,
        late && !red && !due && !still ? `${late} tổ tới lịch mở định kỳ.` : '',
        wait ? `${wait} tổ đã mở, chờ ngày hẹn.` : '',
      ]
        .filter(Boolean)
        .join(' ');
    }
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
        say = must.length ? must : some((r) => r.state === 'watch' && !r.wait),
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
      $('b', line).textContent = dayOfYard(mine);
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
      const asks = (r) => lit(r) && !r.wait,
        must = (r) => calls(r) || asks(r); // whatever else is left out of the picture, not a hive that needs somebody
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
      for (const el of $$('[data-own]', box)) el.hidden = !own || !rows.length;
      const ios = $('[data-ios]', box);
      ios.hidden = !own || !iosTab;
      ios.lastElementChild.hidden = !rows.length;
      foot.hidden = !rows.length;
      sum.textContent = dayOfYard(rows);
      tellMine();
      html(
        zoneBox,
        zones
          .map((z, k) => {
            const red = n('alarm', z),
              amber = n('watch', z),
              green = n('ok', z),
              later = waiting.filter((r) => r.zone === z).length,
              plan_ = rows.some((r) => r.native && r.zone === z);
            return `<li><button type="button" data-zone="${k}" data-st="${red ? 'alarm' : amber ? 'watch' : green && !later ? 'ok' : 'none'}"><b>${esc(z)}</b><span>${red ? `${red} tổ<i> cần mở</i>` : amber ? `${amber} tổ<i> ghi thêm</i>` : later ? `${later} tổ<i> chờ hẹn</i>` : green ? 'yên' : plan_ ? '<i>mở </i>theo lịch' : 'chưa đủ<i> bản ghi</i>'}</span></button></li>`;
          })
          .join(''),
      );
      zoneBox.hidden = !zones.length;
      const goes = (r) => (r.state === 'alarm' && !r.wait) || !!r.due;
      const line = (r) =>
        `<li class="fd-row"${r.wait ? ' data-wait' : ''} data-st="${r.state}" data-id="${esc(r.id)}"><i class="fd-lamp" role="img" aria-label="Đèn ${LAMP[r.state].toLowerCase()}"></i><div>
          <p class="fd-row__name"><b>${esc(r.name)}</b>${r.zone ? ` · ${esc(r.zone)}` : ''}</p><p class="fd-row__how">${r.due ? `<b>${r.due.late ? `Quá hẹn ${r.due.late} ngày` : 'Hẹn hôm nay'}:</b> ${esc(r.due.ask)}${r.reason ? '<br>' : ''}` : ''}${esc(r.reason.replace(/ so với lúc khỏe\.$/, '.'))}</p>${r.checked ? `<p class="fd-row__truth">Mở lần cuối ${stamp(r.checked.t)}: <b>${FOUND[r.checked.found]}</b>.${r.checked.again && !r.due ? ` Hẹn xem lại ${dayOf(r.checked.again)}.` : ''}</p>` : ''}</div>
          <button type="button" class="hv-btn${goes(r) ? ' hv-btn--go' : ''}" data-visit-go="${esc(r.id)}"${r.due ? ' data-visit-step-to="4"' : ''} aria-label="${goes(r) ? 'Mở ra xem' : 'Nghe thử'} ${esc(r.name)}">${goes(r) ? 'Mở ra xem' : 'Nghe thử'}</button>
          ${r.own ? `<p class="fd-row__more">${BOOK[needOf(r)] && !r.wait ? `<button type="button" data-plan="${esc(r.id)}">${BOOK[needOf(r)][0]}</button>` : ''}<button type="button" data-open-book="${esc(r.id)}">Mở sổ của tổ</button></p>` : ''}</li>`;
      const group = (state) => {
        const some = order.filter((r) => needOf(r) === state);
        return some.length
          ? `<li class="fd-group">${first(DO[state][0])}: ${some.length} tổ<span>${DO[state][1]}</span></li>${some.map(line).join('')}`
          : '';
      };
      const way = round();
      walkOn.hidden = !way.length;
      cardOn.classList.toggle('hv-btn--go', !way.length); // one thing to do first: the round, or else new recordings
      if (!way.length) walking = false;
      walkOn.setAttribute('aria-pressed', String(walking));
      walkOn.textContent = walking ? 'Cất lượt đi' : 'Xếp lượt đi';
      box.toggleAttribute('data-walking', walking);
      if (walking)
        sum.textContent = `Lượt đi: ${way.length} tổ, chừng ${spent(way.length * each() + (way.length - 1) * WALK)}.`;
      html(
        list,
        walking
          ? walkList(way)
          : rows.length
            ? `${group('hush')}${due.length ? `<li class="fd-group">Tới hẹn xem lại: ${due.length} tổ<span>Lần mở trước đã hẹn.</span></li>${due.map(line).join('')}` : ''}${group('alarm')}${group('watch')}${waiting.length ? `<li class="fd-group">Đã mở, chờ ngày hẹn: ${waiting.length} tổ<span>Tới ngày, trang sẽ nhắc.</span></li>${waiting.map(line).join('')}` : ''}`
            : `<li class="fd-none"><p>Sổ nằm ngay trong máy này, không cần tài khoản. Bắt đầu bằng một trong ba cách:</p><ul class="fd-begin"><li><button type="button" class="hv-btn hv-btn--go" data-card-go="setup">Lập trại</button><span>Khai mấy khu, mỗi khu mấy tổ.</span></li><li><button type="button" class="hv-btn" data-card-go="pick">Đưa bản ghi vào</button><span>Đã có thẻ nhớ: chọn cả thư mục, trang tự nhận tổ và giờ ghi.</span></li><li><button type="button" class="hv-btn" data-book-open>Mở sổ đã lưu</button><span>Chuyển từ máy khác sang.</span></li></ul></li>`,
      );
      if (own) {
        const old = app.backup() ? Math.floor((new Date(today_()) - new Date(app.backup())) / DAY) : null,
          much = sum_(rows, (r) => r.hive.entries.length) > 40;
        $('[data-book-save]', box).textContent =
          `Sao lưu sổ${much && (old == null || old > 6) ? (old == null ? ' (chưa lưu lần nào)' : ` (lần cuối ${old} ngày trước)`) : ''}`;
      }
      html(
        rest,
        `${own ? schedule() : ''}${fold('native', 'ong nội, mở theo lịch')}${fold('none', 'chưa đủ bản ghi')}${fold('ok', 'chưa cần mở')}`,
      );
      tags.forEach((t, i) => {
        const r = drawn[i];
        html(
          t,
          !r || !(walking ? way.includes(r) : asks(r))
            ? ''
            : `<span data-st="${r.state}">${walking ? `<b>${way.indexOf(r) + 1}</b>` : ''}<i>${/^Tổ \S/.test(r.name) ? `<em>Tổ </em>${esc(r.name.slice(3))}` : esc(r.name)}</i></span>`,
        );
      });
      signs.forEach((t, k) => html(t, zones[k] ? `<span>${esc(zones[k])}</span>` : ''));
      ground();
      yard.with(paint);
      tellScore();
      visit?.refresh();
    }
    /**
     * The round of the day: every hive to open, zone after zone, the zone with most of them first. A hive that looked ill last time
     * comes last of all, so that nothing is carried from it to the others. The regular openings, when taken along, follow the red hives.
     */
    const sickLast = (r) => ['brood', 'mite'].includes(r.checked?.found),
      calls = (r) =>
        (r.state === 'alarm' && (!r.wait || opened(r))) || !!r.due || r.lot || (regular && (r.turn || opened(r)));
    function round() {
      const open = rows.filter(calls),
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
    const each = () => Number($('[data-lab-m]')?.value) || 12, // minutes for a hive, as the keeper set them where he counts his hours
      WALK = 2; // and from one to the next
    const opened = (r) => r.own && r.checked && r.checked.t.slice(0, 10) === today_(),
      sum_ = (list_, f) => list_.reduce((n, x) => n + f(x), 0);
    /**
     * Hives under a green lamp that may be drawn by lot: not opened for two weeks. Only they can show how much the machine
     * misses, for nobody opens a hive that nothing speaks against.
     */
    const forLot = () =>
      rows.filter(
        (r) =>
          r.own && r.state === 'ok' && !r.due && !r.lot && !(r.checked && wall(r.checked.t) > Date.now() - 14 * DAY),
      );
    function drawLot() {
      const some = forLot(),
        r = some[Math.floor(Math.random() * some.length)];
      if (!r) return;
      r.hive.lot = today_();
      walking = true;
      app.save(r.hive);
    }
    const spent = (m) => (m < 60 ? `${m} phút` : `${Math.floor(m / 60)} giờ${m % 60 ? ` ${m % 60} phút` : ''}`);
    /** The round as a list: a number and an hour for each hive, what to carry, and the way on. */
    function walkList(list_) {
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
          <button type="button" class="hv-btn${i ? '' : ' hv-btn--go'}" data-visit-go="${esc(r.id)}" data-visit-step-to="${r.due ? 4 : 2}" aria-label="Mở ${esc(r.name)}">${i ? 'Mở' : 'Bắt đầu'}</button></li>`;
        })
        .join('')}${
        forLot().length
          ? `<li class="fd-walk__lot"><button type="button" class="hv-btn hv-btn--sm" data-lot>Bốc thăm thêm một tổ đèn xanh</button><span>Chỉ mở tổ đỏ thì không biết máy bỏ sót bao nhiêu.</span></li>`
          : ''
      }`;
    }
    /** One's own yard from above, drawn flat: it stands where the 3D yard is not here yet, or cannot be. */
    function ground() {
      plan.hidden = farm !== 'own';
      if (plan.hidden) return;
      plan.toggleAttribute('data-few', rows.length <= 24); // room for larger squares
      const hive_ = (r) =>
        `<button type="button" data-visit-go="${esc(r.id)}" data-st="${r.wait ? 'none' : r.state}" aria-label="${esc(r.name)}, đèn ${LAMP[r.state].toLowerCase()}${r.wait ? ', đã mở, chờ ngày hẹn' : ''}">${esc(r.name.replace(/^Tổ (?=\S)/, '').slice(0, 5))}</button>`;
      html(
        plan,
        rows.length
          ? (zones.length ? zones : [''])
              .map((z) => {
                const here = rows.filter((r) => !zones.length || r.zone === z);
                return `<div data-st="${['alarm', 'watch'].find((k) => here.some((r) => r.state === k && !r.wait)) || 'none'}">${z ? `<b>${esc(z)}</b>` : ''}<p>${here.map(hive_).join('')}</p></div>`;
              })
              .join('')
          : '<p class="fd-plan__none">Trại của bạn sẽ hiện ở đây.</p>',
      );
    }
    const plain = () =>
      drawn.map((r) => ({
        state: r.wait ? 'none' : r.state,
        zone: Math.max(0, zones.indexOf(r.zone)),
        still: !!r.hush, // no bees at its door
      }));
    const paint = (s) => {
      s.set(rows.length ? plain() : [{ state: 'none' }], zones);
      s.route(
        walking
          ? round()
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
      if (r) visit?.open(r, { scroll: true, step });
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
      } else if (b.dataset.cardGo) card?.open(b.dataset.cardGo);
      else if ('bookSave' in b.dataset) card?.save().then((t) => (msg.textContent = t));
      else if ('bookOpen' in b.dataset) card?.unpack((t) => (msg.textContent = t));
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
        list.scrollTop = 0;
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
      every = Number(ev.target.value);
      try {
        localStorage.setItem('nghe-to:lich', String(every));
      } catch {
        /* then it holds until the page is closed */
      }
      draw();
      $('[data-every]', rest)?.focus(); // the list was written anew under the hand
    });
    $('[data-today-send]').addEventListener('click', async () => {
      msg.textContent = await share(letter());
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
      const p = await paper();
      if (what === 'list') await p.list(rows, round());
      else if (what === 'sheet') await p.sheet();
      else msg.textContent = await p.labels(rows);
    });
    $('[data-lab-m]')?.addEventListener('input', () => {
      if (walking) draw();
    });
    const place = () => (farm === 'own' ? '' : ' (trại ví dụ)');
    /** The list as a short message: which hives and where, why, what to do. */
    function letter() {
      const d = new Date(),
        pick = (s) => rows.filter((r) => needOf(r) === s && !r.wait && !r.due), // each hive once, in the group that says what to do
        small = (t) => t.charAt(0).toLowerCase() + t.slice(1),
        names = (list) => list.map((r) => r.name).join(', '),
        l = [
          `Nghe Tổ${place()}, ${pad2(d.getDate())}/${pad2(d.getMonth() + 1)} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`,
        ];
      if (pick('hush').length)
        l.push(
          'RA XEM NGAY HÔM NAY, tổ gần như im tiếng:',
          ...pick('hush').map((r) => `- ${inZone(r)}: ${small(r.reason)}`),
          'Xem ong còn ra vào cửa không. Hết ong là đàn đã bỏ đi hoặc đã chết; còn ong thì xem micro.',
        );
      if (pick('alarm').length) {
        l.push('MỞ TỔ hôm nay hoặc ngày mai, nghi ong chúa có vấn đề. Đi theo thứ tự:');
        round()
          .filter((r) => pick('alarm').includes(r))
          .forEach((r, i) =>
            l.push(
              `${i + 1}. ${inZone(r)}: ${small(r.reason)}${sickLast(r) ? ' Lần trước nghi bệnh, mở sau cùng.' : ''}`,
            ),
          );
        l.push('Tìm ong chúa, trứng mới, mũ chúa.');
      }
      const again = rows.filter((r) => r.due);
      if (again.length) l.push('TỚI HẸN XEM LẠI:', ...again.map((r) => `- ${inZone(r)}: ${r.due.ask}`));
      if (pick('watch').length) l.push(`GHI ÂM THÊM 1–2 ngày: ${pick('watch').map(inZone).join('; ')}.`);
      const wait = rows.filter((r) => r.wait);
      if (wait.length)
        l.push(
          'ĐÃ MỞ, CHỜ NGÀY HẸN:',
          ...wait.map((r) => `- ${inZone(r)}: ${FOUND[r.checked.found]}, xem lại ${dayOf(r.checked.again)}.`),
        );
      const turn = rows.filter((r) => r.turn);
      const spans = new Set(turn.map(everyOf));
      if (turn.length)
        l.push(
          `TỚI LỊCH MỞ ĐỊNH KỲ${spans.size === 1 ? `, quá ${[...spans][0]} ngày chưa mở` : ''}: ${turn.map(inZone).join('; ')}.`,
        );
      if (pick('native').length) l.push(`Ong nội, mở theo lịch: ${names(pick('native'))}.`);
      if (pick('none').length) l.push(`Chưa đủ bản ghi: ${names(pick('none'))}.`);
      if (pick('ok').length) l.push(`Chưa cần mở: ${names(pick('ok'))}.`);
      l.push('Máy có thể nhầm, nhất là sau mưa to, gió lớn. Mở tổ mới biết chắc.');
      return l.join('\n');
    }
    app.letter = letter;
    document.addEventListener('click', (ev) => {
      if (ev.target.closest('[data-own-go]')) card?.open('pick'); // "put the whole card in", from anywhere on the page
      if (ev.target.closest('[data-visit-miss] [data-book-open]')) card?.unpack((t) => (msg.textContent = t));
    });
    reader.ready(() => {
      speak.hidden = !reader.can();
    });
    speak.addEventListener('click', () => {
      if (reader.talking()) reader.stop();
      else
        reader.say(
          rows
            .slice()
            .sort((a, b) => RANK[a.state] - RANK[b.state])
            .filter((r) => r.state !== 'ok' || r.due)
            .map((r) =>
              r.wait
                ? `${inZone(r)}. Đã mở, hẹn xem lại ${dayOf(r.checked.again)}.`
                : `${inZone(r)}. ${r.due ? `Tới hẹn xem lại: ${r.due.ask}` : ''} ${r.title}. ${r.state === 'alarm' ? `${r.reason} ${r.how}` : ''}`,
            )
            .join(' '),
        );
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
            } else visit?.open(drawn[i]);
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
  }

  // ================================================================ opening a hive: the sound, the places to look at, what was found
  async function openHives() {
    const [m, acts] = await Promise.all([import(at(D.files.visit)), import(at(D.files.acts))]);
    visit = m.start({
      ...app,
      acts,
      reader,
      calm: reduced,
      kit: { base, tag },
      lazy3d,
      farWord,
      sinceWord,
      rowsNow: () => app.rowsNow(),
      /** The two sounds of a hive: healthy, and the one its lamp rests on, with the second of the marked place. */
      async soundsOf(r) {
        if (r.own) return app.soundsFor(r.hive);
        const well = D.samples.find((x) => x.hive === r.sample.hive && x.notes.status === 0 && x.id !== r.id);
        return {
          now: { url: at(r.sample.file), when: r.sample.time, at: r.at },
          ...(well ? { well: { url: at(well.file), when: well.time, at: null } } : {}),
        };
      },
      /** What the keeper saw goes into the notebook. */
      found(r, what, next) {
        found(r.hive, what, next);
        app.redraw();
      },
      /** The day to look again, for the phone's own calendar: what to look for, and what each answer means. */
      book(r, day, ask, then) {
        const [h, m] = ($('[data-cal-time]')?.value || '06:30').split(':').map(Number),
          from = new Date(`${day}T00:00`);
        from.setHours(h, m);
        calendar(
          {
            title: `Xem lại ${inZone(r)}: ${ask}`,
            note: then.map(([k, v]) => `${k}: ${v}`).join(' '),
            at: [from, new Date(+from + 15 * 60e3)],
          },
          'nghe-to-xem-lai',
        );
      },
    });
    let wanted = new URLSearchParams(location.search).get('to'); // a tap on a reminder names its hive
    const byName = (h) => [h.zone, h.name].filter(Boolean).map(app.B.keyOf).join('/'); // as the label on its box writes it
    const seek = () => {
      const h =
        wanted && [...app.hives(), ...D.yard.hives].find((x) => x.id === wanted || (x.name && byName(x) === wanted));
      if (!h) return false;
      $('[data-visit-miss]').hidden = true;
      app.goVisit(h.id);
      wanted = null;
      return true;
    };
    // a label read by a phone that does not hold this yard's notebook: say so, rather than show the example as if it were that hive
    const missing = () =>
      setTimeout(() => {
        $('[data-visit-miss]').hidden = !wanted;
      }, 4000);
    if (!seek()) visit.refresh();
    if (wanted) missing();
    document.addEventListener('nghe-to:book', seek); // the station's own hives come in a moment later
    /** A tap on a reminder while the page is open: the hive it names, or the list of the day. */
    app.follow = (url) => {
      const to = new URL(url, location.href);
      wanted = to.searchParams.get('to');
      if (seek()) return;
      app.go($(to.hash || '#hom-nay') || $('#hom-nay'));
      if (wanted) missing();
    };
    navigator.serviceWorker?.addEventListener('message', (e) => {
      if (!e.data?.go) return;
      e.ports[0]?.postMessage('opened');
      app.follow(e.data.go);
    });
  }

  /** A whole memory card at once, a yard set up in one go, the notebook put into a file (card.js). */
  async function openCard() {
    const m = await import(at(D.files.card));
    card = m.start({ ...app, own: () => app.own(), stateOf, touch });
    app.aboutOf = (file) => m.aboutOf(file, app.B);
    app.takeCard = card.take;
    app.listening = () => card.busy;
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

  $('[data-print="mount"]')?.addEventListener('click', async () => (await paper()).mount(app.hives()));
  /** What goes on paper (paper.js): the list of the day, the labels, the sheets for the shed and for the day of mounting. Fetched when somebody prints. */
  const paper = async () => {
    const [m, { drawn }, acts] = await Promise.all(['paper', 'qr', 'acts'].map((k) => import(at(D.files[k]))));
    return m.start({
      ...{ esc, keyOf: app.B.keyOf, LAMP, RANK, DO, drawn, acts },
      least: R.monitor_min_recordings,
      day: R.monitor_hours,
      whole: R.mark_hours,
      picture: (id) => `${base}move-${id}.webp${tag}`,
      scene: (id) => `${base}${id}.webp${tag}`,
      door: app.door,
    });
  };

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
      kits = JSON.parse($('[data-pay]').dataset.kits),
      share = JSON.parse($('[data-share]').dataset.share),
      most = touch ? 60 : 150;
    let hives = [];
    const yard = lazy3d(host, (S) => S.mountYard(host, { base, tag, hives, max: most, el: 0.62, az: 0.5, bees: 0 })),
      put = (s) => s.set(hives);
    const h = (x) =>
        x >= 10
          ? String(Math.round(x)).replace(/\B(?=(\d{3})+$)/g, '.')
          : String(Math.round(x * 2) / 2).replace('.', ','),
      span = (a, b) => (h(a) === h(b) ? h(a) : `${h(a)} đến ${h(b)}`);
    function draw() {
      const n = Number(get('n').value),
        m = Number(get('m').value),
        r = Number(get('r').value),
        c = Number(get('c').value),
        wage = Number(get('w').value);
      $('[data-lab-n-out]').textContent = n;
      $('[data-lab-m-out]').textContent = `${m} phút`;
      $('[data-lab-r-out]').textContent = `${r} lượt`;
      $('[data-lab-c-out]').textContent = c ? `${h(c)} phút` : '0, có trạm';
      $('[data-lab-w-out]').textContent = dong(wage);
      const full = (n * m * r) / 60,
        some = (f) => (n * (m * (1 + (r - 1) * f) + c * r)) / 60,
        a = Math.round(n * lo),
        b = Math.round(n * hi);
      html(out, saved({ n, r, c, full, best: some(lo), worst: some(hi), a, b, h, span }));
      const pay = worth({ n, full, best: some(lo), worst: some(hi), wage, kits, share, card: c * r });
      $('[data-pay-sum]').textContent = pay.sum;
      html($('[data-pay-bars]'), pay.bars);
      html($('[data-share-bars]'), pay.share);
      key.textContent =
        r < 2
          ? 'Mỗi tháng chỉ mở một lượt thì không đỡ giờ nào; cái được là biết sớm hơn giữa hai lần mở.'
          : full <= some(lo)
            ? 'Công lấy thẻ ăn hết phần đỡ được. Để trạm ở trại tự lấy tiếng thì mới lợi.'
            : `Trại ${n} tổ, mở ${r} lượt mỗi tháng: đỡ khoảng ${span(Math.max(0, full - some(hi)), full - some(lo))} giờ mỗi tháng.`;
      const each = Math.ceil(n / most),
        shown = Math.round(n / each),
        flagged = Math.round(shown * lo),
        alarmed = Math.round(shown * red),
        pick = Array.from({ length: shown }, (_, i) => [(i * 0.754877666 + 0.31) % 1, i])
          .sort((p, q) => p[0] - q[0])
          .map((p) => p[1]),
        turn = new Map(pick.map((i, k) => [i, k]));
      hives = Array.from({ length: shown }, (_, i) => ({
        state: turn.get(i) < alarmed ? 'alarm' : turn.get(i) < flagged ? 'watch' : 'ok',
      }));
      yard.with(put);
      cap.innerHTML = `Một lượt: máy nhắc <b>${a === b ? a : `${a} đến ${b}`} tổ</b>, không phải mở cả ${n} tổ.${each > 1 ? ` Mỗi thùng trong hình là ${each} tổ.` : ''}`;
    }
    for (const k of ['n', 'm', 'r', 'c', 'w']) get(k).addEventListener('input', draw);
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
    let have = '', // the stamp of the notebook that this page has: the station answers 304 until it has written a newer one
      giving = false;
    const there = new Set(), // the openings that the station knows of
      mark = (id, c) => `${id}|${c.t}|${c.found}`;
    /** What was found in the station's hives goes to the station: the other phones of the yard and its morning message know it then.
     *  A phone that was out of reach tells it the next time. */
    const give = async () => {
      if (giving) return;
      giving = true;
      try {
        for (const h of app.hives().filter((x) => x.id.startsWith('tram:')))
          for (const c of (h.checks || []).filter((x) => !there.has(mark(h.id, x)))) {
            const r = await fetch(`api/mo/${encodeURIComponent(h.id.slice(5))}`, {
              method: 'PUT',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(c),
            });
            if (r.status < 500 && r.status !== 401) there.add(mark(h.id, c)); // written down, or refused for good
          }
      } catch {
        /* out of reach: with the next minute */
      }
      giving = false;
    };
    app.tellStation = give;
    // ---- a yard with a code asks every new phone for it, once
    const lock = $('[data-lock]'),
      code = $('[data-lock-ma]'),
      say = $('[data-lock-say]');
    let tried = false; // the code that came with the address, from the square on the station's own screen
    const enter = async (ma) => {
      try {
        const r = await fetch('api/vao', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ma }),
        });
        if (r.ok) {
          lock.hidden = true;
          say.textContent = code.value = '';
          await pull();
          return;
        }
        say.textContent = (await r.json()).detail || 'Chưa vào được.';
      } catch {
        say.textContent = 'Không tới được máy trạm. Xem điện thoại có đang ở Wi-Fi của trại không.';
      }
      lock.hidden = false;
      code.select();
    };
    const shut = () => {
      const here = new URL(location.href),
        ma = here.searchParams.get('ma');
      if (ma && !tried) {
        tried = true;
        here.searchParams.delete('ma');
        history.replaceState(history.state, '', here); // not to be sent on with the address
        return enter(ma);
      }
      lock.hidden = false;
    };
    lock.addEventListener('submit', (ev) => {
      ev.preventDefault();
      if (code.value.trim()) enter(code.value);
      else code.focus();
    });
    // ---- lamps of this morning must not pass for lamps of now: a page left open says so when the station does not answer
    let heard = new Date(),
      missed = 0;
    const reach = (answered) => {
      if (answered) heard = new Date();
      missed = answered ? 0 : missed + 1;
      if (missed === 1) setTimeout(pull, 4e3); // a phone that has just woken up has no Wi-Fi yet
      const two = (n) => String(n).padStart(2, '0'),
        today = heard.toDateString() === new Date().toDateString(),
        since = `${two(heard.getHours())}:${two(heard.getMinutes())}${today ? '' : ` ngày ${two(heard.getDate())}/${two(heard.getMonth() + 1)}`}`;
      for (const p of document.querySelectorAll('[data-cut]')) {
        p.hidden = missed < 2;
        p.innerHTML = p.hidden
          ? ''
          : `<b>Chưa nối được với trạm từ ${since}.</b> Đèn trên trang là của lúc đó. Đứng xa Wi-Fi thì cứ dùng tiếp; đứng ngay gần trạm mà vẫn thấy dòng này thì xem máy trạm còn chạy không.`;
      }
    };
    const pull = async () => {
      try {
        const r = await fetch('api/yard', have ? { headers: { 'If-None-Match': have } } : {});
        reach(true);
        if (r.status === 401) return await shut();
        if (r.status === 304) give();
        if (!r.ok) return;
        const got = await r.json();
        for (const s of got.hives) for (const c of s.checks || []) there.add(mark(s.id, c));
        // a phone has come through that door already; the station's own computer knows itself by another name
        app.door = /^(localhost|127\.|\[::1\])/.test(location.hostname) ? got.door || '' : '';
        app.doorCode = got.ma || ''; // told only on the station's own computer
        $('[data-door-go]').hidden = !app.door;
        app.fromStation(got.hives);
        have = r.headers.get('ETag') || '';
        give();
      } catch {
        reach(false); // the last hives stand
      }
    };
    pull();
    setInterval(() => {
      if (!document.hidden) pull();
    }, 60e3);
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) pull();
    });
  }

  /** Is this place too loud? Three sounds of one hive to hold a test recording against, by ear and on the same phone: its small loudspeaker
   *  swallows most of an engine. They are kept with the page, for this is done beside the hive, where there may be no network. */
  function place() {
    const box = $('[data-loud]'),
      kept = new Map();
    let on = null, // the button whose sound is playing
      turn = 0;
    const press = (b) => {
      for (const x of $$('[data-near]', box)) {
        x.setAttribute('aria-pressed', String(x === b));
        x.closest('.fd-voice').toggleAttribute('data-on', x === b);
      }
      on = b;
    };
    const ear = new app.Ear(() => press(null));
    async function load(url) {
      if (!kept.has(url)) {
        const r = await fetch(at(url));
        if (!r.ok) throw new Error(String(r.status));
        kept.set(url, await app.decode(await r.arrayBuffer()));
      }
      return kept.get(url).buffer;
    }
    box.addEventListener('click', async (ev) => {
      const b = ev.target.closest('[data-near]'),
        say = $('[data-loud-msg]', box),
        mine = ++turn;
      if (!b) return;
      if (b === on) return ear.stop();
      ear.open(); // inside the tap, or a phone stays silent
      say.textContent = '';
      try {
        const buffer = await load(b.dataset.near);
        if (mine !== turn) return;
        ear.play(buffer, { piece: [0, buffer.duration] });
        press(b);
      } catch {
        say.textContent = 'Chưa tải được tiếng này. Kiểm tra kết nối rồi bấm lại.';
      }
    });
    const hush = () => {
      turn++;
      if (on) ear.stop();
    };
    new IntersectionObserver((e) => e.at(-1).isIntersecting || hush()).observe(box);
    document.addEventListener('visibilitychange', () => document.hidden && hush());
  }

  hero();
  today();
  place();
  openHives();
  openCard();
  notebook();
  alerts();
  labour();
  light();
  offline();
  station();
}

/** The answer of the hours: what a month takes now, what it takes with the reminders, and what is left over. */
export function saved({ n, r, c, full, best, worst, h, span }) {
  const w = (x) => `${Math.min(100, Math.max(1, (x / full) * 100)).toFixed(1)}%`,
    left = (x) => Math.max(0, full - x);
  return `<p class="fd-save"><b>${r > 1 ? `${span(left(worst), left(best))} giờ` : '0 giờ'}</b><span>đỡ được mỗi tháng cho trại ${n} tổ</span></p><ul class="fd-bars"><li><p><span>Mở cả trại mọi lượt</span><b>${h(full)} giờ</b></p><div class="fd-bar"><i style="--w:100%"></i></div></li><li><p><span>Một lượt cả trại, còn lại mở theo lời nhắc${c ? ', cộng công lấy thẻ' : ''}</span><b>${span(best, worst)} giờ</b></p><div class="fd-bar fd-bar--with"><u style="--w:${w(worst)}"></u><i style="--w:${w(best)}"></i></div></li></ul>`;
}

/** Money given in thousands of dong, as the page rounds it: to ten thousand below a million, then to a hundred thousand. */
export function dong(low, high = low) {
  const one = (k) =>
      k < 995
        ? [k >= 5 ? `${Math.floor(k / 10 + 0.5) * 10}.000` : '0', 'đồng']
        : [String(Math.floor(k / 100 + 0.5) / 10).replace('.', ','), 'triệu đồng'],
    [a, unit] = one(low),
    [b, last] = one(high);
  return a === b && unit === last
    ? `${b} ${last}`
    : unit === last
      ? `${a} đến ${b} ${last}`
      : `${a} ${unit} đến ${b} ${last}`;
}

/** What the hours saved at one hive are worth after two years, against the price of each recorder. A box that serves k hives (`share`) is
 *  carried to the next one every day, a minute each time, instead of the walk for the cards (`card`, minutes a month at one hive). */
export function worth({ n, full, best, worst, wage, kits, share = [], card = 0 }) {
  const minutes = [worst, best].map((x) => ((full - x) / n) * 60),
    money = (list) => list.map((x) => (Math.max(0, x) / 60) * 12 * 2 * wage),
    w = (x, price) => `${Math.min(100, (x / price) * 100).toFixed(1)}%`,
    bar = (name, price, has) => {
      const [a, b] = has.map((x) => Math.min(100, Math.floor((x / price) * 100 + 0.5)));
      return `<li><p><span>${name}</span><b>${a === 100 ? 'trả hết' : a === b ? `${b}%` : `${a} đến ${b}%`}</b></p><div class="fd-bar fd-bar--with"><u style="--w:${w(has[1], price)}"></u><i style="--w:${w(has[0], price)}"></i></div></li>`;
    };
  return {
    sum: dong(...money(minutes)),
    bars: kits.map(([name, price]) => bar(name, price, money(minutes))).join(''),
    share: share
      .map(([name, late, price, k]) =>
        bar(`${name}<small>${late}</small>`, price, money(minutes.map((x) => x + card - 30 / k))),
      )
      .join(''),
  };
}
