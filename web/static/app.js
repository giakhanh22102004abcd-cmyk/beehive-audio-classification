// Nghe Tổ: the hive notebook, its recordings and the days of a hive, the keeper's own or one of the four of the data set.
// Rules, texts and sample data come from the page's data block (web/build_page.py fills it from
// web/static/data/); nothing here carries a measured number of its own.
//
// A new recording is analysed by engine.js in this browser. When web/server.py serves the page
// (it marks the page with data-server="on") the recording goes to that server instead.

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const D = JSON.parse($('#hv-data').textContent);
const R = D.rules;
const at = (path) => new URL(path, document.baseURI).href;
const {
  AudioError,
  SAMPLE_RATE,
  analyze,
  faultOf,
  hushed,
  monitor,
  npMean,
  parseWav,
  readModel,
  round4,
  sniffRate,
  wall,
} = await import(at(D.files.engine));
const W = await import(at(D.files.reason));
const B = await import(at(D.files.book));
const S = await import(at(D.files.sound));
S.reads(at(D.files.vorbis));
const { go, call } = await import(at(D.files.nav));
const WS = Math.round(D.first.analysis.window_seconds || 5); // seconds in one window of a recording
const root = document.documentElement;
const server = root.dataset.server === 'on';

const esc = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  );
const num = (x, d = 2) =>
  typeof x === 'number' && Number.isFinite(x)
    ? x
        .toFixed(d)
        .replace(/^-(0[.]?0*)$/, '$1')
        .replace('.', ',')
        .replace('-', '−')
    : '–'; // never "−0,00"
const pct = (x) => (typeof x === 'number' && Number.isFinite(x) ? `${Math.round(x * 100)}%` : '–');
const pad2 = (n) => String(n).padStart(2, '0');

// status of a day or a recording -> the page's status colours and a short word
const KEY = {
  queenright: 'ok',
  watch: 'watch',
  alarm: 'alarm',
  nobee: 'none',
  need_mark: 'none',
  need_recordings: 'none',
};
const LAMP = { queenright: 'Xanh · Ổn', watch: 'Vàng · Theo dõi', alarm: 'Đỏ · Báo động' }; // the two sets of names a keeper meets, side by side
const SHORT = {
  queenright: 'Ổn',
  watch: 'Theo dõi',
  alarm: 'Báo động',
  nobee: 'Không nghe ong',
  need_mark: 'Chưa có mốc',
  need_recordings: 'Chờ bản ghi',
};
const LEVELS = ['queenright', 'watch', 'alarm'];
const STATE_VI = { queenright: 'Có chúa', queenless: 'Mất chúa', rejecting: 'Chúa mới chưa nhận' };

// ---------------------------------------------------------------- times as the keeper reads them
function dayMonth(ms) {
  const d = new Date(ms);
  return `${pad2(d.getUTCDate())}/${pad2(d.getUTCMonth() + 1)}`;
}
function clock(ms) {
  const d = new Date(ms);
  return `${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`;
}
const stamp = (t) => {
  const ms = typeof t === 'number' ? t : wall(t);
  return Number.isNaN(ms) ? '–' : `${dayMonth(ms)} ${clock(ms)}`;
};
function nowLocal() {
  const d = new Date();
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}
const mmss = (s) => `${Math.floor(s / 60)}:${pad2(Math.floor(s % 60))}`;

// ---------------------------------------------------------------- the day's verdict, in the browser
const monitorLocal = (entries, rules = R) => monitor(entries, rules, D.monitor);

/** Of the recordings a hive's lamp rests on now, the healthy ones and those of its last day, one that was pressed too hard. */
function pressedOf(h) {
  const last = (h?.entries || []).reduce((a, e) => Math.max(a, wall(e.t) || 0), 0);
  return h?.entries.find((e) => (e.mark || wall(e.t) > last - 24 * 3600e3) && B.pressed(e)) || null;
}
// every close-call flag in plain words
const dayFlag = (k, mon) =>
  ({
    few_marks: `Mốc mới có ${mon.mark_recordings} bản ghi; cần đủ ${R.mark_hours}.`,
    few_recordings: `${Math.round(mon.hours)} giờ gần nhất mới có ${mon.recordings} bản ghi; cần ít nhất ${R.monitor_min_recordings}.`,
    alarm_threshold: `Điểm ngày nằm cách một vạch dưới ${num(R.monitor_margin)}.`,
  })[k] || k;
const oneFlag = (k, a) =>
  ({
    short: `Bản ghi ngắn: ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây, cần ít nhất ${R.min_windows}.`,
    nobee_share: `Số đoạn vắng tiếng ong gần mức ${pct(R.nobee_share)}, mức để báo “Không nghe ong”.`,
    alarm_threshold: 'Điểm nằm sát ngưỡng.',
    no_mark: 'Tổ chưa có mốc, nên chưa so được với lúc tổ còn ổn.',
  })[k] || k;

// ---------------------------------------------------------------- the analysis of a new recording
const reason = W.reasons(D.bands);
const files = { engineUrl: at(D.files.engine), modelUrl: at(D.files.model) };
const LANES = server
  ? 2
  : Math.max(1, Math.min(matchMedia('(pointer: coarse)').matches ? 2 : 4, (navigator.hardwareConcurrency || 2) - 1));
const workers = []; // each { it, jobs }: jobs is what it is busy with
let noWorkers = false,
  jobN = 0,
  own = null;
function startWorker() {
  const w = { it: new Worker(at(D.files.worker), { type: 'module' }), jobs: new Map() };
  w.it.onmessage = ({ data }) => {
    const job = w.jobs.get(data.id);
    if (!job) return;
    if (data.done) {
      job.onStep?.(data.done, data.all);
      return;
    }
    w.jobs.delete(data.id);
    if (data.error) job.reject(data.file ? new AudioError(data.error) : new Error(data.error));
    else job.resolve(data.result);
  };
  w.it.onerror = () => {
    noWorkers = true;
    workers.splice(workers.indexOf(w), 1);
    for (const j of w.jobs.values()) j.reject(new Error('worker'));
  };
  workers.push(w);
  return w;
}
/** The worker with the least to do; one more is started while all are busy and the machine has room. */
function freeWorker() {
  if (noWorkers) return null;
  const w = workers.reduce((a, b) => (a && a.jobs.size <= b.jobs.size ? a : b), null);
  if (w && (!w.jobs.size || workers.length >= LANES)) return w;
  try {
    return startWorker();
  } catch {
    noWorkers = true;
    return null;
  }
}
/** One recording through the engine: in a worker, or on this thread where a browser has none. */
async function engineRun(samples, rate, options, onStep) {
  const w = freeWorker();
  if (w) {
    try {
      return await new Promise((resolve, reject) => {
        const id = ++jobN;
        w.jobs.set(id, { resolve, reject, onStep });
        w.it.postMessage({ id, ...files, samples, rate, options });
      });
    } catch (e) {
      if (e.message !== 'worker') throw e;
    }
  }
  own ??= fetch(files.modelUrl)
    .then((r) => {
      if (!r.ok) throw new Error(`model: ${r.status}`);
      return r.arrayBuffer();
    })
    .then(readModel);
  const model = await own;
  try {
    return samples ? analyze(model, samples, rate, options) : null;
  } catch (e) {
    throw faultOf(e);
  }
}
/** The engine and its model (1.3 MB) are fetched once the keeper turns to the form, not with the page. */
let warmed = false;
function warmUp() {
  if (server || warmed) return;
  warmed = true;
  engineRun(null).catch(() => {
    warmed = false;
    own = null;
  });
}

const Offline = window.OfflineAudioContext || window.webkitOfflineAudioContext;
/** Samples of a sound file, mono, at the file's own rate. */
async function decodeBlob(blob) {
  const buffer = await blob.arrayBuffer();
  if (!buffer.byteLength) throw new AudioError('Tệp rỗng.');
  const wav = parseWav(buffer) || (await S.readOgg(buffer).catch(() => null)); // null for a file that neither can read
  if (wav) return wav;
  const own = sniffRate(buffer),
    rate = own >= 8000 && own <= 96000 ? own : 48000;
  try {
    const a = await new Offline(1, 1, rate).decodeAudioData(buffer);
    const mono = new Float32Array(a.length),
      n = a.numberOfChannels;
    for (let c = 0; c < n; c++) {
      const x = a.getChannelData(c);
      for (let i = 0; i < x.length; i++) mono[i] += x[i] / n;
    }
    return { samples: mono, rate: a.sampleRate };
  } catch {
    throw new AudioError('Không đọc được tệp âm thanh. Hãy dùng WAV, FLAC, OGG, MP3 hoặc M4A.');
  }
}
/** The engine's spectrogram rows as an image address. */
function imageOf({ width, height, rgba }) {
  const small = Object.assign(document.createElement('canvas'), { width, height }),
    big = Object.assign(document.createElement('canvas'), { width: 1200, height: 96 });
  small.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rgba), width, height), 0, 0);
  const g = big.getContext('2d');
  g.imageSmoothingQuality = 'high';
  g.drawImage(small, 0, 0, 1200, 96);
  return big.toDataURL('image/png');
}

// ---------------------------------------------------------------- the notebook, in this browser (book.js)
const book = await B.load();
const pictures = new Map(); // spectrograms of the recordings analysed in this visit (too heavy to store)
const voices = new Map(); // and their sound, as addresses the player can open
let source = 'samples'; // what the recordings window lists: 'hive' or 'samples'
let openKey = null; // 'e:<entry id>' or 's:<sample id>'

const hive = () => book.hives.find((h) => h.id === book.current) || book.hives[0] || null;

// The day's window is never empty: until the keeper has a hive, it shows the notebook of a hive of the
// data set, read by the version that never heard it. ``at`` is the recording it has been read up to.
const DEMO = 'mau:';
const demos = D.hives.map((h) => {
  const removed = h.events.find((e) => e.kind === 'queen_removed'),
    first = h.baseline.lastIndexOf(1) + 1;
  const day = removed ? h.t.findIndex((t) => wall(t) >= wall(removed.t) + 24 * 3600e3) : -1;
  const entries = h.t.map((t, i) => ({ id: `${h.id}-${i}`, t, score_raw: h.hourly[i], mark: !!h.baseline[i] }));
  return { id: DEMO + h.id, name: `Tổ mẫu ${h.id}`, demo: h, first, at: Math.max(day, first), entries, whole: null };
});
const EVENT_WORD = { queen_removed: 'Bắt chúa', queen_introduced: 'Thả chúa mới', queen_accepted: 'Đàn nhận chúa' };
let demo = book.hives.length ? null : demos.find((d) => d.demo.id === D.demo) || demos[0];
const shown = () => demo || hive();
const changed = new Set(); // hives not written yet
let everything = false,
  writing = Promise.resolve(true),
  waiting = false;
const tabs = 'BroadcastChannel' in window ? new BroadcastChannel('nghe-to-so') : null;
/** Write what changed: one hive, or the whole notebook. The answer is false when the browser has no room left. */
function save(h = null) {
  if (h) changed.add(h.id);
  else everything = true;
  queueMicrotask(() => document.dispatchEvent(new Event('nghe-to:book'))); // today's list reads the notebook again
  if (!waiting) {
    waiting = true;
    writing = writing.then(async () => {
      waiting = false;
      const ids = everything ? null : new Set(changed);
      everything = false;
      changed.clear();
      const kept = await B.store(book, ids);
      tabs?.postMessage('written');
      stay();
      return kept;
    });
  }
  return writing;
}
/** Once the notebook holds a hive, the browser is asked not to clear it when the phone runs full. */
let stays = false;
async function stay() {
  const s = navigator.storage;
  if (stays || !book.hives.length || !s?.persist || 'mozInnerScreenX' in window) return; // Firefox would put a question of its own over the page
  stays = true;
  if (!(await s.persisted().catch(() => true))) await s.persist().catch(() => false);
}
/** Another window of this browser wrote into the notebook: this one goes on from there. */
if (tabs)
  tabs.onmessage = async () => {
    if (waiting || busy || shared.listening()) return;
    const { hives, current } = await B.load(),
      mine = new Map(book.hives.map((h) => [h.id, h]));
    book.hives = hives.map((h) => (mine.has(h.id) ? Object.assign(mine.get(h.id), h) : h));
    if (!hive()) book.current = current;
    if (book.hives.length && !mine.size) demo = null;
    document.dispatchEvent(new Event('nghe-to:book'));
    renderHives();
    renderDay();
  };
const markOf = (h) => {
  const m = (h ? h.entries : []).filter((e) => e.mark && Number.isFinite(e.score_raw)).map((e) => e.score_raw);
  return m.length ? npMean(m) : null;
};
const byTimeDesc = (h) => h.entries.slice().sort((a, b) => wall(b.t) - wall(a.t));

function toEntry(a, { t, mark, file, size }) {
  return {
    id: B.newId(),
    t,
    mark: !!mark,
    file,
    size,
    score_raw: a.verdict.status === 'nobee' ? null : a.verdict.score_raw, // no bees heard: no part of the day, as at the station
    loud: a.loudness, // how loud the hum was: a hive whose bees are gone is told by it
    dur: a.duration_s,
    n: a.n_windows,
    ws: a.window_seconds,
    parts: a.why?.parts,
    q: a.why && a.n_windows <= W.MAPPED ? a.why.squares : undefined, // why: the shares, and the map of the minutes
    v: a.verdict,
    m: a.mark,
    s: { used: a.sensors.used, values: a.sensors.values, notes: a.sensors.notes },
    w: a.windows.map((w) => [
      w.label,
      w.p.queenright,
      w.p.queenless,
      w.p.rejecting,
      w.p_bee,
      w.sure ? 1 : 0,
      w.silent ? 1 : 0,
    ]),
  };
}
function fromEntry(e) {
  const ws = e.ws || WS;
  return {
    duration_s: e.dur,
    n_windows: e.n,
    window_seconds: ws,
    verdict: e.v,
    mark: e.m,
    sensors: e.s || { used: false, values: {}, notes: [] },
    windows: (e.w || []).map((w, i, all) => ({
      start: i && i === all.length - 1 ? Math.min(i * ws, e.dur - ws) : i * ws,
      end: Math.min((i + 1) * ws, e.dur || (i + 1) * ws),
      label: w[0],
      p: { queenright: w[1], queenless: w[2], rejecting: w[3] },
      p_bee: w[4],
      sure: !!w[5],
      silent: !!w[6],
    })),
    why: e.parts && e.q ? { parts: e.parts, squares: e.q } : null,
    picture: pictures.get(e.id) || null,
    file: e.file,
    pressed: B.pressed(e) ? B.rateOf(e) : null,
  };
}

async function monitorOf(h) {
  const entries = (h ? h.entries : []).map((e) => ({
    t: e.t,
    score_raw: e.score_raw,
    mark: !!e.mark,
    ...(e.parts ? { parts: e.parts } : {}),
  }));
  if (server) {
    try {
      const r = await fetch('api/monitor', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ entries }),
      });
      if (r.ok) return await r.json();
    } catch {
      /* the server went away: the browser's own count stands in */
    }
  }
  return monitorLocal(entries);
}

// ---------------------------------------------------------------- charts
// One renderer: stacked panels on one time axis, a y axis each. Text is drawn in the text colour,
// lines in the two series colours, status colours only for the two lines and the level strip.
const charts = new Map();
const ro =
  'ResizeObserver' in window
    ? new ResizeObserver((list) => {
        for (const e of list) {
          const draw = charts.get(e.target);
          if (draw) requestAnimationFrame(draw);
        }
      })
    : null;
function mount(el, draw) {
  charts.set(el, draw);
  if (ro) ro.observe(el);
  draw();
}

function ticks(lo, hi, n, least = 0) {
  // least: the smallest step whose labels do not touch
  const raw = (hi - lo) / Math.max(n, 1);
  const mag = 10 ** Math.floor(Math.log10(raw));
  let step = (raw / mag >= 5 ? 5 : raw / mag >= 2 ? 2 : 1) * mag;
  step *= Math.max(1, Math.ceil(least / step - 1e-9));
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step)
    out.push(Math.abs(v) < step * 1e-6 ? 0 : v);
  return out;
}
function timeTicks(t0, t1, max) {
  const H = 3600e3,
    DAY = 24 * H,
    span = t1 - t0,
    out = [];
  if (span <= 2 * DAY) {
    const step = [1, 2, 3, 6, 12].find((h) => span / (h * H) <= max) || 12;
    for (let v = Math.ceil(t0 / (step * H)) * step * H; v <= t1; v += step * H) out.push([v, clock(v)]);
  } else {
    const step = [1, 2, 3, 5, 7, 10, 14].find((d) => span / (d * DAY) <= max) || 14;
    for (let v = Math.ceil(t0 / DAY) * DAY; v <= t1; v += step * DAY) out.push([v, dayMonth(v)]);
  }
  return out;
}

// A panel's title stands on a line of its own above the panel, and the event lines stop short of it.
function drawChart(el, { t, panels, events = [], tip, label, breakAt = Infinity, empty = '' }) {
  const W = Math.max(el.clientWidth, 200),
    H = Math.max(el.clientHeight, 110);
  const L = 46,
    RIGHT = 10,
    HEAD = panels.some((p) => p.title) ? 20 : 0,
    TOP = events.length ? 22 : 8,
    BOT = 24,
    GAP = 14;
  let t0 = t.length ? t[0] : Date.UTC(2000, 0, 1),
    t1 = t.length ? t[t.length - 1] : t0;
  if (t1 - t0 < 3600e3) {
    t0 -= 3600e3;
    t1 += 3600e3;
  }
  const sx = (v) => L + ((v - t0) / (t1 - t0)) * (W - L - RIGHT);
  const room = H - TOP - BOT - GAP * (panels.length - 1) - HEAD * panels.length;
  const weights = panels.reduce((a, p) => a + (p.weight || 1), 0);
  const f = (v) => Math.round(v * 10) / 10;
  const plots = []; // top and bottom of every panel
  let y = TOP,
    g = '';
  panels.forEach((p) => {
    const h = Math.max((room * (p.weight || 1)) / weights, 24);
    if (p.title) g += `<text class="hv-pt" x="${W - RIGHT}" y="${f(y + 13)}" text-anchor="end">${esc(p.title)}</text>`;
    y += HEAD;
    plots.push([y, y + h]);
    let lo = Infinity,
      hi = -Infinity;
    if (!p.clip)
      for (const s of p.series)
        for (const v of s.values)
          if (v != null) {
            if (v < lo) lo = v;
            if (v > hi) hi = v;
          }
    for (const l of p.lines || []) {
      lo = Math.min(lo, l.v);
      hi = Math.max(hi, l.v);
    }
    if (p.domain) {
      lo = Math.min(lo, p.domain[0]);
      hi = Math.max(hi, p.domain[1]);
    }
    if (!(hi > lo)) {
      lo = Number.isFinite(lo) ? lo - 0.5 : 0;
      hi = lo + 1;
    }
    const m = (hi - lo) * 0.08;
    lo -= m;
    hi += m;
    const sy = (v) => y + ((hi - Math.min(Math.max(v, lo), hi)) / (hi - lo)) * h;
    for (const tv of ticks(lo, hi, h > 130 ? 4 : 2, (17 / h) * (hi - lo))) {
      g += `<line class="hv-g" x1="${L}" x2="${W - RIGHT}" y1="${f(sy(tv))}" y2="${f(sy(tv))}"/><text x="${L - 8}" y="${f(sy(tv))}" dy=".32em" text-anchor="end">${p.fmt ? p.fmt(tv) : num(tv, 1)}</text>`;
    }
    for (const l of p.lines || [])
      g += `<line class="hv-ln hv-ln--${l.cls}" x1="${L}" x2="${W - RIGHT}" y1="${f(sy(l.v))}" y2="${f(sy(l.v))}"/>`;
    for (const s of p.series) {
      if (s.type === 'dots') {
        let c = '';
        s.values.forEach((v, i) => {
          if (v != null) c += `<circle cx="${f(sx(t[i]))}" cy="${f(sy(v))}" r="${s.r || 1.6}"/>`;
        });
        g += `<g class="hv-dots">${c}</g>`;
      } else {
        let d = '',
          pen = false;
        s.values.forEach((v, i) => {
          if (v == null) {
            pen = false;
            return;
          }
          const gap = i > 0 && t[i] - t[i - 1] > breakAt;
          d += `${pen && !gap ? 'L' : 'M'}${f(sx(t[i]))} ${f(sy(v))}`;
          pen = true;
        });
        g += `<path class="hv-ln hv-se--${s.cls}" d="${d}"/>`;
        const end = s.end ? s.values.map((v) => v != null).lastIndexOf(true) : -1;
        if (end >= 0)
          g += `<circle class="hv-one hv-se--${s.cls}" cx="${f(sx(t[end]))}" cy="${f(sy(s.values[end]))}" r="4"/>`;
        if (t.length === 1 && s.values[0] != null)
          g += `<circle class="hv-one hv-se--${s.cls}" cx="${f(sx(t[0]))}" cy="${f(sy(s.values[0]))}" r="3"/>`;
      }
    }
    y += h;
    y += GAP;
  });
  const foot = H - BOT;
  events.forEach((e, i) => {
    if (e.t < t0 || e.t > t1) return;
    const ex = f(sx(e.t));
    g += `<path class="hv-ln hv-ln--event" d="${plots.map(([a, b], k) => `M${ex} ${f(k ? a : TOP - 4)}V${f(k === plots.length - 1 ? foot : b)}`).join('')}"/><circle class="hv-evc" cx="${ex}" cy="9" r="8"/><text class="hv-evt" x="${ex}" y="9" dy=".34em" text-anchor="middle">${i + 1}</text>`;
  });
  for (const [v, text] of timeTicks(t0, t1, Math.max(Math.floor((W - L) / 76), 2))) {
    const end = sx(v) + text.length * 3.8 > W;
    g += `<text x="${f(end ? W : sx(v))}" y="${H - 6}" text-anchor="${end ? 'end' : 'middle'}">${text}</text>`;
  }
  g += `<line class="hv-cross" x1="0" x2="0" y1="${TOP - 4}" y2="${foot}" visibility="hidden"/>`;
  el.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label || '')}">${g}</svg>${empty ? `<p class="hv-chart__empty"><span>${esc(empty)}</span></p>` : ''}<div class="hv-tip" hidden></div>`;
  const cross = $('.hv-cross', el),
    tipEl = $('.hv-tip', el);
  const hide = () => {
    cross.setAttribute('visibility', 'hidden');
    tipEl.hidden = true;
  };
  el.onpointercancel = hide; // a finger that turns out to scroll the page
  el.onpointerleave = (ev) => {
    if (ev.pointerType === 'mouse') hide();
  }; // a tap ends at once: what it read stays
  el.onpointerdown = el.onpointermove = (ev) => {
    if (!t.length || !tip) return;
    const box = el.getBoundingClientRect();
    const tv = t0 + ((ev.clientX - box.left - L) / (W - L - RIGHT)) * (t1 - t0);
    let lo = 0,
      hi = t.length - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (t[mid] < tv) lo = mid;
      else hi = mid;
    }
    const i = Math.abs(t[lo] - tv) <= Math.abs(t[hi] - tv) ? lo : hi;
    const x = sx(t[i]);
    cross.setAttribute('x1', x);
    cross.setAttribute('x2', x);
    cross.setAttribute('visibility', 'visible');
    tipEl.innerHTML = tip(i);
    tipEl.hidden = false;
    const tw = tipEl.offsetWidth,
      th = tipEl.offsetHeight;
    tipEl.style.left = `${Math.max(4, Math.min(x + 12 + tw > W ? x - 12 - tw : x + 12, W - tw - 4))}px`;
    tipEl.style.top = `${Math.max(4, Math.min(ev.clientY - box.top - th / 2, H - th - 4))}px`;
  };
}

const legend = (items) =>
  `<ul class="hv-legend">${items.map(([cls, text, mark = '']) => `<li><i class="hv-key hv-key--${cls}">${mark}</i>${text}</li>`).join('')}</ul>`;

// a score on its scale with the lines it is read against
function meter(score, lines, lo, hi, scoreLabel) {
  if (score != null) {
    const room = (hi - lo) * 0.08;
    lo = Math.min(lo, score - room);
    hi = Math.max(hi, score + room);
  }
  const share = (v) => (v - lo) / (hi - lo);
  const at = (v) => `${(share(v) * 100).toFixed(1)}%`;
  const edge = (v) => (share(v) < 0.2 ? ' data-edge="l"' : share(v) > 0.8 ? ' data-edge="r"' : '');
  const first = lines[0],
    last = lines[lines.length - 1];
  return (
    `<div class="hv-meter"><div class="hv-meter__track"><div class="hv-zones" style="--w:${at(first.v)};--a:${at(last.v)}"></div>` +
    (score != null
      ? `<b class="hv-pin" style="left:${at(score)}"></b><span class="hv-pin__label" style="left:${at(score)}"${edge(score)}>${esc(scoreLabel)} ${num(score)}</span>`
      : '') +
    `</div><div class="hv-ticks" data-n="${lines.length}">${lines.map((l) => `<span style="left:${at(l.v)}"${edge(l.v)}>${esc(l.name)} ${num(l.v)}</span>`).join('')}</div></div>`
  );
}

// ---------------------------------------------------------------- one analysis (a recording of the notebook, or a sample)
const cellKey = (w) => (w.silent || w.label === 'nobee' ? 'none' : w.label === 'queenright' ? 'ok' : 'alarm');
function analysisHTML(a, meta) {
  const v = a.verdict;
  const st = KEY[v.status] || 'none';
  const own = v.mode === 'own_mark';
  const ws = Math.round(a.window_seconds || WS);
  const counts = { ok: 0, alarm: 0, none: 0 };
  for (const w of a.windows) counts[cellKey(w)]++;
  const flags = [
    ...(v.close_call || []).map((k) => oneFlag(k, a)),
    ...(a.pressed ? [`Tệp nén ${Math.round(a.pressed)} kbps: điểm có thể lệch vì tệp. ${B.KEEP_WHOLE}`] : []),
  ]
    .map((x) => `<li>${esc(x)}</li>`)
    .join('');
  const scored = v.score != null && v.threshold != null;
  const scale = scored ? meter(v.score, [{ v: v.threshold, name: 'ngưỡng' }], own ? -1.5 : 0, own ? 2 : 1, 'điểm') : '';
  const cells = a.windows
    .map((w, i) => `<i data-i="${i}" data-st="${cellKey(w)}"${w.sure ? '' : ' data-unsure'}></i>`)
    .join('');
  const notes = (a.sensors?.notes || [])
    .map((n) => `<li data-lv="${esc(n.level)}"><i></i><span>${esc(n.text)}</span></li>`)
    .join('');
  const map = W.mapOf(a.why, a.windows, meta.band),
    spot = map.hot && a.windows[map.hot.i];
  return `<div class="hv-open"><div class="hv-open__a">
    <div><p class="hv-title">${esc(meta.title)}</p><p class="hv-meta">${esc(meta.sub)}</p>${meta.yard ? `<p class="hv-meta">Ở trại ví dụ: <b>${esc(meta.yard)}</b>. <a href="#mo-to" data-to-visit="${esc(meta.row)}">Xem tổ này trong 3D</a></p>` : ''}</div>
    ${meta.audio ? `<audio class="hv-audio" controls preload="none" src="${esc(meta.audio)}"></audio>` : ''}
    ${meta.audio && meta.well ? `<div class="hv-ab" role="group" aria-label="So với tiếng lúc tổ khỏe"><button type="button" class="hv-btn hv-btn--sm" data-ab="${esc(meta.audio)}" aria-pressed="true">Bản ghi này</button><button type="button" class="hv-btn hv-btn--sm" data-ab="${esc(meta.well)}" aria-pressed="false">Lúc tổ khỏe</button></div>` : ''}
    ${meta.day ? `<p class="hv-log hv-log--day" data-st="${meta.day.st}"><span>Đèn của tổ, tính cả 24 giờ</span><b><i class="fd-lamp"></i>${LIGHT[meta.day.st]}${meta.day.score != null ? `, điểm ngày ${num(meta.day.score)}` : ''}</b></p>` : ''}
    ${meta.log ? `<p class="hv-log"><span>Sổ nuôi ghi</span><b>${esc(meta.log)}</b></p><p class="hv-ref">Kết luận dưới đây chỉ của riêng phút này, do bản Nghe Tổ chưa từng nghe tổ ${esc(meta.hive)} đưa ra. Đèn của tổ dựa vào cả ngày, nên hai bên có lúc khác nhau.</p>` : ''}
    <div class="hv-verdict" data-st="${st}">
      <div class="hv-verdict__top"><span class="hv-chip" data-st="${st}">${LAMP[v.status] || SHORT[v.status] || esc(v.status)}</span>${v.confident && !a.pressed ? '' : '<span class="hv-chip hv-chip--plain">Chưa chắc</span>'}</div>
      <p class="hv-verdict__title">${esc(v.title)}</p>
      <p class="hv-verdict__why">${esc(v.meaning)}</p>
      <p class="hv-verdict__act">${esc(v.action)}</p>
      ${v.note ? `<p class="hv-verdict__note">${esc(v.note)}</p>` : ''}
    </div>
    </div><div class="hv-open__b">
    ${scored ? `<div class="hv-block"><p class="hv-block__t">${own ? `Điểm so với mốc của tổ (mốc ${num(v.mark)})` : 'Điểm khi tổ chưa có mốc'}</p>${scale}</div>` : ''}
    ${flags ? `<ul class="hv-flags">${flags}</ul>` : ''}
    ${
      a.windows.length
        ? `<div class="hv-block">
      <p class="hv-block__t">Từng đoạn ${ws} giây</p>
      <ul class="hv-legend"><li><i class="hv-key hv-key--st" data-st="ok"></i>Nghe như có chúa <b>${counts.ok}</b></li><li><i class="hv-key hv-key--st" data-st="alarm"></i>Nghe như có vấn đề <b>${counts.alarm}</b></li><li><i class="hv-key hv-key--st" data-st="none"></i>Vắng tiếng ong <b>${counts.none}</b></li></ul>
      ${a.picture ? `<div class="hv-spec"><img src="${esc(a.picture)}" alt="Ảnh phổ của bản ghi: tần số theo thời gian" loading="lazy" decoding="async">${map.html}</div>` : ''}
      <div class="hv-strip" data-strip${a.windows.length > 120 ? ' data-many' : ''}>${cells}</div>
      <div class="hv-axis"><span>0:00</span><span>${mmss((a.duration_s || 0) / 2)}</span><span>${mmss(a.duration_s || 0)}</span></div>
      <p class="hv-detail" data-detail>Rê chuột hoặc chạm vào dải màu để xem từng đoạn.</p>
      ${spot ? `<p class="hv-hot"><span>Chỗ đẩy điểm lên nhiều nhất${meta.band === map.hot.g ? ' trong dải làm đèn đổi màu' : ''}: <b>${mmss(spot.start)}–${mmss(spot.end)}</b>, <b>${D.bands[map.hot.g][0]}</b>.</span>${meta.audio ? `<button type="button" class="hv-btn hv-btn--sm" data-hear="${spot.start},${spot.end}" aria-pressed="false">Nghe chỗ này</button>` : ''}</p>` : ''}
    </div>`
        : ''
    }
    ${notes ? `<div class="hv-block"><p class="hv-block__t">Ghi chú từ cảm biến</p><ul class="hv-notes">${notes}</ul></div>` : ''}
    ${a.trace_id ? `<p class="hv-ref">Mã truy vết: <code>${esc(a.trace_id)}</code></p>` : ''}
  </div></div>`;
}
function wireStrip(host, a) {
  const strip = $('[data-strip]', host),
    detail = $('[data-detail]', host);
  if (!strip || !detail) return;
  const rest = detail.textContent;
  const show = (ev) => {
    const i = ev.target.dataset?.i;
    if (i == null) return;
    const w = a.windows[+i];
    detail.innerHTML = `<b>${mmss(w.start)}–${mmss(w.end)}</b> ${Object.entries(STATE_VI)
      .map(([k, name]) => `${name} ${pct(w.p[k])}`)
      .join(' · ')} · tiếng ong ${pct(w.p_bee)}${w.sure ? '' : ' · máy chưa chắc'}`;
  };
  strip.onpointermove = show;
  strip.onclick = show;
  strip.onpointerleave = (ev) => {
    if (ev.pointerType === 'mouse') detail.textContent = rest;
  };
}
/** The two buttons beside a recording's sound: that very place again and again, and the same hive when it was well. */
function wireSound(host) {
  const audio = $('.hv-audio', host),
    hear = $('[data-hear]', host);
  if (!audio) return;
  S.playable(audio.src).then(
    (src) => {
      if (src !== audio.src) audio.src = src;
    },
    () => {}, // no line: the player itself says it has nothing to play
  );
  let piece = null;
  const calm = () => {
    piece = null;
    if (hear) {
      hear.setAttribute('aria-pressed', 'false');
      hear.textContent = 'Nghe chỗ này';
    }
  };
  audio.addEventListener('timeupdate', () => {
    if (piece && (audio.currentTime >= piece[1] || audio.currentTime < piece[0] - 0.6)) audio.currentTime = piece[0];
  });
  audio.addEventListener('ended', () => {
    if (piece) {
      audio.currentTime = piece[0];
      audio.play().catch(calm);
    }
  });
  audio.addEventListener('pause', () => {
    if (!audio.ended) calm();
  });
  if (hear)
    hear.onclick = () => {
      if (piece) {
        audio.pause();
        return;
      }
      piece = hear.dataset.hear.split(',').map(Number);
      hear.setAttribute('aria-pressed', 'true');
      hear.textContent = 'Dừng';
      const go = () => {
        audio.currentTime = piece ? piece[0] : 0;
      };
      if (audio.readyState) go();
      else audio.addEventListener('loadedmetadata', go, { once: true });
      audio.play().catch(calm);
    };
  $$('[data-ab]', host).forEach((b) => {
    b.onclick = async () => {
      if (b.getAttribute('aria-pressed') === 'true') return;
      $$('[data-ab]', host).forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      const src = await S.playable(b.dataset.ab).catch(() => b.dataset.ab);
      if (b.getAttribute('aria-pressed') !== 'true') return; // the other one was pressed meanwhile
      const t = audio.currentTime,
        on = !audio.paused,
        keep = piece;
      audio.src = src;
      audio.addEventListener(
        'loadedmetadata',
        () => {
          audio.currentTime = Math.min(t, Math.max(0, (audio.duration || t) - 0.3));
        },
        { once: true },
      );
      if (on)
        audio
          .play()
          .then(() => {
            if (keep && hear) {
              piece = keep;
              hear.setAttribute('aria-pressed', 'true');
              hear.textContent = 'Dừng';
            }
          })
          .catch(calm);
      else audio.load();
    };
  });
}

// the keeper's own hives: of each, one healthy sound, the latest one and the day's most telling one stay in this browser (never sent), so the ear can compare
const KEPT = ['khoe', 'moi', 'ro'];
const shelf = (() => {
  let db = null;
  const open = () =>
    (db ??= new Promise((ok, no) => {
      const r = indexedDB.open('nghe-to-tieng', 1);
      r.onupgradeneeded = () => r.result.createObjectStore('tieng');
      r.onsuccess = () => ok(r.result);
      r.onerror = () => no(r.error);
    }).catch(() => null));
  const run = async (mode, f) => {
    const d = await open();
    if (!d) return null;
    return new Promise((ok) => {
      const q = f(d.transaction('tieng', mode).objectStore('tieng'));
      q.onsuccess = () => ok(q.result ?? null);
      q.onerror = () => ok(null);
    });
  };
  /** A large file is kept as the model hears it, about 8,000 samples a second: a fraction of its room. */
  const small = async (blob) => {
    if (blob.size < 6e6) return blob;
    const { y, rate } = await W.decode(await blob.arrayBuffer());
    return S.wavOf([y], Math.round(rate));
  };
  return {
    put: async (h, kind, x) => {
      const blob = await small(x.blob).catch(() => null);
      return blob && blob.size < 12e6 ? run('readwrite', (s) => s.put({ ...x, blob }, `${h}:${kind}`)) : null;
    },
    get: (h, kind) => run('readonly', (s) => s.get(`${h}:${kind}`)),
    drop: (h, kind) => run('readwrite', (s) => s.delete(`${h}:${kind}`)),
  };
})();
/** Where the yard's own station keeps a recording (web/server.py); nothing for a hive of this browser. */
const atStation = (h, e) =>
  server && h.id.startsWith('tram:') && e?.file
    ? `api/yard/${encodeURIComponent(h.id.slice(5))}/${encodeURIComponent(e.file)}${e.from == null ? '' : `?giay=${e.from}`}`
    : null;
async function soundsOf(h, e) {
  if (atStation(h, e)) {
    const well = byTimeDesc(h).find((x) => x.mark && x.id !== e.id);
    return { audio: atStation(h, e), well: atStation(h, well) };
  }
  const all = await Promise.all(KEPT.map((kind) => shelf.get(h.id, kind))),
    well = all[0],
    mine = all.find((x) => x?.id === e.id);
  const url = (x) => {
    if (!voices.has(x.id)) voices.set(x.id, URL.createObjectURL(x.blob));
    return voices.get(x.id);
  };
  return { audio: voices.get(e.id) || (mine ? url(mine) : null), well: well && well.id !== e.id ? url(well) : null };
}
/**
 * The sounds of many new recordings at once (card.js): of each hive only the three worth keeping. ``got`` holds each new
 * entry's sound by its id.
 */
async function keepSounds(h, got) {
  const late = byTimeDesc(h).filter((e) => got.has(e.id)),
    put = (kind, e) => e && shelf.put(h.id, kind, { id: e.id, t: e.t, parts: e.parts, blob: got.get(e.id) });
  if (!late.length) return;
  const newest = byTimeDesc(h)[0],
    well = late.filter((e) => e.mark && e.score_raw != null);
  if (well.length) await put('khoe', well[Math.floor(well.length / 2)]);
  if (late[0] === newest) await put('moi', newest);
  const g = bandOf(h),
    day = late.filter((e) => !e.mark && e.parts && wall(e.t) > wall(newest.t) - 24 * 3600e3);
  if (day.length)
    await put(
      'ro',
      day.reduce((a, b) => (b.parts[g] > a.parts[g] ? b : a)),
    );
}
/** While a whole card is heard: of the day's sounds only those ``keepSounds`` can still choose stay in memory, the newest and the loudest of every band. */
function siftSounds(h, got) {
  const day = byTimeDesc(h).filter((e) => !e.mark && got.has(e.id)),
    told = day.filter((e) => e.parts),
    stay = new Set([day[0]?.id]);
  if (told.length)
    told[0].parts.forEach((_, g) => stay.add(told.reduce((a, b) => (b.parts[g] > a.parts[g] ? b : a)).id));
  for (const e of day) if (!stay.has(e.id)) got.delete(e.id);
}
/** The band of sound the hive's day rests on most; before there is a day, the one the report found to lead (300-600 Hz). */
function bandOf(h) {
  const w = monitorLocal(h.entries).why;
  return w ? reason.top(w) : 2;
}
/** Put a new recording's sound on the shelf. The day's most telling one gives way after a day, or to one that says more in the same band. */
async function keepSound(h, e, blob) {
  const x = { id: e.id, t: e.t, parts: e.parts, blob };
  shelf.put(h.id, 'moi', x);
  if (e.mark) {
    shelf.put(h.id, 'khoe', x);
    return;
  }
  if (!e.parts) return;
  const g = bandOf(h),
    top = await shelf.get(h.id, 'ro');
  if (!(
    top &&
    h.entries.some((q) => q.id === top.id) &&
    top.parts[g] >= e.parts[g] &&
    wall(e.t) - wall(top.t) < 24 * 3600e3
  ))
    shelf.put(h.id, 'ro', x);
}

// ---------------------------------------------------------------- window A: add a recording, read the day
const bookEl = $('[data-book]'),
  recsEl = $('[data-recs]');
const form = $('[data-form]'),
  dayEl = $('[data-day]'),
  listEl = $('[data-list]'),
  openEl = $('[data-open]');
const hiveSel = $('[data-hive]'),
  hiveToo = $('[data-hive-too]'),
  hiveNew = $('[data-hive-new]'),
  hiveName = $('#hv-hive-name');
const zoneBox = $('[data-zone-field]'),
  nameIn = $('[data-name-in]'),
  zoneIn = $('[data-zone-in]'),
  zoneList = $('[data-zone-list]');
const beeBox = $('[data-bee-field]'),
  beeIn = $('[data-bee-in]'),
  beeHint = $('[data-bee-hint]');
const timeIn = $('[data-time]'),
  markIn = $('[data-mark]'),
  fileIn = $('[data-file]'),
  fileName = $('[data-file-name]');
const msgEl = $('[data-form-msg]'),
  submitBtn = $('[data-submit]'),
  recBtn = $('[data-record]'),
  recText = $('[data-record-text]');
const SENSORS = [
  ['hive_temp', 'Nhiệt độ trong tổ', -20, 70],
  ['hive_humidity', 'Độ ẩm trong tổ', 0, 100],
  ['weather_temp', 'Nhiệt độ ngoài trời', -30, 60],
  ['weather_humidity', 'Độ ẩm ngoài trời', 0, 100],
  ['wind_speed', 'Gió', 0, 60],
  ['cloud', 'Mây', 0, 100],
];
const fileHint = fileName.textContent;
let picked = null; // { blob, name }
let busy = false;
let dayRun = 0;

function say(text, kind = 'warn') {
  msgEl.textContent = text;
  msgEl.dataset.kind = kind;
  msgEl.hidden = !text;
}
function setView(app, view) {
  app.dataset.view = view;
  $$('[data-view-btn]', app).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.viewBtn === view)));
}
/** One pane at a time (a phone): what was just opened starts at its top, not where the last pane was left. */
function showTop(app) {
  if (getComputedStyle($('.hv-seg', app)).display !== 'none' && app.getBoundingClientRect().top < 0)
    app.scrollIntoView({ block: 'start' });
}
for (const app of [bookEl, recsEl])
  app.addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-view-btn]');
    if (b) setView(app, b.dataset.viewBtn);
  });

function renderHives() {
  const h = shown(),
    option = (x) => `<option value="${esc(x.id)}"${h && x.id === h.id ? ' selected' : ''}>${esc(x.name)}</option>`;
  hiveSel.innerHTML =
    hiveToo.innerHTML = `${book.hives.length ? `<optgroup label="Tổ của bạn">${book.hives.map(option).join('')}</optgroup>` : ''}<optgroup label="Sổ mẫu, dữ liệu thật">${demos.map(option).join('')}</optgroup>`;
  zoneBox.hidden = !h || !!demo;
  if (h && document.activeElement !== zoneIn) zoneIn.value = h.zone || '';
  if (h && document.activeElement !== nameIn) nameIn.value = h.name;
  beeBox.hidden = zoneBox.hidden || h.id.startsWith('tram:'); // what lives in a hive of the station, its folder says
  if (h) beeIn.value = h.bee || '';
  beeHint.hidden = !h?.bee;
  zoneList.innerHTML = [...new Set(book.hives.map((x) => x.zone).filter(Boolean))]
    .map((z) => `<option value="${esc(z)}">`)
    .join('');
}
/** New hives, each { name, zone, bee }; the last one is then the open one. Where nobody says which bees live in them, their names do,
 *  or else the yard: 'noi' in a yard of native bees. */
function addHives(list) {
  const native = book.hives.length > 0 && book.hives.every((h) => h.bee === 'noi'),
    made = list.map(({ name, zone, bee }) => ({
      id: B.newId('h'),
      name: name.slice(0, 40),
      zone: zone || '',
      ...((bee ?? (native || B.isNative(`${zone || ''} ${name}`) ? 'noi' : '')) ? { bee: 'noi' } : {}),
      entries: [],
    }));
  if (!made.length) return made;
  if (!book.hives.length) navigator.storage?.persist?.().catch(() => {}); // a notebook of one's own is not for the browser to clear away
  book.hives.push(...made);
  book.current = made.at(-1).id;
  demo = null;
  save();
  renderHives();
  return made;
}
function addHive(name) {
  hiveName.value = '';
  hiveNew.hidden = true;
  return addHives([{ name, zone: hive()?.zone, bee: hive()?.bee }])[0]; // a new hive most often stands beside the last one
}

dayEl.innerHTML = `<div class="hv-day"><div data-day-verdict aria-live="polite"></div><div data-day-legend></div><div class="hv-chart" data-series></div>
  <div class="hv-time" data-day-time hidden></div><div class="hv-day__part" data-day-facts></div></div>`;
const dayVerdict = $('[data-day-verdict]', dayEl),
  dayLegend = $('[data-day-legend]', dayEl),
  dayChart = $('[data-series]', dayEl);
const dayTime = $('[data-day-time]', dayEl),
  dayFacts = $('[data-day-facts]', dayEl);

/** How the reminders did over all the days of a sample hive, against the keeper's log. */
function trialOf(h) {
  const late = [1, 2].includes(h.status[h.baseline.indexOf(0)]); // the queen was already out when the scores begin: no delay to measure
  const cell = (s, k) =>
    k === 'delay'
      ? late
        ? 'không đo được'
        : s.delay_hours == null
          ? 'không báo'
          : `${Math.round(s.delay_hours)} giờ`
      : pct(s[k]);
  const rows = [
    ['Báo lần đầu sau khi bắt chúa', 'delay'],
    ['Giờ có vấn đề bắt được', 'caught_share'],
    ['Giờ yên ổn nhắc nhầm', 'false_alarm_share'],
  ];
  return `<div class="hv-block"><p class="hv-block__t">Chấm cả chuỗi ngày, so với sổ nuôi</p>
    <table class="tiny"><thead><tr><th scope="col">Tổ ${esc(h.id)}</th><th scope="col">Theo dõi ${num(h.thresholds.watch)}</th><th scope="col">Báo động ${num(h.thresholds.alarm)}</th></tr></thead>
    <tbody>${rows.map(([name, k]) => `<tr><th scope="row">${name}</th><td>${cell(h.summary.watch, k)}</td><td>${cell(h.summary.alarm, k)}</td></tr>`).join('')}</tbody></table>
    <p class="hv-hint">Hai vạch của bảng này đặt từ ba tổ còn lại, nên khác hai vạch trên hình.</p></div>`;
}
/** The four sensors of a sample hive at the hours ``t``. */
function sensorsAt(h, t) {
  const at = new Map(h.t.map((x, i) => [wall(x), i]));
  return Object.fromEntries(
    ['hive_temp', 'weather_temp', 'hive_humidity', 'weather_humidity'].map((k) => [k, t.map((v) => h[k][at.get(v)])]),
  );
}

async function renderDay() {
  const run = ++dayRun;
  const h = shown(),
    d = demo;
  const mon = d ? monitorLocal(d.entries.slice(0, d.at + 1)) : await monitorOf(h);
  if (run !== dayRun) return;
  const st = KEY[mon.status] || 'none';
  const judged = LEVELS.includes(mon.status);
  const hard = d ? null : pressedOf(h),
    flags = [
      ...mon.close_call.map((k) => dayFlag(k, mon)),
      ...(hard ? [`Có tệp nén ${Math.round(B.rateOf(hard))} kbps. ${B.KEEP_WHOLE}`] : []),
      ...(!d && h?.bee
        ? ['Ong nội: mô hình chỉ học ong ngoại. Đèn và điểm ở đây để nghiên cứu, không phải lời khuyên.']
        : []),
    ]
      .map((x) => `<li>${esc(x)}</li>`)
      .join('');
  // under a sample's slider every wording lies in the same place, unseen but for one: nothing below moves as it is dragged
  const words = (key) =>
    d
      ? `<span>${esc(mon[key])}</span>${LEVELS.map((k) => `<span aria-hidden="true">${esc(D.monitor[k][key])}</span>`).join('')}`
      : esc(mon[key]);
  dayVerdict.innerHTML = `<div class="hv-verdict" data-st="${st}">
      <div class="hv-verdict__top"><span class="hv-chip" data-st="${st}">${LAMP[mon.status] || SHORT[mon.status]}</span>${judged && (hard || !mon.confident) ? '<span class="hv-chip hv-chip--plain">Chưa chắc</span>' : ''}<span class="hv-verdict__for">${h ? esc(h.name) : 'Chưa có tổ nào'}</span></div>
      <p class="hv-verdict__title${d ? ' hv-still' : ''}">${words('title')}</p>
      <p class="hv-verdict__act${d ? ' hv-still' : ''}">${words('action')}</p>
    </div>`;
  dayTime.hidden = !d;
  document.dispatchEvent(new CustomEvent('nghe-to:day', { detail: { hive: d ? null : h, demo: d } })); // the keeper's own page of this hive (field.js)
  if (d) {
    if (dayTime.dataset.for !== d.id) {
      // the slider stays in place while it is dragged; only the words around it change
      dayTime.dataset.for = d.id;
      dayTime.innerHTML = `<input type="range" data-demo-at min="${wall(d.entries[d.first].t)}" max="${wall(d.demo.to)}" step="${3600e3}" value="${wall(d.entries[d.at].t)}" aria-label="Thời điểm xem sổ">
        <p class="hv-time__log"><span>Kéo để đổi thời điểm. Sổ nuôi lúc <b data-time-at></b>:</span> <b data-time-log></b></p>`;
    }
    $('[data-time-at]', dayTime).textContent = stamp(d.demo.t[d.at]);
    $('[data-time-log]', dayTime).textContent = D.status[String(d.demo.status[d.at])].label;
    $('[data-demo-at]', dayTime).value = wall(d.entries[d.at].t);
    $('[data-demo-at]', dayTime).setAttribute('aria-valuetext', `${stamp(d.demo.t[d.at])}, ${SHORT[mon.status]}`);
  }
  dayLegend.innerHTML = legend([
    ['dots', 'Điểm từng bản ghi'],
    ['a', d ? 'Điểm ngày, số đo trong tổ' : 'Điểm ngày'],
    ...(d ? [['b', 'Số đo ngoài trời']] : []),
    ['watch', `Theo dõi ${num(mon.watch_threshold)}`],
    ['alarm', `Báo động ${num(mon.threshold)}`],
    ...(d ? d.demo.events.map((e, i) => ['event', EVENT_WORD[e.kind], i + 1]) : []),
  ]);
  dayFacts.innerHTML = `<div class="hv-block"><p class="hv-block__t">Điểm ngày so với hai vạch</p>${meter(
    mon.score,
    [
      { v: mon.watch_threshold, name: 'theo dõi' },
      { v: mon.threshold, name: 'báo động' },
    ],
    -0.2,
    0.5,
    'điểm ngày',
  )}</div>
    <dl class="hv-facts">
      <div><dt>Bản ghi trong ${Math.round(mon.hours)} giờ gần nhất</dt><dd>${mon.recordings}<span> cần ${R.monitor_min_recordings}</span></dd></div>
      <div><dt>Mốc của tổ</dt><dd>${num(mon.mark)}<span> từ ${mon.mark_recordings} bản ghi, cần đủ ${R.mark_hours}</span></dd></div>
      <div><dt>Khoảng đang tính</dt><dd>${mon.from ? `${stamp(mon.from)}<span> đến ${stamp(mon.to)}</span>` : '–'}</dd></div>
    </dl>
    ${flags ? `<ul class="hv-flags">${flags}</ul>` : ''}
    ${mon.why && judged ? `<div class="hv-block hv-why"><p class="hv-block__t">${reason.line(mon.why, st, true) || 'Vì sao đèn xanh: không dải tiếng nào đẩy điểm tới vạch.'}</p>${reason.bars(mon.why, num)}<p class="hv-hint">${reason.key}</p></div>` : ''}
    ${d ? `${trialOf(d.demo)}<p class="hv-hint">${esc(d.demo.recorder)}: ${d.demo.hours} giờ có bản ghi, từ ${stamp(d.demo.from)} đến ${stamp(d.demo.to)}; theo sổ nuôi, ${d.demo.trouble_hours} giờ tổ có vấn đề. Số liệu thật trong bộ Smart Bee Colony Monitor; bản chấm điểm này chưa từng nghe tổ ${esc(d.demo.id)}.</p>` : ''}`;
  // a sample notebook is drawn whole: read up to the slider, the rest of its days faint ahead of it
  const all = d ? (d.whole ??= monitorLocal(d.entries).series) : mon.series,
    read = mon.series.length;
  const t = all.map((s) => wall(s.t)),
    felt = d ? (d.felt ??= sensorsAt(d.demo, t)) : null;
  mount(dayChart, () =>
    drawChart(dayChart, {
      t,
      label: `Điểm từng bản ghi và điểm ngày của ${h ? h.name : 'tổ'}, so với vạch theo dõi và vạch báo động${d ? '; nhiệt độ và độ ẩm trong tổ và ngoài trời' : ''}`,
      ...(d ? { breakAt: 2.5 * 3600e3, events: d.demo.events.map((e) => ({ t: wall(e.t) })) } : {}),
      empty: all.length ? '' : 'Chưa có bản ghi nào sau mốc.',
      panels: [
        {
          ...(d ? { weight: 5, title: 'Điểm so với mốc' } : {}),
          fmt: (v) => num(v, 1),
          domain: d ? [-0.7, 0.9] : [-0.2, 0.5],
          clip: !!d,
          lines: [
            { v: mon.watch_threshold, cls: 'watch' },
            { v: mon.threshold, cls: 'alarm' },
          ],
          series: [
            { type: 'dots', r: d ? 1.6 : 2.2, values: all.map((s, i) => (i < read ? s.score : null)) },
            ...(d ? [{ type: 'line', cls: 'ahead', values: all.map((s, i) => (i >= read - 1 ? s.day : null)) }] : []),
            { type: 'line', cls: 'a', values: all.map((s, i) => (i < read ? s.day : null)), end: !!d },
          ],
        },
        ...(d
          ? [
              ['Nhiệt độ, °C', 'temp'],
              ['Độ ẩm, %', 'humidity'],
            ].map(([title, k]) => ({
              weight: 2,
              title,
              fmt: (v) => num(v, 0),
              series: [
                { type: 'line', cls: 'b', values: felt[`weather_${k}`] },
                { type: 'line', cls: 'a', values: felt[`hive_${k}`] },
              ],
            }))
          : []),
      ],
      tip: (i) => {
        const s = all[i];
        return (
          `<b>${stamp(s.t)}</b><span>Điểm bản ghi ${num(s.score)}</span><span>Điểm ngày ${num(s.day)}, từ ${s.recordings} bản ghi</span><span>${SHORT[s.level]}</span>` +
          (d
            ? `<span>Nhiệt độ: tổ ${num(felt.hive_temp[i], 1)} °C, ngoài ${num(felt.weather_temp[i], 1)} °C</span><span>Độ ẩm: tổ ${num(felt.hive_humidity[i], 0)}%, ngoài ${num(felt.weather_humidity[i], 0)}%</span>`
            : '')
        );
      },
    }),
  );
  renderList(mon);
}
/** Read a sample notebook up to another hour. */
function moveDemo(ms) {
  if (!demo) return;
  let i = demo.entries.length - 1;
  while (i > demo.first && wall(demo.entries[i].t) > ms) i--;
  demo.at = i;
  renderDay();
}
dayTime.addEventListener('input', (ev) => moveDemo(Number(ev.target.value))); // the slider holds a time, so its knob stands under the chart's own hour

// ---------------------------------------------------------------- window B: the recordings and the open analysis
function renderList(mon) {
  const h = hive();
  const n = h ? h.entries.length : 0;
  $$('[data-src]', recsEl).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.src === source)));
  $('[data-src-hive]').textContent = `${h ? h.name : 'Sổ của tổ'} (${n})`;
  $('[data-foot]').hidden = source !== 'hive' || !h;
  if (source === 'samples') {
    listEl.innerHTML = D.samples
      .map(
        (
          s,
        ) => `<li><button type="button" class="hv-row${openKey === `s:${s.id}` ? ' is-sel' : ''}" data-sample="${esc(s.id)}">
      <span class="hv-row__hive">${esc(s.hive)}</span>
      <span class="hv-row__a">${stamp(s.time)}</span><span class="hv-row__b">${esc(placeOf.get(s.id))} · ${esc(s.notes.label)}</span>
      <span class="hv-chip" data-st="${lampOf.get(s.id).st}">Đèn ${LIGHT[lampOf.get(s.id).st].toLowerCase()}</span></button></li>`,
      )
      .join('');
    return;
  }
  if (!n) {
    listEl.innerHTML = `<li class="hv-none">Sổ của ${h ? esc(h.name) : 'tổ'} chưa có bản ghi. Bản ghi bạn thêm sẽ nằm ở đây, mới nhất ở trên.</li>`;
    return;
  }
  const mark = mon ? mon.mark : null;
  listEl.innerHTML = byTimeDesc(h)
    .map((e) => {
      const rel = mark != null && Number.isFinite(e.score_raw) ? ` ${num(round4(e.score_raw - mark))}` : '';
      const said = e.v?.status || e.st,
        st = e.mark ? 'none' : KEY[said] || 'none';
      return `<li class="hv-entry${openKey === `e:${e.id}` ? ' is-sel' : ''}"><button type="button" class="hv-row" data-entry="${esc(e.id)}">
      <span class="hv-row__a">${stamp(e.t)}</span><span class="hv-row__b">${esc(e.file || 'bản ghi')}</span>
      <span class="hv-chip" data-st="${st}">${e.mark ? 'Mốc' : `${SHORT[said] || 'Bản ghi'}${rel}`}</span></button>
      <button type="button" class="hv-btn hv-btn--sm" data-mark-toggle="${esc(e.id)}" aria-pressed="${e.mark ? 'true' : 'false'}" title="Dùng bản ghi này làm mốc của tổ">Mốc</button>
      <button type="button" class="hv-btn hv-btn--sm" data-del="${esc(e.id)}" aria-label="Xóa bản ghi ${stamp(e.t)}">Xóa</button></li>`;
    })
    .join('');
}

// the same recording by its name in the example yard, and the lamp of its whole day, which the keeper sees there
const placeOf = new Map(D.yard.hives.map((y) => [y.id, `Tổ ${y.n}, ${D.yard.zones[y.zone].replace(/^Khu /, 'khu ')}`])),
  lampOf = new Map(D.yard.hives.map((y) => [y.id, y]));
const LIGHT = { ok: 'Xanh', watch: 'Vàng', alarm: 'Đỏ', none: 'Chưa sáng' };
const sampleCache = new Map([[D.first.id, D.first]]);
/** The day's window goes to the same hive and the same hour as a sample recording. */
function followSample(id) {
  const x = D.samples.find((q) => q.id === id),
    d = demos.find((q) => q.demo.id === x?.hive);
  if (!d) return;
  let i = d.entries.length - 1;
  while (i > d.first && wall(d.entries[i].t) > wall(x.time)) i--;
  demo = d;
  d.at = i;
  renderHives();
  renderDay();
}
async function openSample(id, follow = false) {
  openKey = `s:${id}`;
  if (follow) followSample(id);
  $$('.hv-row', listEl).forEach((b) => b.classList.toggle('is-sel', b.dataset.sample === id));
  let s = sampleCache.get(id);
  if (!s) {
    openEl.innerHTML = '<div class="hv-open"><p class="hv-wait">Đang mở bản ghi mẫu.</p></div>';
    try {
      const r = await fetch(`data/samples/${encodeURIComponent(id)}.json`);
      if (!r.ok) throw new Error(String(r.status));
      s = await r.json();
      sampleCache.set(id, s);
    } catch {
      if (openKey === `s:${id}`)
        openEl.innerHTML =
          '<div class="hv-open"><p class="hv-wait">Chưa tải được bản ghi này. Kiểm tra kết nối rồi bấm lại.</p></div>';
      return;
    }
  }
  if (openKey !== `s:${id}`) return;
  const a = s.analysis;
  const well = D.samples.find((x) => x.hive === s.hive && x.notes.status === 0 && x.id !== s.id);
  openEl.innerHTML = analysisHTML(a, {
    well: well && well.file,
    title: `Tổ ${s.hive} · ${stamp(s.time)}`,
    sub: `${s.recorder} · ${mmss(a.duration_s)} · ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây`,
    yard: placeOf.get(id),
    row: id,
    day: lampOf.get(id),
    audio: s.file,
    log: s.notes.label,
    hive: s.hive,
  });
  wireStrip(openEl, a);
  wireSound(openEl);
  openEl.parentElement.scrollTop = 0;
}
const again = new Map();
async function heardAgain(h, e) {
  if (!again.has(e.id)) {
    const r = await fetch(atStation(h, e));
    if (!r.ok) throw new Error(String(r.status));
    const when = new Date(wall(e.t)),
      j = await askServer(
        await r.blob(),
        e.file,
        {},
        when.getUTCHours() + when.getUTCMinutes() / 60,
        e.mark ? null : markOf(h),
      );
    if (j.picture) pictures.set(e.id, j.picture);
    again.set(e.id, { ...toEntry(j, { t: e.t, mark: e.mark, file: e.file }), id: e.id });
  }
  return again.get(e.id);
}
async function openEntry(id, band = null) {
  const h = hive();
  const e = h && h.entries.find((x) => x.id === id);
  if (!e) return;
  openKey = `e:${id}`;
  $$('.hv-entry', listEl).forEach((li) => li.classList.toggle('is-sel', $('[data-entry]', li).dataset.entry === id));
  let full = e;
  if (!e.v && !atStation(h, e)) {
    const mark = markOf(h),
      healthy = h.entries.filter((x) => x.mark && x.parts).map((x) => x.parts),
      parts = e.parts && healthy.length && e.parts.map((v, g) => v - npMean(healthy.map((x) => x[g])));
    openEl.innerHTML = `<div class="hv-open"><div class="hv-open__a"><div><p class="hv-title">${esc(h.name)} · ${stamp(e.t)}</p><p class="hv-meta">${esc(e.file || 'bản ghi')}${e.dur ? ` · ${mmss(e.dur)}` : ''}${e.mark ? ' · đang là mốc' : ''}</p></div>
      <p>${e.score_raw == null ? 'Không nghe thấy ong trong bản ghi này, nên nó không tính vào điểm ngày.' : `Điểm ${num(e.score_raw)}${mark == null || e.mark ? '' : `, so với mốc của tổ ${num(round4(e.score_raw - mark))}`}.`}</p>
      <p class="hv-ref">Sổ giữ điểm và lý do của mọi bản ghi; ảnh phổ và từng đoạn ${WS} giây chỉ giữ cho ${B.RECENT} bản mới nhất của mỗi tổ.</p></div>
      ${parts && !e.mark ? `<div class="hv-open__b"><div class="hv-block hv-why"><p class="hv-block__t">Dải tiếng nào đẩy điểm lên, so với lúc tổ khỏe</p>${reason.bars(parts, num)}<p class="hv-hint">${reason.key}</p></div></div>` : ''}</div>`;
    return;
  }
  if (!e.v) {
    // the station keeps the score only: the recording is read again when somebody opens it
    const words = (text) => {
      openEl.innerHTML = `<div class="hv-open"><p class="hv-title">${esc(h.name)} · ${stamp(e.t)}</p><p class="hv-wait">Bản ghi này do trạm ở trại chấm${Number.isFinite(e.score_raw) ? `, điểm ${num(e.score_raw)}` : ''}. ${text}</p></div>`;
    };
    words('Đang nghe lại để chỉ từng đoạn.');
    try {
      full = await heardAgain(h, e);
    } catch {
      if (openKey === `e:${id}`) words('Trạm không còn tệp tiếng này.');
      return;
    }
  }
  const a = fromEntry(full),
    sound = await soundsOf(h, e);
  if (openKey !== `e:${id}`) return;
  openEl.innerHTML = analysisHTML(a, {
    ...sound,
    band,
    title: `${h.name} · ${stamp(e.t)}`,
    sub: `${e.file || 'bản ghi'} · ${mmss(a.duration_s || 0)} · ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây${e.mark ? ' · đang là mốc' : ''}`,
  });
  wireStrip(openEl, a);
  wireSound(openEl);
  openEl.parentElement.scrollTop = 0;
}
function openDefault() {
  const h = hive();
  if (source === 'hive' && h && h.entries.length) openEntry(byTimeDesc(h)[0].id);
  else if (source === 'hive') {
    openKey = null;
    openEl.innerHTML = `<div class="hv-open"><p class="hv-wait">Bản ghi vừa thêm sẽ mở ở đây: kết luận, từng đoạn ${WS} giây, ảnh phổ và ghi chú cảm biến.</p></div>`;
  } else openSample(openKey && openKey.startsWith('s:') ? openKey.slice(2) : D.first.id);
}
function setSource(next) {
  source = next;
  renderDay();
  openDefault();
}

function csvOf(h, mon) {
  const rows = [
    [
      'to',
      'thoi_gian',
      'tep',
      'la_moc',
      'diem_tho',
      'diem_so_voi_moc',
      'diem_ngay',
      'ban_ghi_trong_ngay',
      'muc_ngay',
      'ket_luan_ban_ghi',
      ...SENSORS.map((s) => s[0]),
    ],
  ];
  const later = h.entries
    .filter((e) => !e.mark && Number.isFinite(e.score_raw) && !Number.isNaN(wall(e.t)))
    .sort((a, b) => wall(a.t) - wall(b.t));
  const day = new Map(later.map((e, i) => [e.id, mon.series[i]]));
  for (const e of h.entries.slice().sort((a, b) => wall(a.t) - wall(b.t))) {
    const s = day.get(e.id);
    rows.push([
      h.name,
      e.t,
      e.file || '',
      e.mark ? 1 : 0,
      e.score_raw ?? '',
      s ? s.score : '',
      s ? s.day : '',
      s ? s.recordings : '',
      s ? s.level : '',
      e.v?.status || '',
      ...SENSORS.map(([k]) => e.s?.values?.[k] ?? ''),
    ]);
  }
  return rows
    .map((r) => r.map((c) => (/[",\n;]/.test(String(c)) ? `"${String(c).replace(/"/g, '""')}"` : String(c))).join(','))
    .join('\r\n');
}

async function toggleMark(h, id) {
  const e = h.entries.find((x) => x.id === id);
  if (!e) return;
  e.mark = !e.mark;
  if (e.mark)
    shelf.get(h.id, 'moi').then((x) => {
      if (x?.id === e.id) shelf.put(h.id, 'khoe', x);
    });
  save(h);
  await renderDay();
  if (openKey === `e:${e.id}`) openEntry(e.id);
}
async function removeEntry(h, id) {
  h.entries = h.entries.filter((x) => x.id !== id);
  pictures.delete(id);
  voices.delete(id);
  for (const kind of KEPT)
    shelf.get(h.id, kind).then((x) => {
      if (x?.id === id) shelf.drop(h.id, kind);
    });
  save(h);
  await renderDay();
  if (openKey === `e:${id}`) openDefault();
}
function removeHive(h) {
  h.entries.forEach((e) => {
    pictures.delete(e.id);
    voices.delete(e.id);
  });
  KEPT.forEach((kind) => shelf.drop(h.id, kind));
  book.hives = book.hives.filter((x) => x.id !== h.id);
  book.current = book.hives[0]?.id || null;
  if (!book.hives.length) demo = demos.find((d) => d.demo.id === D.demo) || demos[0];
  save();
  renderHives();
  setSource(hive() && hive().entries.length ? 'hive' : 'samples');
}
function saveCsv(h) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(
    new Blob(['\ufeff', csvOf(h, monitorLocal(h.entries))], { type: 'text/csv;charset=utf-8' }),
  );
  a.download = `so-to-${h.name.replace(/[^\p{L}\p{N}]+/gu, '-').toLowerCase() || 'to'}.csv`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

const confirmEl = $('[data-confirm]'),
  footMain = $('[data-foot-main]');
const askDelete = (on) => {
  confirmEl.hidden = !on;
  footMain.hidden = on;
};
recsEl.addEventListener('click', async (ev) => {
  const el = (q) => ev.target.closest(q);
  const h = hive();
  let b;
  if ((b = el('[data-src]'))) {
    askDelete(false);
    setSource(b.dataset.src);
    return;
  }
  if ((b = el('[data-sample]'))) {
    setView(recsEl, 'open');
    openSample(b.dataset.sample, true);
    showTop(recsEl);
    return;
  }
  if ((b = el('[data-entry]'))) {
    setView(recsEl, 'open');
    openEntry(b.dataset.entry);
    showTop(recsEl);
    return;
  }
  if ((b = el('[data-to-visit]'))) {
    ev.preventDefault();
    shared.goVisit(b.dataset.toVisit);
    return;
  }
  if ((b = el('[data-mark-toggle]')) && h) {
    toggleMark(h, b.dataset.markToggle);
    return;
  }
  if ((b = el('[data-del]')) && h) {
    removeEntry(h, b.dataset.del);
    return;
  }
  if (el('[data-csv]') && h) {
    saveCsv(h);
    return;
  }
  if (el('[data-hive-del]') && h) {
    $('[data-confirm-text]').textContent = `Xóa ${h.name} cùng ${h.entries.length} bản ghi của tổ này khỏi sổ?`;
    askDelete(true);
    return;
  }
  if (el('[data-confirm-no]')) {
    askDelete(false);
    return;
  }
  if (el('[data-confirm-yes]') && h) {
    askDelete(false);
    removeHive(h);
  }
});

// ---------------------------------------------------------------- the form
for (const sel of [hiveSel, hiveToo])
  sel.addEventListener('change', () => {
    demo = demos.find((d) => d.id === sel.value) || null;
    askDelete(false);
    if (!demo) {
      book.current = sel.value;
      save();
    }
    renderHives();
    if (demo) renderDay();
    else setSource(hive().entries.length ? 'hive' : source);
  });
for (const el of [nameIn, zoneIn])
  el.addEventListener('change', () => {
    const h = demo ? null : hive(),
      value = el.value.trim();
    if (!h || (el === nameIn && !value)) return;
    h[el === nameIn ? 'name' : 'zone'] = value && B.nice(value);
    save(h);
    renderHives();
    renderDay();
  });
beeIn.addEventListener('change', () => {
  const h = demo ? null : hive();
  if (!h) return;
  if (beeIn.value) h.bee = beeIn.value;
  else delete h.bee;
  save(h);
  renderHives();
  renderDay();
});
$('[data-hive-add]').addEventListener('click', () => {
  hiveNew.hidden = !hiveNew.hidden;
  if (!hiveNew.hidden) hiveName.focus();
});
$('[data-hive-save]').addEventListener('click', () => {
  const name = hiveName.value.trim();
  if (!name) {
    say('Đặt tên cho tổ, ví dụ: Tổ số 3.');
    hiveName.focus();
    return;
  }
  addHive(name);
  say('');
  setSource('hive');
});
$('[data-pick]').addEventListener('click', () => fileIn.click());
fileIn.addEventListener('change', async () => {
  const list = [...fileIn.files],
    f = list[0];
  if (!f) return;
  const { t: told, long } = await shared.aboutOf(f);
  if (list.length > 1 || long) {
    // many at once, or one that runs for hours: the card's own panel hears them, for the hive that is open here
    fileIn.value = '';
    shared.takeCard(list, demo ? null : hive());
    return;
  }
  if (!/\.(wav|flac|ogg|oga|opus|mp3|m4a|aac|mp4|webm)$/i.test(f.name)) {
    say('Chỉ nhận tệp âm thanh: WAV, FLAC, OGG, MP3 hoặc M4A.');
    fileIn.value = '';
    return;
  }
  if (f.size > 200 * 1024 * 1024) {
    say('Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.');
    fileIn.value = '';
    return;
  }
  picked = { blob: f, name: f.name, size: f.size };
  timeIn.value = told || B.localTime(f.lastModified);
  fileName.textContent = `${f.name} · ${(f.size / 1e6).toFixed(1).replace('.', ',')} MB. Ngày giờ ở dưới lấy ${told ? 'từ tên tệp' : 'theo giờ của tệp'}, xem lại cho đúng.`;
  say('');
});

// the microphone: mono, untouched by the browser's noise filters, kept as 16-bit WAV
let rec = null;
function stopRecord() {
  if (!rec) return;
  const { stream, ctx, proc, src, chunks, timer } = rec;
  const rate = ctx.sampleRate;
  const seconds = chunks.reduce((a, c) => a + c.length, 0) / rate;
  clearInterval(timer);
  proc.disconnect();
  src.disconnect();
  stream.getTracks().forEach((tr) => tr.stop());
  ctx.close();
  rec = null;
  recBtn.setAttribute('aria-pressed', 'false');
  recText.textContent = 'Thu âm';
  if (seconds < R.min_windows * WS) {
    say(`Bản thu mới dài ${Math.floor(seconds)} giây. Thu ít nhất ${R.min_windows * WS} giây rồi dừng.`);
    return;
  }
  const d = new Date();
  picked = {
    size: 0,
    blob: S.wavOf(chunks, rate),
    name: `thu-am-${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}-${pad2(d.getHours())}${pad2(d.getMinutes())}.wav`,
  };
  fileName.textContent = `${picked.name} · ${mmss(seconds)}`;
  timeIn.value = nowLocal();
  say('');
}
recBtn.addEventListener('click', async () => {
  if (rec) {
    stopRecord();
    return;
  }
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
    });
  } catch {
    say('Trình duyệt chưa được dùng micro. Cho phép micro rồi bấm Thu âm lại, hoặc chọn một tệp có sẵn.');
    return;
  }
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const src = ctx.createMediaStreamSource(stream);
  const proc = ctx.createScriptProcessor(4096, 1, 1);
  const chunks = [];
  const t0 = performance.now();
  proc.onaudioprocess = (e) => {
    chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    if ((performance.now() - t0) / 1000 >= 600) stopRecord();
  };
  src.connect(proc);
  proc.connect(ctx.destination);
  rec = {
    stream,
    ctx,
    proc,
    src,
    chunks,
    timer: setInterval(() => {
      recText.textContent = `Dừng ${mmss((performance.now() - t0) / 1000)}`;
    }, 500),
  };
  recBtn.setAttribute('aria-pressed', 'true');
  recText.textContent = 'Dừng 0:00';
  say('');
});

/** The recording is not at fault: the engine or the server cannot be reached. The message is shown as it is. */
class Down extends Error {
  name = 'Down';
}
/** The server's answer for one recording. A file that only the browser can read goes there as WAV. */
async function askServer(blob, name, sensors, hour, mark) {
  let file = blob,
    as = name;
  if (!/\.(wav|flac|ogg|mp3)$/i.test(name)) {
    const { samples, rate } = await decodeBlob(blob);
    file = S.wavOf([samples], rate);
    as = `${name}.wav`;
  }
  const fd = new FormData();
  fd.append('file', file, as);
  for (const [k, v] of Object.entries({ ...sensors, hour })) fd.append(k, String(v));
  if (mark != null && Math.abs(mark) <= 20) fd.append('mark', String(mark));
  let r;
  try {
    r = await fetch('api/analyze', { method: 'POST', body: fd });
  } catch {
    throw new Down('Mất kết nối tới máy phân tích. Kiểm tra rồi thử lại.');
  }
  const j = await r.json().catch(() => null);
  if (!r.ok || !j || !j.verdict)
    throw new AudioError(
      typeof j?.detail === 'string' ? j.detail : 'Máy phân tích chưa trả lời được. Thử lại sau ít phút.',
    );
  return j;
}
/** The same answer, worked out in this browser. */
async function askEngine(blob, sensors, mark, onStep) {
  const { samples, rate } = await decodeBlob(blob);
  try {
    return await engineRun(samples, rate, { sensors, mark, keep: true }, onStep);
  } catch (e) {
    if (e instanceof AudioError) throw e;
    own = null; // the model is fetched again at the next try
    throw new Down('Chưa tải được bộ phân tích. Kiểm tra kết nối rồi thử lại.');
  }
}
/**
 * One recording of a hive, heard and written down, though not yet put into its notebook: its entry, its picture, and the
 * sound to keep (as the model heard it; the server does not send that back, so the file itself).
 */
async function hear(h, blob, { t, mark, file, size, sensors = {} }, onStep) {
  const when = new Date(wall(t)),
    against = markOf(h),
    j = server
      ? await askServer(blob, file, sensors, when.getUTCHours() + when.getUTCMinutes() / 60, against)
      : await askEngine(blob, sensors, against, onStep);
  return {
    entry: toEntry(j, { t, mark, file, size }),
    paint: () => (j.picture?.rgba ? imageOf(j.picture) : j.picture),
    sound: j.sound ? S.wavOf([j.sound], SAMPLE_RATE) : blob,
  };
}

form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  if (busy) return;
  const typed = hiveName.value.trim();
  if (!hiveNew.hidden && typed) addHive(typed);
  const h = demo ? null : hive();
  if (!h) {
    hiveNew.hidden = false;
    say('Đây là sổ mẫu. Đặt tên cho tổ của bạn trước, ví dụ: Tổ số 3.');
    hiveName.focus();
    return;
  }
  if (!picked) {
    say('Chọn một tệp ghi âm, hoặc bấm Thu âm.');
    return;
  }
  const t = timeIn.value;
  if (!t || Number.isNaN(wall(t))) {
    say('Ghi ngày và giờ của bản ghi.');
    timeIn.focus();
    return;
  }
  const sensors = {};
  for (const [k, name, lo, hi] of SENSORS) {
    const raw = $(`[data-sensor="${k}"]`).value.trim().replace(',', '.');
    if (!raw) continue;
    const v = Number(raw);
    if (!Number.isFinite(v) || v < lo || v > hi) {
      say(`${name} phải nằm trong khoảng ${lo} đến ${hi}.`);
      $('.hv-more').open = true;
      return;
    }
    sensors[k] = v;
  }
  busy = true;
  submitBtn.disabled = true;
  say('Đang phân tích. Bản ghi đầu tiên mất vài giây.', 'wait');
  try {
    const {
      entry: e,
      paint,
      sound,
    } = await hear(
      h,
      picked.blob,
      { t, mark: markIn.checked, file: picked.name, size: picked.size, sensors },
      (done, all) => say(`Đang phân tích: ${done} trên ${all} đoạn.`, 'wait'),
    );
    pictures.set(e.id, paint());
    voices.set(e.id, URL.createObjectURL(picked.blob));
    h.entries.push(e);
    keepSound(h, e, sound);
    const kept = await save(h);
    if (!e.mark) document.dispatchEvent(new CustomEvent('nghe-to:entry', { detail: { hive: h } })); // a lamp that turns worse is said aloud
    picked = null;
    fileIn.value = '';
    fileName.textContent = fileHint;
    markIn.checked = false;
    say(kept ? '' : 'Trình duyệt hết chỗ lưu. Bản ghi này chỉ còn tới khi đóng trang; xuất CSV để giữ lại.');
    source = 'hive';
    await renderDay();
    openEntry(e.id);
    setView(bookEl, 'open');
    showTop(bookEl);
  } catch (e) {
    say(
      e instanceof AudioError || e instanceof Down
        ? e.message
        : 'Chưa phân tích được bản ghi này. Thử lại một lần nữa.',
    );
  } finally {
    busy = false;
    submitBtn.disabled = false;
  }
});

// ---------------------------------------------------------------- start
timeIn.value = nowLocal();
document.addEventListener('nghe-to:why', () => {
  if (demo) renderDay();
}); // the shares of the sample hives have come in
$('[data-engine]').textContent = server
  ? 'Bản ghi được gửi tới máy chủ đang chạy trang này để phân tích.'
  : 'Bản ghi được phân tích ngay trong trình duyệt này, không gửi đi đâu. Mỗi tổ giữ lại trong máy vài đoạn tiếng để nghe so.';
form.addEventListener('pointerdown', warmUp, { once: true });
form.addEventListener('focusin', warmUp, { once: true });
renderHives();
source = hive() && hive().entries.length ? 'hive' : 'samples';
renderDay();
openDefault();

// ---------------------------------------------------------------- the keeper's part: 3D, today's list, reminders, hours saved
/** The notebook of a hive. */
function openHive(id) {
  demo = demos.find((d) => d.id === id) || null;
  if (!demo) {
    book.current = id;
    save();
  }
  askDelete(false);
  renderHives();
  if (demo) renderDay();
  else setSource(hive()?.entries.length ? 'hive' : source);
  setView(bookEl, 'open');
  go($('#so-to'));
}
/** Of a hive's last day the recording that moved its lamp most, as far as its sound can still be played. */
async function tellingOf(h) {
  const all = byTimeDesc(h),
    g = bandOf(h);
  const day = (hushed(all, D.hush) ? [] : all) // a hive that has fallen silent is told by its last recording
    .filter((e) => !e.mark && e.parts && wall(e.t) > wall(all[0].t) - 24 * 3600e3)
    .sort((a, b) => b.parts[g] - a.parts[g]);
  if (all[0] && atStation(h, all[0])) return day[0] || all[0];
  const kept = (
    await Promise.all((day.length ? ['ro', 'moi'] : ['moi', 'ro']).map((kind) => shelf.get(h.id, kind)))
  ).filter(Boolean);
  return kept.map((x) => all.find((e) => e.id === x.id)).find(Boolean) || day[0] || all[0] || null;
}
/** The two sounds to put side by side when a hive is opened: healthy, and the one its lamp rests on, with the second of the marked place. */
async function soundsFor(h) {
  const e = await tellingOf(h),
    well = byTimeDesc(h).find((x) => x.mark && x.id !== e?.id);
  if (!e) return {};
  const s = await soundsOf(h, e),
    a = fromEntry(e),
    hot = W.mapOf(a.why, a.windows, bandOf(h)).hot,
    healthy = await shelf.get(h.id, 'khoe');
  return {
    ...(s.audio
      ? { now: { url: s.audio, when: e.t, at: e.at?.[bandOf(h)] ?? (hot ? a.windows[hot.i].start : null) } }
      : {}),
    ...(s.well ? { well: { url: s.well, when: healthy?.t || well?.t, at: null } } : {}),
  };
}
/** From a hive that has just been opened to its numbers: the very same recording, with the same place marked. */
async function toTechnical(row) {
  setView(recsEl, 'open');
  if (row.own) {
    const e = await tellingOf(row.hive);
    demo = null;
    book.current = row.hive.id;
    save();
    renderHives();
    source = 'hive';
    await renderDay();
    if (e) await openEntry(e.id, bandOf(row.hive));
  } else {
    source = 'samples';
    await openSample(row.id, true);
  }
  go($('#vi-du'));
}
/** Hives heard by the yard's station (web/server.py, /api/yard) join the notebook; what the keeper wrote about them stays. */
function fromStation(list) {
  let news = false;
  const first = !book.hives.length;
  const listed = new Set(list.map((s) => s.id));
  for (const { checks = [], ...s } of list) {
    // a hive whose folder has moved to another zone comes under another id: what the keeper found in it goes along
    const h =
      book.hives.find((x) => x.id === s.id) ||
      book.hives.find((x) => x.id.startsWith('tram:') && x.name === s.name && !listed.has(x.id));
    if (!h) {
      book.hives.push({ ...s, checks: B.joined([], checks) || [] });
      news = true;
      continue;
    }
    const all = B.joined(h.checks, checks); // opened by somebody with another phone
    if (all) {
      h.checks = all;
      news = true;
    }
    if (
      h.id === s.id &&
      (h.zone || '') === (s.zone || '') &&
      (h.bee || '') === (s.bee || '') &&
      h.entries.length === s.entries.length &&
      h.entries.at(-1)?.t === s.entries.at(-1)?.t
    )
      continue;
    if (book.current === h.id) book.current = s.id;
    Object.assign(h, s);
    news = true;
  }
  if (!news) return;
  if (first) demo = null;
  if (!hive() || !book.current) book.current = book.hives[0].id;
  save();
  renderHives();
  renderDay();
}
/** After many recordings came in at once: every part of the page reads the notebook again, and a lamp that turned worse is said once. */
async function settle(hives, quiet = false) {
  demo = null;
  if (!hive() || !hives.includes(hive())) book.current = hives[0]?.id ?? book.current;
  renderHives();
  source = hive()?.entries.length ? 'hive' : source;
  await renderDay();
  openDefault();
  if (!quiet) for (const h of hives) document.dispatchEvent(new CustomEvent('nghe-to:entry', { detail: { hive: h } }));
}
const shared = {
  D,
  R,
  B,
  S,
  $,
  $$,
  go,
  call,
  esc,
  num,
  stamp,
  wall,
  pad2,
  KEY,
  demos,
  monitorLocal,
  hushed: (entries) => hushed(entries, D.hush),
  at,
  server,
  save,
  model: D.first.analysis.model?.version || '',
  touch: matchMedia('(pointer: coarse)').matches,
  lanes: () => LANES,
  hear,
  addHives,
  keepSounds,
  siftSounds,
  pressedOf,
  settle,
  listening: () => false, // card.js knows better once it is here
  takeCard() {},
  aboutOf: async () => ({ t: null, long: false }),
  /** The day the notebook was last put into a file, and the note of a new one. */
  backup: () => book.backup,
  lent(day) {
    book.backup = day;
    save(hive());
  },
  openHive,
  redraw: renderDay,
  fromStation,
  hives: () => book.hives,
  words: reason,
  Ear: W.Ear,
  decode: W.decode,
  soundsFor,
  toTechnical,
  moveDemo,
  toggleMark,
  removeEntry,
  removeHive,
  saveCsv,
  addForm: () => {
    setView(bookEl, 'list');
    showTop(bookEl);
  },
  goVisit() {},
};
W.start(shared);
{
  // the listening game is fetched when it comes near the screen, and lies there with its first round open
  const box = $('[data-quiz]'),
    near = box && new IntersectionObserver((e) => e.at(-1).isIntersecting && fetchGame(), { rootMargin: '40% 0px' }),
    fetchGame = async () => {
      near.disconnect();
      try {
        const [quiz, icons] = await Promise.all([import(at(D.files.quiz)), import(at(D.files.visit))]);
        quiz.start(shared, icons);
      } catch {
        const again = $('[data-again]', box);
        again.textContent = 'Chưa tải được, bấm lại';
        again.addEventListener('click', fetchGame, { once: true });
      }
    };
  near?.observe(box);
}
(await import(at(D.files.field))).start(shared);
