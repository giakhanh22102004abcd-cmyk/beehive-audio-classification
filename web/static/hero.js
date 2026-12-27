// Nghe Tổ, the first screen: one real hive over nine days, its lamp, and the model that opens in front of the reader.

export function start(app, K) {
  const { D, R, $, $$, stamp, demos, at } = app,
    { DAY, HOUR, LAMP, FACT, reduced, thin, DO, html, readAt, bars, deeds, squeeze, reasonAt, lazy3d, base, tag } = K;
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
      word = r.state === 'none' ? 'thiếu bản ghi' : { alarm: 'mở ra xem', watch: 'ghi âm thêm', ok: DO.ok[0] }[r.state];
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
      `<i class="fd-lamp"></i><b>${LAMP[r.state]}: ${word}</b><span>${where}</span><span>${r.fact == null ? '' : FACT[r.fact]}</span>`,
    );
    range.setAttribute('aria-valuetext', `${stamp(ms)}, đèn ${LAMP[r.state].toLowerCase()}, ${where}`);
    box.dataset.lamp = r.state;
    // a reason for every colour, the calm ones too: the bar keeps its height while the days run through it
    const reason = reasonAt(d, r);
    html(
      because,
      reason
        ? `Vì sao: ${reason.charAt(0).toLowerCase()}${reason.slice(1)} <a href="#mo-to">Mở tổ ra xem</a>`
        : r.state === 'none'
          ? `Vì sao: đèn cần ít nhất ${R.monitor_min_recordings} bản ghi trong 24 giờ.`
          : 'Vì sao: đàn vẫn kêu như lúc khỏe.',
    );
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
