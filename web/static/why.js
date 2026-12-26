// Nghe Tổ, the reason of a lamp: which band of the sound moved it, where in a minute the machine reacted,
// and that very place to listen to, beside the same hive when it was well.
//
// A reason is the model's own arithmetic (engine.js `why`, src/beehive/explain.py), never a guess written here.
// The numbers come from data/why.json and from the notebook; none is written in this file.

const HOUR = 3600e3,
  DAY = 24 * HOUR;
const EDGES = [50, 150, 300, 600, 1200, 2400, 4000]; // the six bands, in Hz (features.REGIONS)
const WHOLE = 6; // the seventh share: what reads the whole sound at once
const TOP = 1200; // the picture shows 0 to 1,200 Hz: everything below it can be seen, and heard on a phone
const RATE = 8000;

// ------------------------------------------------------------------ the picture of a sound
const N = 1024,
  WINDOW = Float64Array.from({ length: N }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / N));
/** Power of one window, by a plain radix-2 transform. */
function power(re, im, out) {
  for (let i = 1, j = 0; i < N; i++) {
    let bit = N >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      const t = re[i];
      re[i] = re[j];
      re[j] = t;
    }
  }
  for (let len = 2; len <= N; len <<= 1) {
    const half = len >> 1,
      a = (-2 * Math.PI) / len;
    for (let k = 0; k < half; k++) {
      const c = Math.cos(a * k),
        s = Math.sin(a * k);
      for (let i = k; i < N; i += len) {
        const j = i + half,
          x = re[j] * c - im[j] * s,
          y = re[j] * s + im[j] * c;
        re[j] = re[i] - x;
        im[j] = im[i] - y;
        re[i] += x;
        im[i] += y;
      }
    }
  }
  for (let k = 0; k < out.length; k++) out[k] = re[k] * re[k] + im[k] * im[k];
}
// from the panel's black through the page's bronze to white: louder is lighter
const RAMP = [
  [0, 17, 16, 15],
  [0.3, 52, 36, 27],
  [0.55, 134, 84, 45],
  [0.78, 236, 168, 84],
  [1, 255, 246, 226],
];
const COLOUR = Array.from({ length: 256 }, (_, i) => {
  const v = i / 255,
    k = Math.max(
      1,
      RAMP.findIndex((r) => r[0] >= v),
    ),
    [a, b] = [RAMP[k - 1], RAMP[k]],
    f = (v - a[0]) / (b[0] - a[0]);
  return [1, 2, 3].map((c) => Math.round(a[c] + f * (b[c] - a[c])));
});
/** Draw 0 to TOP Hz of a sound: time across, pitch up, each clip against its own middle loudness. */
export function picture(canvas, y, rate) {
  const bins = Math.ceil((TOP * N) / rate),
    cols = Math.min(900, Math.floor((y.length - N) / 160)),
    hop = (y.length - N) / (cols - 1),
    db = new Float32Array(cols * bins),
    re = new Float64Array(N),
    im = new Float64Array(N),
    out = new Float64Array(bins);
  for (let c = 0; c < cols; c++) {
    const at = Math.round(c * hop);
    for (let i = 0; i < N; i++) {
      re[i] = y[at + i] * WINDOW[i];
      im[i] = 0;
    }
    power(re, im, out);
    for (let k = 0; k < bins; k++) db[c * bins + k] = 10 * Math.log10(out[k] + 1e-9);
  }
  const middle = Float32Array.from(db).sort()[db.length >> 1],
    img = new ImageData(cols, bins);
  for (let c = 0; c < cols; c++)
    for (let k = 0; k < bins; k++) {
      const v = Math.max(0, Math.min(255, Math.round(((db[c * bins + k] - middle + 7) / 34) * 255))),
        o = 4 * ((bins - 1 - k) * cols + c);
      img.data.set(COLOUR[v], o);
      img.data[o + 3] = 255;
    }
  const small = Object.assign(document.createElement('canvas'), { width: cols, height: bins });
  small.getContext('2d').putImageData(img, 0, 0);
  const g = canvas.getContext('2d');
  g.imageSmoothingQuality = 'high';
  g.drawImage(small, 0, 0, canvas.width, canvas.height);
}

/** A sound file as the browser reads it, and as about 8,000 samples a second for the picture. */
export async function decode(bytes) {
  const Off = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  let buffer = null;
  for (const rate of [RATE, 44100]) {
    try {
      buffer = await new Promise((ok, no) => new Off(1, 1, rate).decodeAudioData(bytes.slice(0), ok, no)?.catch?.(no)); // an old phone knows no 8 kHz
      break;
    } catch {}
  }
  if (!buffer) throw new Error('unreadable');
  const all = buffer.getChannelData(0),
    k = Math.max(1, Math.floor(buffer.sampleRate / RATE)),
    y =
      k === 1
        ? all
        : Float32Array.from(
            { length: Math.floor(all.length / k) },
            (_, i) => all.subarray(i * k, i * k + k).reduce((a, b) => a + b, 0) / k,
          );
  let sq = 0;
  for (let i = 0; i < y.length; i++) sq += y[i] * y[i];
  return {
    buffer,
    y,
    rate: buffer.sampleRate / k,
    level: Math.min(6, 0.12 / Math.max(Math.sqrt(sq / y.length), 1e-4)),
  }; // the same loudness for every sound: only its manner differs
}

// ------------------------------------------------------------------ the ear
/** Plays one sound at a time: all of it, or one piece over and over; with everything, or with one band only. */
export class Ear {
  constructor(onStop) {
    this.onStop = onStop;
    this.only = false;
  }
  open() {
    if (!this.ctx) {
      const c = (this.ctx = new (window.AudioContext || window.webkitAudioContext)()),
        cut = (type, hz) => {
          const n = c.createBiquadFilter();
          n.type = type;
          n.frequency.value = hz;
          return n;
        },
        chain = [
          cut('highpass', EDGES[2]),
          cut('highpass', EDGES[2]),
          cut('lowpass', EDGES[3]),
          cut('lowpass', EDGES[3]),
        ];
      this.all = c.createGain();
      this.band = c.createGain();
      chain.forEach((n, i) => n.connect(chain[i + 1] || this.band));
      this.first = chain[0];
      this.meter = c.createAnalyser();
      this.meter.fftSize = 1024;
      this.all.connect(this.meter);
      this.band.connect(this.meter);
      this.meter.connect(c.destination);
    }
    this.ctx.resume();
    return this.ctx;
  }
  mix() {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.all.gain.setTargetAtTime(this.only ? 0 : 1, t, 0.03);
    this.band.gain.setTargetAtTime(this.only ? 1.9 : 0, t, 0.03); // one band alone is quieter: brought up again
  }
  /** ``piece`` = [from, to] in seconds repeats that piece; without it the sound runs from ``from`` to its end. */
  play(buffer, { from = 0, piece = null, level = 1 } = {}) {
    const c = this.open(),
      s = c.createBufferSource(),
      g = c.createGain(),
      t = c.currentTime;
    this.quiet();
    s.buffer = buffer;
    s.connect(g);
    g.connect(this.all);
    g.connect(this.first);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(level, t + 0.05);
    if (piece) Object.assign(s, { loop: true, loopStart: piece[0], loopEnd: Math.min(piece[1], buffer.duration) });
    const start = piece ? piece[0] : Math.min(from, Math.max(0, buffer.duration - 0.2));
    s.start(t, start);
    this.mix();
    const now = (this.now = { s, g, t, start, piece, length: buffer.duration });
    s.onended = () => {
      if (this.now === now) {
        this.now = null;
        this.onStop?.();
      }
    };
  }
  quiet() {
    if (!this.now) return;
    const { s, g } = this.now,
      t = this.ctx.currentTime;
    this.now = null;
    g.gain.cancelScheduledValues(t);
    g.gain.setTargetAtTime(0, t, 0.02);
    s.stop(t + 0.12);
  }
  stop() {
    this.quiet();
    this.onStop?.();
  }
  /** How loud it is at this moment, 0 to 1. */
  get loud() {
    if (!this.now) return 0;
    const x = (this.wave ??= new Float32Array(this.meter.fftSize));
    this.meter.getFloatTimeDomainData(x);
    return Math.min(1, Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length) / 0.24);
  }
  /** Where in the sound the listener is, in seconds; null when nothing plays. */
  get at() {
    if (!this.now) return null;
    const { t, start, piece, length } = this.now,
      run = this.ctx.currentTime - t;
    return piece ? piece[0] + (run % (Math.min(piece[1], length) - piece[0])) : Math.min(start + run, length);
  }
}

// ------------------------------------------------------------------ the reason in words and in bars
export function reasons(bands) {
  const top = (parts) => parts.indexOf(Math.max(...parts));
  return {
    top,
    key: 'Thanh sang phải: dải đó đẩy điểm lên. Sang trái: kéo điểm xuống.',
    name: (g) => bands[g][0],
    /** One line a keeper can read: the band that moved most away from the healthy sound; ``like`` adds what it sounds like. */
    line(parts, state, like = false) {
      const g = top(parts);
      if (state === 'ok' || parts[g] <= 0) return '';
      return `Vì sao: ${g === WHOLE ? bands[g][1] : `tiếng ở dải <b>${bands[g][0]}</b>${like ? ` (${bands[g][1]})` : ''}`} khác lúc khỏe nhiều nhất.`;
    },
    /** The day's score taken apart: one row a band, the sum under them. ``off`` holds the bands put back to healthy. */
    bars(parts, num, off = new Set()) {
      const most = Math.max(...parts.map(Math.abs), 0.1),
        g = top(parts);
      return `<ol class="fd-parts">${parts
        .map(
          (v, i) =>
            `<li${i === g ? ' data-top' : ''}${off.has(i) ? ' data-off' : ''}><span>${bands[i][0]}</span><i${v < 0 ? ' data-down' : ''} style="--v:${(Math.abs(v) / most).toFixed(3)}"></i><b>${v > 0 ? '+' : ''}${num(v)}</b></li>`,
        )
        .join('')}</ol>`;
    },
  };
}

/** The shares of the day that ends at ``ms``, as monitor() takes them: the last 24 hours minus the healthy hours. */
export function sharesAt(entries, ms) {
  const heard = entries.filter((e) => !e.mark && e.ms <= ms && e.ms > ms - DAY),
    healthy = entries.filter((e) => e.mark);
  if (!heard.length || !healthy.length || ![...heard, ...healthy].every((e) => e.parts)) return null;
  const mean = (list, g) => list.reduce((s, e) => s + e.parts[g], 0) / list.length;
  return Array.from({ length: WHOLE + 1 }, (_, g) => mean(heard, g) - mean(healthy, g));
}

/** The machine's map over the small picture of a recording: one square a band and a window, as strong as what it
 *  added, and the strongest one framed (of one ``band`` when asked). That picture has 64 Mel bands; ROWS says where each region starts. */
export const MAPPED = 72; // windows: a longer recording than six minutes has no map
const ROWS = [0, 2, 7, 15, 31, 50, 64].map((v) => (v / 64) * 100);
export function mapOf(why, windows, band = null) {
  const all = (why?.squares || []).flatMap((row, i) =>
      windows[i] && !windows[i].silent ? row.slice(0, WHOLE).map((v, g) => ({ i, g, v })) : [],
    ),
    strongest = (list) => list.reduce((a, b) => (b.v > (a?.v ?? 0.02) ? b : a), null), // less than 0.02 is no place at all
    first = strongest(all),
    hot = (band != null && strongest(all.filter((q) => q.g === band))) || first,
    most = first?.v;
  if (!hot) return { html: '', hot };
  const end = windows.at(-1).end,
    box = (i, g) =>
      `left:${((windows[i].start / end) * 100).toFixed(2)}%;width:${(((windows[i].end - windows[i].start) / end) * 100).toFixed(2)}%;bottom:${ROWS[g].toFixed(1)}%;height:${(ROWS[g + 1] - ROWS[g]).toFixed(1)}%`;
  let html = '';
  if (windows.length <= MAPPED)
    why.squares.forEach((row, i) =>
      row.slice(0, WHOLE).forEach((v, g) => {
        if (v > most * 0.08 && !windows[i].silent) html += `<i style="${box(i, g)};--v:${(v / most).toFixed(2)}"></i>`;
      }),
    );
  return { hot, html: `<span class="hv-map" aria-hidden="true">${html}<b style="${box(hot.i, hot.g)}"></b></span>` };
}

export function start(app) {
  const { D, R, $, $$, esc, num, stamp, wall, demos, at } = app;
  const FACT = {
    0: 'Chúa còn trong tổ',
    1: 'Chúa đã bị bắt ra',
    2: 'Đã thả chúa mới, đàn chưa nhận',
    3: 'Đàn đã nhận chúa mới',
  };
  let data = null,
    wait = null;
  /** The shares of the four sample hives and the spots to listen to, fetched once. */
  const load = () =>
    (wait ??= fetch(at(D.files.why))
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.json();
      })
      .then((d) => {
        for (const m of demos)
          m.entries.forEach((e, i) => {
            e.ms = wall(e.t);
            e.parts = d.hives[m.demo.id][i].map((v) => v / 1000);
          });
        data = { ...d, say: reasons(d.bands) };
        document.dispatchEvent(new Event('nghe-to:why'));
        return data;
      })
      .catch(() => {
        wait = null;
        return null;
      }));

  const box = $('[data-why]');
  if (box) stage();
  return { load, ready: () => data };

  function stage() {
    const canvas = $('canvas', box),
      see = $('[data-why-see]', box),
      pick = $('[data-why-pick]', box),
      squares = $('[data-why-squares]', box),
      hot = $('[data-why-hot]', box),
      head = $('[data-why-head]', box),
      spotBtn = $('[data-why-spot]', box),
      allBtn = $('[data-why-all]', box),
      onlyIn = $('[data-why-only]', box),
      note = $('[data-why-note]', box),
      lamp = $('[data-why-lamp]', box),
      say = $('[data-why-say]', box),
      parts = $('[data-why-parts]', box),
      rest = note.textContent;
    const sounds = new Map();
    let spots = [],
      now = null,
      mode = null, // 'spot', 'all' or null
      off = new Set(),
      asked = 0;
    const ear = new Ear(() => {
      mode = null;
      press();
    });
    const press = () => {
      for (const [b, m, on, idle] of [
        [spotBtn, 'spot', 'Dừng', now?.kind === 'calm' ? 'Nghe một đoạn' : 'Nghe đúng chỗ này'],
        [allBtn, 'all', 'Dừng', 'Nghe cả phút'],
      ]) {
        b.setAttribute('aria-pressed', String(mode === m));
        b.textContent = mode === m ? on : idle;
      }
      if (!mode) head.hidden = true;
    };
    async function sound(s) {
      if (!sounds.has(s.id))
        sounds.set(
          s.id,
          (async () => {
            const r = await fetch(at(s.file));
            if (!r.ok) throw new Error(String(r.status));
            return decode(await r.arrayBuffer());
          })().catch((e) => {
            sounds.delete(s.id);
            throw e;
          }),
        );
      return sounds.get(s.id);
    }
    const pieceOf = (s) => [s.at, s.at + 5];
    async function listen(m) {
      if (mode === m) {
        ear.stop();
        return;
      }
      const mine = ++asked,
        from = ear.at ?? 0;
      ear.open(); // inside the tap, or a phone stays silent
      try {
        const x = await sound(now);
        if (mine !== asked) return;
        mode = m;
        ear.play(
          x.buffer,
          m === 'spot' ? { piece: pieceOf(now), level: x.level } : { from: mode === 'all' ? from : 0, level: x.level },
        );
        press();
        run();
      } catch {
        note.textContent = 'Chưa tải được đoạn tiếng này. Kiểm tra kết nối rồi bấm lại.';
      }
    }
    function run() {
      const t = ear.at;
      if (t == null) return;
      head.hidden = false;
      head.style.left = `${((t / 60) * 100).toFixed(2)}%`;
      requestAnimationFrame(run);
    }
    const y = (hz) => `${(100 - (Math.min(hz, TOP) / TOP) * 100).toFixed(2)}%`;
    function draw(s) {
      const most = Math.max(...spots.flatMap((q) => q.squares.flatMap((r) => r.slice(0, 4))));
      squares.innerHTML = s.squares
        .flatMap((row, i) =>
          row
            .slice(0, 4)
            .map((v, g) =>
              v > most * 0.04
                ? `<i style="left:${((i / 12) * 100).toFixed(2)}%;top:${y(EDGES[g + 1])};bottom:calc(100% - ${y(EDGES[g])});--v:${Math.min(1, v / most).toFixed(2)}"></i>`
                : '',
            ),
        )
        .join('');
      hot.hidden = s.kind === 'calm';
      hot.style.left = `${((s.at / 60) * 100).toFixed(2)}%`;
      hot.dataset.side = s.at > 30 ? 'left' : 'right';
      const c = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(see.clientWidth * c);
      canvas.height = Math.round(see.clientHeight * c);
      see.dataset.wait = '';
      sound(s)
        .then((x) => {
          if (now !== s) return;
          picture(canvas, x.y, x.rate);
          delete see.dataset.wait;
        })
        .catch(() => {
          if (now === s) see.dataset.wait = 'Chưa tải được ảnh của đoạn này.';
        });
    }
    /** What stands beside the picture: the lamp, what is heard, what the keeper's log says. */
    function words(s) {
      const d = demos.find((m) => m.demo.id === s.hive),
        gone = wall(d.demo.events.find((e) => e.kind === 'queen_removed').t),
        after = Math.round((wall(s.time) - gone) / HOUR),
        state = s.kind === 'calm' ? 'ok' : 'alarm',
        calls = s.calls || [],
        hz = calls.length ? Math.round(calls.reduce((a, c) => a + c[2], 0) / calls.length / 10) * 10 : 0;
      lamp.dataset.st = state;
      lamp.innerHTML = `<i class="fd-lamp"></i><span>Tổ ${esc(s.hive)}, ${stamp(s.time)}</span><b>${s.kind === 'calm' ? 'Tổ đang khỏe' : s.kind === 'wrong' ? 'Đèn đỏ, nhưng máy nhầm' : 'Đèn đỏ: mở ra xem'}</b>`;
      const rows = [
        [
          'Nghe thấy',
          calls.length
            ? `${calls.length > 1 ? `${calls.length} tiếng kêu ngắn` : 'Một tiếng kêu ngắn'} quanh ${hz} Hz, ở giây ${s.at} đến ${s.at + 5}.`
            : 'Tiếng rì đều, không tiếng nào nổi lên trong dải này.',
        ],
        ...(s.kind === 'calm'
          ? []
          : [
              [
                'Chỗ này nặng bao nhiêu',
                `Bỏ riêng ô sáng này ra, điểm của phút đó giảm ${num(s.adds)}. Ô nặng thứ nhì chỉ ${num(second(s))}.`,
              ],
            ]),
        [
          'Sổ nuôi ghi',
          s.kind === 'calm'
            ? 'Chúa còn trong tổ. Đây là tiếng lúc khỏe để so.'
            : s.kind === 'wrong'
              ? `${FACT[s.status]}. Tổ khỏe cũng có lúc kêu vậy.`
              : `${FACT[s.status]} ${after} giờ trước. Máy nhắc đúng.`,
        ],
      ];
      say.innerHTML = rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
      canvas.setAttribute(
        'aria-label',
        `Ảnh của một phút tiếng tổ ${s.hive}, ${stamp(s.time)}: thời gian đi ngang, tiếng cao ở trên. ${rows[0][1]}`,
      );
      day(s, d);
    }
    const second = (s) =>
      Math.max(...s.squares.flatMap((r, i) => r.slice(0, WHOLE).filter((_, g) => !(g === 2 && i === s.at / 5))), 0);
    /** The day's score taken apart, and the lamp with one band put back. */
    function day(s, d) {
      const p = s.kind === 'calm' ? null : sharesAt(d.entries, wall(s.time));
      parts.hidden = !p;
      if (!p) return;
      const score = p.reduce((a, b) => a + b, 0),
        left = p.reduce((a, b, g) => (off.has(g) ? a : a + b), 0),
        state = left >= R.monitor_threshold ? 'alarm' : left >= R.monitor_watch ? 'watch' : 'ok',
        g = data.say.top(p),
        word = { alarm: 'Đỏ', watch: 'Vàng', ok: 'Xanh' };
      parts.innerHTML = `<p class="fd-why__t">Cả ngày hôm đó, dải tiếng nào đẩy điểm lên</p>${data.say.bars(p, num, off)}
        <p class="hv-hint">${data.say.key}</p>
        <p class="fd-why__sum" data-st="${state}" aria-live="polite"><i class="fd-lamp"></i><b>${word[state]}</b><span>${off.size ? `còn ${num(left)}` : `tổng ${num(score)}`}, vạch đỏ ${num(R.monitor_threshold)}</span></p>
        <button type="button" class="hv-btn" data-why-back="${g}" aria-pressed="${off.has(g)}">${off.has(g) ? 'Đưa dải này trở lại như đã nghe' : `Thử trả dải ${data.say.name(g)} về như lúc khỏe`}</button>`;
    }
    function show(id, keep = false) {
      const s = spots.find((q) => q.id === id) || spots[0];
      if (!s) return;
      const was = mode,
        where = ear.at;
      now = s;
      if (!keep) off = new Set();
      for (const b of $$('[data-spot]', pick)) b.setAttribute('aria-pressed', String(b.dataset.spot === s.id));
      draw(s);
      words(s);
      press();
      if (was) {
        // the other sound takes over at the same place, so the ear can compare
        const mine = ++asked;
        sound(s)
          .then((x) => {
            if (mine !== asked) return;
            mode = was;
            ear.play(
              x.buffer,
              was === 'spot' ? { piece: pieceOf(s), level: x.level } : { from: where ?? 0, level: x.level },
            );
            press();
            run();
          })
          .catch(() => ear.stop());
      }
    }
    pick.addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-spot]');
      if (b) show(b.dataset.spot);
    });
    parts.addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-why-back]');
      if (!b) return;
      const g = Number(b.dataset.whyBack);
      if (off.has(g)) off.delete(g);
      else off.add(g);
      day(
        now,
        demos.find((m) => m.demo.id === now.hive),
      );
      $('[data-why-back]', parts).focus({ preventScroll: true });
    });
    spotBtn.addEventListener('click', () => listen('spot'));
    hot.addEventListener('click', () => listen('spot'));
    allBtn.addEventListener('click', () => listen('all'));
    onlyIn.addEventListener('change', () => {
      ear.only = onlyIn.checked;
      ear.mix();
      see.toggleAttribute('data-only', onlyIn.checked);
    });
    see.addEventListener('click', (ev) => {
      // anywhere in the picture: from there on
      if (ev.target.closest('button') || !now) return;
      const r = see.getBoundingClientRect(),
        t = ((ev.clientX - r.left) / r.width) * 60,
        mine = ++asked;
      ear.open();
      sound(now)
        .then((x) => {
          if (mine !== asked) return;
          mode = 'all';
          ear.play(x.buffer, { from: t, level: x.level });
          press();
          run();
        })
        .catch(() => {});
    });
    new IntersectionObserver(
      (e) => {
        if (e.at(-1).isIntersecting)
          load().then((d) => {
            if (!d || spots.length) return;
            spots = d.spots.sort((a, b) => a.time.localeCompare(b.time));
            const label = { calm: 'Lúc tổ khỏe', lost: 'Lúc máy báo', wrong: 'Lần máy nhầm' };
            pick.innerHTML = spots
              .map(
                (s) =>
                  `<button type="button" class="hv-btn" data-spot="${esc(s.id)}" data-kind="${s.kind}" aria-pressed="false"><b>${label[s.kind]}</b><span>${stamp(s.time)}</span></button>`,
              )
              .join('');
            box.dataset.ready = '';
            note.textContent = rest;
            show(spots.find((s) => s.kind === 'lost').id);
          });
        else if (mode) ear.stop();
      },
      { rootMargin: '40% 0px' },
    ).observe(box);
    let width = 0;
    new ResizeObserver(() => {
      if (now && Math.abs(see.clientWidth - width) > 2) {
        width = see.clientWidth;
        draw(now);
      }
    }).observe(see);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && mode) ear.stop();
    });
  }
}
