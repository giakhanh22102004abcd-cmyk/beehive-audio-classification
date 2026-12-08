// Nghe Tổ: the hive notebook, the recordings and the diary of the four sample hives.
// Rules, texts and sample data come from the page's data block (web/build_page.py fills it from
// web/static/data/); nothing here carries a measured number of its own.

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const D = JSON.parse($('#hv-data').textContent);
const R = D.rules;
const WS = Math.round(D.first.analysis.window_seconds || 5);   // seconds in one window of a recording
const root = document.documentElement;

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = (x, d = 2) => (typeof x === 'number' && Number.isFinite(x) ? x.toFixed(d).replace('.', ',').replace('-', '−') : '–');
const pct = (x) => (typeof x === 'number' && Number.isFinite(x) ? `${Math.round(x * 100)}%` : '–');
const pad2 = (n) => String(n).padStart(2, '0');

// status of a day or a recording -> the page's status colours and a short word
const KEY = { queenright: 'ok', watch: 'watch', alarm: 'alarm', nobee: 'none', need_mark: 'none', need_recordings: 'none' };
const SHORT = { queenright: 'Ổn', watch: 'Theo dõi', alarm: 'Báo động', nobee: 'Không nghe ong', need_mark: 'Chưa có mốc', need_recordings: 'Chờ bản ghi' };
const LEVELS = ['queenright', 'watch', 'alarm'];
const STATE_VI = { queenright: 'Có chúa', queenless: 'Mất chúa', rejecting: 'Chúa mới chưa nhận' };

// ---------------------------------------------------------------- time: wall time, no zone
// A notebook time is what the keeper's clock said. It is kept as "YYYY-MM-DDTHH:MM" and compared as
// such, the way monitor() in src/beehive/inference.py drops the zone without converting.
const T_RE = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(\.\d+)?)?)?/;
function wall(iso) {
  const m = T_RE.exec(String(iso ?? ''));
  if (!m) return NaN;
  const ms = Date.UTC(+m[1], m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0)) + (m[7] ? Math.round(+m[7] * 1000) : 0);
  const d = new Date(ms);
  return d.getUTCMonth() === m[2] - 1 && d.getUTCDate() === +m[3] && d.getUTCHours() === +(m[4] || 0) ? ms : NaN;
}
function iso(ms) { const d = new Date(ms); return `${d.getUTCFullYear()}-${pad2(d.getUTCMonth() + 1)}-${pad2(d.getUTCDate())}T${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`; }
function dayMonth(ms) { const d = new Date(ms); return `${pad2(d.getUTCDate())}/${pad2(d.getUTCMonth() + 1)}`; }
function clock(ms) { const d = new Date(ms); return `${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`; }
const stamp = (t) => { const ms = typeof t === 'number' ? t : wall(t); return Number.isNaN(ms) ? '–' : `${dayMonth(ms)} ${clock(ms)}`; };
function nowLocal() { const d = new Date(); return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}`; }
const mmss = (s) => `${Math.floor(s / 60)}:${pad2(Math.floor(s % 60))}`;

// ---------------------------------------------------------------- the day's verdict, in the browser
// A mirror of monitor() in src/beehive/inference.py, used when the page runs without its server.
// Same order of operations, same sums, same rounding.

// numpy's pairwise sum (np.mean of a float array), so a daily mean has the same last bit
function npSum(a, lo = 0, n = a.length) {
  if (n < 8) { let s = 0; for (let i = lo; i < lo + n; i++) s += a[i]; return s; }
  if (n <= 128) {
    const r = [a[lo], a[lo + 1], a[lo + 2], a[lo + 3], a[lo + 4], a[lo + 5], a[lo + 6], a[lo + 7]];
    let i = 8;
    for (; i < n - (n % 8); i += 8) for (let j = 0; j < 8; j++) r[j] += a[lo + i + j];
    let s = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
    for (; i < n; i++) s += a[lo + i];
    return s;
  }
  let n2 = Math.floor(n / 2);
  n2 -= n2 % 8;
  return npSum(a, lo, n2) + npSum(a, lo + n2, n - n2);
}
const npMean = (a) => npSum(a) / a.length;

// Python's round(x, 4): to the nearest, an exact tie to the even digit
function round4(x) {
  const s = Math.abs(x).toFixed(20);
  const dot = s.indexOf('.');
  if (s[dot + 5] === '5' && /^0*$/.test(s.slice(dot + 6))) {
    const down = Number(s.slice(0, dot + 5));
    const even = Number(s[dot + 4]) % 2 === 0;
    return Math.sign(x) * Number((even ? down : down + 1e-4).toFixed(4));
  }
  return Number(x.toFixed(4));
}

function monitorLocal(entries, rules = R) {
  const rows = [];
  for (const e of entries || []) {
    if (!e || e.t == null || e.score_raw == null) continue;
    const t = wall(e.t);
    const z = typeof e.score_raw === 'number' ? e.score_raw : typeof e.score_raw === 'string' && e.score_raw.trim() ? Number(e.score_raw) : NaN;
    if (Number.isNaN(t) || !Number.isFinite(z)) continue;
    rows.push([t, z, !!e.mark]);
  }
  rows.sort((a, b) => a[0] - b[0]);   // stable, like Python's sort on the time alone
  const marks = rows.filter((r) => r[2]).map((r) => r[1]);
  const later = rows.filter((r) => !r[2]);
  const hours = Number(rules.monitor_hours) * 3600e3;
  const alarmLine = Number(rules.monitor_threshold);
  const watchLine = rules.monitor_watch != null ? Math.min(Number(rules.monitor_watch), alarmLine) : alarmLine;
  const level = (mean) => (mean >= alarmLine ? 'alarm' : mean >= watchLine ? 'watch' : 'queenright');
  const out = { status: 'need_mark', alarm: false, mark: null, mark_recordings: marks.length, score: null,
    threshold: round4(alarmLine), watch_threshold: round4(watchLine), hours: Number(rules.monitor_hours), recordings: 0,
    from: null, to: null, confident: false, close_call: [], series: [] };
  if (marks.length) {
    const mark = npMean(marks);
    out.mark = round4(mark);
    out.status = 'need_recordings';
    later.forEach(([t, z], i) => {
      const day = [];
      for (let k = 0; k <= i; k++) if (later[k][0] > t - hours) day.push(later[k][1] - mark);
      const mean = npMean(day);
      out.series.push({ t: iso(t), score: round4(z - mark), day: round4(mean), recordings: day.length, level: level(mean) });
    });
    if (later.length) {
      const last = out.series[out.series.length - 1];
      const lastT = later[later.length - 1][0];
      const dayTimes = later.filter((r) => r[0] > lastT - hours).map((r) => r[0]);
      const close = [];
      if (marks.length < rules.mark_min_recordings) close.push('few_marks');
      if (last.recordings < rules.monitor_min_recordings) close.push('few_recordings');
      if (Math.min(Math.abs(last.day - alarmLine), Math.abs(last.day - watchLine)) < rules.monitor_margin) close.push('alarm_threshold');
      Object.assign(out, { status: last.level, alarm: last.level === 'alarm', score: last.day, recordings: last.recordings,
        from: iso(dayTimes[0]), to: iso(dayTimes[dayTimes.length - 1]), confident: !close.length, close_call: close });
    }
  }
  out.title = D.monitor[out.status].title;
  out.action = D.monitor[out.status].action;
  return out;
}
window.NgheTo = { monitorLocal };   // so the mirror can be checked against /api/monitor

// every close-call flag in plain words
const dayFlag = (k, mon) => ({
  few_marks: `Mốc mới có ${mon.mark_recordings} bản ghi; cần ít nhất ${R.mark_min_recordings}.`,
  few_recordings: `${Math.round(mon.hours)} giờ gần nhất mới có ${mon.recordings} bản ghi; cần ít nhất ${R.monitor_min_recordings}.`,
  alarm_threshold: `Điểm ngày nằm cách một vạch dưới ${num(R.monitor_margin)}.`,
}[k] || k);
const oneFlag = (k, a) => ({
  short: `Bản ghi ngắn: ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây, cần ít nhất ${R.min_windows}.`,
  nobee_share: `Số đoạn vắng tiếng ong gần mức ${pct(R.nobee_share)}, mức để báo “Không nghe ong”.`,
  alarm_threshold: 'Điểm nằm sát ngưỡng.',
  no_mark: 'Tổ chưa có mốc, nên chưa so được với lúc tổ còn ổn.',
}[k] || k);

// ---------------------------------------------------------------- the notebook, in this browser
const STORE = 'nghe-to:so-to:v2';
let book = (() => {
  try { const b = JSON.parse(localStorage.getItem(STORE)); if (b && Array.isArray(b.hives)) return b; } catch { /* a blocked or broken store: start empty */ }
  return { hives: [], current: null };
})();
const pictures = new Map();     // spectrograms of the recordings analysed in this visit (too heavy to store)
let server = false;
let source = 'samples';         // what the recordings window lists: 'hive' or 'samples'
let openKey = null;             // 'e:<entry id>' or 's:<sample id>'

const hive = () => book.hives.find((h) => h.id === book.current) || book.hives[0] || null;
function save() {
  for (let pass = 0; pass < 2; pass++) {
    try { localStorage.setItem(STORE, JSON.stringify(book)); return true; } catch {
      // out of room: older recordings give up their strip of windows, their scores stay
      for (const h of book.hives) h.entries.slice().sort((a, b) => wall(a.t) - wall(b.t)).slice(0, Math.ceil(h.entries.length / 2)).forEach((e) => { delete e.w; });
    }
  }
  return false;
}
const markOf = (h) => { const m = (h ? h.entries : []).filter((e) => e.mark && Number.isFinite(e.score_raw)).map((e) => e.score_raw); return m.length ? npMean(m) : null; };
const byTimeDesc = (h) => h.entries.slice().sort((a, b) => wall(b.t) - wall(a.t));

function toEntry(a, { t, mark, file }) {
  return { id: `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`, t, mark: !!mark, file,
    score_raw: a.verdict.score_raw, dur: a.duration_s, n: a.n_windows, ws: a.window_seconds,
    v: a.verdict, m: a.mark, s: { used: a.sensors.used, values: a.sensors.values, notes: a.sensors.notes },
    w: a.windows.map((w) => [w.label, w.p.queenright, w.p.queenless, w.p.rejecting, w.p_bee, w.sure ? 1 : 0, w.silent ? 1 : 0]) };
}
function fromEntry(e) {
  const ws = e.ws || WS;
  return { duration_s: e.dur, n_windows: e.n, window_seconds: ws, verdict: e.v, mark: e.m, sensors: e.s || { used: false, values: {}, notes: [] },
    windows: (e.w || []).map((w, i) => ({ start: i * ws, end: Math.min((i + 1) * ws, e.dur || (i + 1) * ws), label: w[0], p: { queenright: w[1], queenless: w[2], rejecting: w[3] }, p_bee: w[4], sure: !!w[5], silent: !!w[6] })),
    picture: pictures.get(e.id) || null, file: e.file };
}

async function monitorOf(h) {
  const entries = (h ? h.entries : []).map((e) => ({ t: e.t, score_raw: e.score_raw, mark: !!e.mark }));
  if (server) {
    try {
      const r = await fetch('api/monitor', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ entries }) });
      if (r.ok) return await r.json();
    } catch { /* the server went away: the browser's own count stands in */ }
  }
  return monitorLocal(entries);
}

// ---------------------------------------------------------------- charts
// One renderer: stacked panels on one time axis, a y axis each. Text is drawn in the text colour,
// lines in the two series colours, status colours only for the two lines and the level strip.
const charts = new Map();
const ro = 'ResizeObserver' in window ? new ResizeObserver((list) => { for (const e of list) { const draw = charts.get(e.target); if (draw) requestAnimationFrame(draw); } }) : null;
function mount(el, draw) { charts.set(el, draw); if (ro) ro.observe(el); draw(); }
function unmount(el) { if (!el) return; charts.delete(el); if (ro) ro.unobserve(el); }

function ticks(lo, hi, n) {
  const raw = (hi - lo) / Math.max(n, 1);
  const mag = 10 ** Math.floor(Math.log10(raw));
  const step = (raw / mag >= 5 ? 5 : raw / mag >= 2 ? 2 : 1) * mag;
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(Math.abs(v) < step * 1e-6 ? 0 : v);
  return out;
}
function timeTicks(t0, t1, max) {
  const H = 3600e3, DAY = 24 * H, span = t1 - t0, out = [];
  if (span <= 2 * DAY) {
    const step = [1, 2, 3, 6, 12].find((h) => span / (h * H) <= max) || 12;
    for (let v = Math.ceil(t0 / (step * H)) * step * H; v <= t1; v += step * H) out.push([v, clock(v)]);
  } else {
    const step = [1, 2, 3, 5, 7, 10, 14].find((d) => span / (d * DAY) <= max) || 14;
    for (let v = Math.ceil(t0 / DAY) * DAY; v <= t1; v += step * DAY) out.push([v, dayMonth(v)]);
  }
  return out;
}

function drawChart(el, { t, panels, events = [], strips = [], tip, label, breakAt = Infinity, empty = '' }) {
  const W = Math.max(el.clientWidth, 200), H = Math.max(el.clientHeight, 110);
  const L = 46, RIGHT = 10, TOP = events.length ? 22 : 8, BOT = 24, GAP = 16, STRIP = strips.length ? 12 : 0;
  let t0 = t.length ? t[0] : Date.UTC(2000, 0, 1), t1 = t.length ? t[t.length - 1] : t0;
  if (t1 - t0 < 3600e3) { t0 -= 3600e3; t1 += 3600e3; }
  const sx = (v) => L + ((v - t0) / (t1 - t0)) * (W - L - RIGHT);
  const room = H - TOP - BOT - STRIP - GAP * (panels.length - 1);
  const weights = panels.reduce((a, p) => a + (p.weight || 1), 0);
  const f = (v) => Math.round(v * 10) / 10;
  let y = TOP, g = '';
  panels.forEach((p, k) => {
    const h = Math.max(room * (p.weight || 1) / weights, 24);
    let lo = Infinity, hi = -Infinity;
    for (const s of p.series) for (const v of s.values) if (v != null) { if (v < lo) lo = v; if (v > hi) hi = v; }
    for (const l of p.lines || []) { lo = Math.min(lo, l.v); hi = Math.max(hi, l.v); }
    if (p.domain) { lo = Math.min(lo, p.domain[0]); hi = Math.max(hi, p.domain[1]); }
    if (!(hi > lo)) { lo = Number.isFinite(lo) ? lo - 0.5 : 0; hi = lo + 1; }
    const m = (hi - lo) * 0.08;
    lo -= m; hi += m;
    const sy = (v) => y + ((hi - v) / (hi - lo)) * h;
    for (const tv of ticks(lo, hi, h > 130 ? 4 : 2)) {
      g += `<line class="hv-g" x1="${L}" x2="${W - RIGHT}" y1="${f(sy(tv))}" y2="${f(sy(tv))}"/><text x="${L - 8}" y="${f(sy(tv))}" dy=".32em" text-anchor="end">${p.fmt ? p.fmt(tv) : num(tv, 1)}</text>`;
    }
    if (p.title) g += `<text class="hv-pt" x="${L + 6}" y="${f(y + 12)}">${esc(p.title)}</text>`;
    for (const l of p.lines || []) g += `<line class="hv-ln hv-ln--${l.cls}" x1="${L}" x2="${W - RIGHT}" y1="${f(sy(l.v))}" y2="${f(sy(l.v))}"/>`;
    for (const s of p.series) {
      if (s.type === 'dots') {
        let c = '';
        s.values.forEach((v, i) => { if (v != null) c += `<circle cx="${f(sx(t[i]))}" cy="${f(sy(v))}" r="${s.r || 1.6}"/>`; });
        g += `<g class="hv-dots">${c}</g>`;
      } else {
        let d = '', pen = false;
        s.values.forEach((v, i) => {
          if (v == null) { pen = false; return; }
          const gap = i > 0 && t[i] - t[i - 1] > breakAt;
          d += `${pen && !gap ? 'L' : 'M'}${f(sx(t[i]))} ${f(sy(v))}`;
          pen = true;
        });
        g += `<path class="hv-ln hv-se--${s.cls}" d="${d}"/>`;
        if (t.length === 1 && s.values[0] != null) g += `<circle class="hv-one hv-se--${s.cls}" cx="${f(sx(t[0]))}" cy="${f(sy(s.values[0]))}" r="3"/>`;
      }
    }
    y += h;
    if (k === 0 && STRIP) {
      for (const st of strips) {
        let a = null;
        const put = (b) => { g += `<rect class="hv-band hv-band--${st.cls}" x="${f(sx(t[a]))}" y="${f(y + 4)}" width="${f(Math.max(sx(Math.min(t[b] + 3600e3, t1)) - sx(t[a]), 1.5))}" height="6"/>`; };
        st.values.forEach((v, i) => {
          const broken = i > 0 && t[i] - t[i - 1] > breakAt;
          if (a != null && (!v || broken)) { put(i - 1); a = null; }
          if (v && a == null) a = i;
        });
        if (a != null) put(t.length - 1);
      }
      y += STRIP;
    }
    y += GAP;
  });
  const foot = H - BOT;
  events.forEach((e, i) => {
    const ex = f(sx(e.t));
    g += `<line class="hv-ln hv-ln--event" x1="${ex}" x2="${ex}" y1="${TOP - 4}" y2="${foot}"/><circle class="hv-evc" cx="${ex}" cy="9" r="8"/><text class="hv-evt" x="${ex}" y="9" dy=".34em" text-anchor="middle">${i + 1}</text>`;
  });
  for (const [v, text] of timeTicks(t0, t1, Math.max(Math.floor((W - L) / 76), 2))) g += `<text x="${f(sx(v))}" y="${H - 6}" text-anchor="middle">${text}</text>`;
  g += `<line class="hv-cross" x1="0" x2="0" y1="${TOP - 4}" y2="${foot}" visibility="hidden"/>`;
  el.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label || '')}">${g}</svg>${empty ? `<p class="hv-chart__empty"><span>${esc(empty)}</span></p>` : ''}<div class="hv-tip" hidden></div>`;
  const cross = $('.hv-cross', el), tipEl = $('.hv-tip', el);
  el.onpointerleave = () => { cross.setAttribute('visibility', 'hidden'); tipEl.hidden = true; };
  el.onpointermove = (ev) => {
    if (!t.length || !tip) return;
    const box = el.getBoundingClientRect();
    const tv = t0 + ((ev.clientX - box.left - L) / (W - L - RIGHT)) * (t1 - t0);
    let lo = 0, hi = t.length - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (t[mid] < tv) lo = mid; else hi = mid; }
    const i = Math.abs(t[lo] - tv) <= Math.abs(t[hi] - tv) ? lo : hi;
    const x = sx(t[i]);
    cross.setAttribute('x1', x); cross.setAttribute('x2', x); cross.setAttribute('visibility', 'visible');
    tipEl.innerHTML = tip(i);
    tipEl.hidden = false;
    const tw = tipEl.offsetWidth, th = tipEl.offsetHeight;
    tipEl.style.left = `${Math.max(4, Math.min(x + 12 + tw > W ? x - 12 - tw : x + 12, W - tw - 4))}px`;
    tipEl.style.top = `${Math.max(4, Math.min(ev.clientY - box.top - th / 2, H - th - 4))}px`;
  };
}

const legend = (items) => `<ul class="hv-legend">${items.map(([cls, text]) => `<li><i class="hv-key hv-key--${cls}"></i>${text}</li>`).join('')}</ul>`;

// a score on its scale with the lines it is read against
function meter(score, lines, lo, hi, scoreLabel) {
  if (score != null) { const room = (hi - lo) * 0.08; lo = Math.min(lo, score - room); hi = Math.max(hi, score + room); }
  const share = (v) => (v - lo) / (hi - lo);
  const at = (v) => `${(share(v) * 100).toFixed(1)}%`;
  const edge = (v) => (share(v) < 0.2 ? ' data-edge="l"' : share(v) > 0.8 ? ' data-edge="r"' : '');
  const first = lines[0], last = lines[lines.length - 1];
  return `<div class="hv-meter"><div class="hv-meter__track"><div class="hv-zones" style="--w:${at(first.v)};--a:${at(last.v)}"></div>`
    + (score != null ? `<b class="hv-pin" style="left:${at(score)}"></b><span class="hv-pin__label" style="left:${at(score)}"${edge(score)}>${esc(scoreLabel)} ${num(score)}</span>` : '')
    + `</div><div class="hv-ticks" data-n="${lines.length}">${lines.map((l) => `<span style="left:${at(l.v)}"${edge(l.v)}>${esc(l.name)} ${num(l.v)}</span>`).join('')}</div></div>`;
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
  const flags = (v.close_call || []).map((k) => `<li>${esc(oneFlag(k, a))}</li>`).join('');
  const scored = v.score != null && v.threshold != null;
  const scale = scored ? meter(v.score, [{ v: v.threshold, name: 'ngưỡng' }], own ? -1.5 : 0, own ? 2 : 1, 'điểm') : '';
  const cells = a.windows.map((w, i) => `<i data-i="${i}" data-st="${cellKey(w)}"${w.sure ? '' : ' data-unsure'}></i>`).join('');
  const notes = (a.sensors?.notes || []).map((n) => `<li data-lv="${esc(n.level)}"><i></i><span>${esc(n.text)}</span></li>`).join('');
  return `<div class="hv-open"><div class="hv-open__a">
    <div class="hv-head"><p class="hv-title">${esc(meta.title)}</p><p class="hv-meta">${esc(meta.sub)}</p></div>
    ${meta.audio ? `<audio class="hv-audio" controls preload="none" src="${esc(meta.audio)}"></audio>` : ''}
    ${meta.log ? `<p class="hv-log"><span>Sổ nuôi ghi</span><b>${esc(meta.log)}</b></p><p class="hv-ref">Kết luận dưới đây do bản Nghe Tổ chưa từng nghe tổ ${esc(meta.hive)} đưa ra. Một bản ghi riêng lẻ chỉ để tham khảo; kết luận đáng dựa vào là của cả ngày.</p>` : ''}
    <div class="hv-verdict" data-st="${st}">
      <div class="hv-verdict__top"><span class="hv-chip" data-st="${st}">${SHORT[v.status] || esc(v.status)}</span>${v.confident ? '' : '<span class="hv-chip hv-chip--plain">Chưa chắc</span>'}</div>
      <p class="hv-verdict__title">${esc(v.title)}</p>
      <p class="hv-verdict__why">${esc(v.meaning)}</p>
      <p class="hv-verdict__act">${esc(v.action)}</p>
      ${v.note ? `<p class="hv-verdict__note">${esc(v.note)}</p>` : ''}
    </div>
    </div><div class="hv-open__b">
    ${scored ? `<div class="hv-block"><p class="hv-block__t">${own ? `Điểm so với mốc của tổ (mốc ${num(v.mark)})` : 'Điểm khi tổ chưa có mốc'}</p>${scale}</div>` : ''}
    ${flags ? `<ul class="hv-flags">${flags}</ul>` : ''}
    ${a.windows.length ? `<div class="hv-block">
      <p class="hv-block__t">Từng đoạn ${ws} giây</p>
      <ul class="hv-legend"><li><i class="hv-key hv-key--st" data-st="ok"></i>Nghe như có chúa <b>${counts.ok}</b></li><li><i class="hv-key hv-key--st" data-st="alarm"></i>Nghe như có vấn đề <b>${counts.alarm}</b></li><li><i class="hv-key hv-key--st" data-st="none"></i>Vắng tiếng ong <b>${counts.none}</b></li></ul>
      ${a.picture ? `<div class="hv-spec"><img src="${esc(a.picture)}" alt="Ảnh phổ của bản ghi: tần số theo thời gian" decoding="async"></div>` : ''}
      <div class="hv-strip" data-strip${a.windows.length > 120 ? ' data-many' : ''}>${cells}</div>
      <div class="hv-axis"><span>0:00</span><span>${mmss((a.duration_s || 0) / 2)}</span><span>${mmss(a.duration_s || 0)}</span></div>
      <p class="hv-detail" data-detail>Rê chuột lên dải màu để xem từng đoạn.</p>
    </div>` : ''}
    ${notes ? `<div class="hv-block"><p class="hv-block__t">Ghi chú từ cảm biến</p><ul class="hv-notes">${notes}</ul></div>` : ''}
  </div></div>`;
}
function wireStrip(host, a) {
  const strip = $('[data-strip]', host), detail = $('[data-detail]', host);
  if (!strip || !detail) return;
  const rest = detail.textContent;
  const show = (ev) => {
    const i = ev.target.dataset?.i;
    if (i == null) return;
    const w = a.windows[+i];
    detail.innerHTML = `<b>${mmss(w.start)}–${mmss(w.end)}</b> ${Object.entries(STATE_VI).map(([k, name]) => `${name} ${pct(w.p[k])}`).join(' · ')} · tiếng ong ${pct(w.p_bee)}${w.sure ? '' : ' · máy chưa chắc'}`;
  };
  strip.onpointermove = show;
  strip.onclick = show;
  strip.onpointerleave = (ev) => { if (ev.pointerType === 'mouse') detail.textContent = rest; };
}

// ---------------------------------------------------------------- window A: add a recording, read the day
const bookEl = $('[data-book]'), recsEl = $('[data-recs]');
const form = $('[data-form]'), dayEl = $('[data-day]'), listEl = $('[data-list]'), openEl = $('[data-open]');
const hiveSel = $('[data-hive]'), hiveRow = $('[data-hive-row]'), hiveNew = $('[data-hive-new]'), hiveName = $('#hv-hive-name');
const timeIn = $('[data-time]'), markIn = $('[data-mark]'), fileIn = $('[data-file]'), fileName = $('[data-file-name]');
const msgEl = $('[data-form-msg]'), submitBtn = $('[data-submit]'), recBtn = $('[data-record]'), recText = $('[data-record-text]');
const SENSORS = [['hive_temp', 'Nhiệt độ trong tổ', -20, 70], ['hive_humidity', 'Độ ẩm trong tổ', 0, 100], ['weather_temp', 'Nhiệt độ ngoài trời', -30, 60],
  ['weather_humidity', 'Độ ẩm ngoài trời', 0, 100], ['wind_speed', 'Gió', 0, 60], ['cloud', 'Mây', 0, 100]];
const fileHint = fileName.textContent;
let picked = null;              // { blob, name }
let busy = false;
let dayRun = 0;

function say(text, kind = 'warn') { msgEl.textContent = text; msgEl.dataset.kind = kind; msgEl.hidden = !text; }
function setView(app, view) { app.dataset.view = view; $$('[data-view-btn]', app).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.viewBtn === view))); }
for (const app of [bookEl, recsEl]) app.addEventListener('click', (ev) => { const b = ev.target.closest('[data-view-btn]'); if (b) setView(app, b.dataset.viewBtn); });

function renderHives() {
  const h = hive();
  hiveSel.innerHTML = book.hives.map((x) => `<option value="${esc(x.id)}"${h && x.id === h.id ? ' selected' : ''}>${esc(x.name)}</option>`).join('');
  hiveRow.hidden = !book.hives.length;
  if (!book.hives.length) hiveNew.hidden = false;
}
function addHive(name) {
  const h = { id: `h${Date.now().toString(36)}`, name: name.slice(0, 40), entries: [] };
  book.hives.push(h);
  book.current = h.id;
  hiveName.value = '';
  hiveNew.hidden = true;
  save();
  renderHives();
  return h;
}

async function renderDay() {
  const run = ++dayRun;
  const h = hive();
  const mon = await monitorOf(h);
  if (run !== dayRun) return;
  const st = KEY[mon.status] || 'none';
  const judged = LEVELS.includes(mon.status);
  const flags = mon.close_call.map((k) => `<li>${esc(dayFlag(k, mon))}</li>`).join('');
  unmount($('[data-series]', dayEl));
  dayEl.innerHTML = `<div class="hv-day">
    <div class="hv-verdict" data-st="${st}">
      <div class="hv-verdict__top"><span class="hv-chip" data-st="${st}">${SHORT[mon.status]}</span>${judged && !mon.confident ? '<span class="hv-chip hv-chip--plain">Chưa chắc</span>' : ''}<span class="hv-verdict__for">${h ? esc(h.name) : 'Chưa có tổ nào'}</span></div>
      <p class="hv-verdict__title">${esc(mon.title)}</p>
      <p class="hv-verdict__act">${esc(mon.action)}</p>
    </div>
    <div class="hv-block"><p class="hv-block__t">Điểm ngày so với hai vạch</p>${meter(mon.score, [{ v: mon.watch_threshold, name: 'theo dõi' }, { v: mon.threshold, name: 'báo động' }], -0.2, 0.5, 'điểm ngày')}</div>
    <dl class="hv-facts">
      <div><dt>Bản ghi trong ${Math.round(mon.hours)} giờ gần nhất</dt><dd>${mon.recordings}<span> cần ${R.monitor_min_recordings}</span></dd></div>
      <div><dt>Mốc của tổ</dt><dd>${num(mon.mark)}<span> từ ${mon.mark_recordings} bản ghi, cần ${R.mark_min_recordings}</span></dd></div>
      <div><dt>Khoảng đang tính</dt><dd>${mon.from ? `${stamp(mon.from)}<span> đến ${stamp(mon.to)}</span>` : '–'}</dd></div>
    </dl>
    ${flags ? `<ul class="hv-flags">${flags}</ul>` : ''}
    ${legend([['dots', 'Điểm từng bản ghi'], ['a', 'Điểm ngày'], ['watch', `Vạch theo dõi ${num(mon.watch_threshold)}`], ['alarm', `Vạch báo động ${num(mon.threshold)}`]])}
    <div class="hv-chart" data-series></div>
  </div>`;
  const t = mon.series.map((s) => wall(s.t));
  const el = $('[data-series]', dayEl);
  mount(el, () => drawChart(el, {
    t, label: `Điểm từng bản ghi và điểm ngày của ${h ? h.name : 'tổ'}, so với vạch theo dõi và vạch báo động`,
    empty: mon.series.length ? '' : 'Chưa có bản ghi nào sau mốc.',
    panels: [{ fmt: (v) => num(v, 1), domain: [-0.2, 0.5], lines: [{ v: mon.watch_threshold, cls: 'watch' }, { v: mon.threshold, cls: 'alarm' }],
      series: [{ type: 'dots', r: 2.2, values: mon.series.map((s) => s.score) }, { type: 'line', cls: 'a', values: mon.series.map((s) => s.day) }] }],
    tip: (i) => { const s = mon.series[i]; return `<b>${stamp(s.t)}</b><span>Điểm bản ghi ${num(s.score)}</span><span>Điểm ngày ${num(s.day)}</span><span>${s.recordings} bản ghi trong ${Math.round(mon.hours)} giờ</span><span>${SHORT[s.level]}</span>`; },
  }));
  renderList(mon);
}

// ---------------------------------------------------------------- window B: the recordings and the open analysis
function renderList(mon) {
  const h = hive();
  const n = h ? h.entries.length : 0;
  $$('[data-src]', recsEl).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.src === source)));
  $('[data-src-hive]').textContent = `${h ? h.name : 'Sổ của tổ'} (${n})`;
  $('[data-foot]').hidden = source !== 'hive' || !h;
  if (source === 'samples') {
    listEl.innerHTML = D.samples.map((s) => `<li><button type="button" class="hv-row${openKey === `s:${s.id}` ? ' is-sel' : ''}" data-sample="${esc(s.id)}">
      <span class="ui-avatar" data-tone="${1 + D.hives.findIndex((x) => x.id === s.hive)}">${esc(s.hive)}</span>
      <span class="hv-row__a">${stamp(s.time)}</span><span class="hv-row__b">${esc(s.notes.label)}</span>
      <span class="hv-chip" data-st="${KEY[s.status] || 'none'}">${SHORT[s.status] || esc(s.status)}${s.confident ? '' : ', chưa chắc'}</span></button></li>`).join('');
    return;
  }
  if (!n) { listEl.innerHTML = `<li class="hv-none">Sổ của ${h ? esc(h.name) : 'tổ'} chưa có bản ghi. Bản ghi bạn thêm sẽ nằm ở đây, mới nhất ở trên.</li>`; return; }
  const mark = mon ? mon.mark : null;
  listEl.innerHTML = byTimeDesc(h).map((e) => {
    const rel = mark != null && Number.isFinite(e.score_raw) ? ` ${num(round4(e.score_raw - mark))}` : '';
    const st = e.mark ? 'none' : KEY[e.v?.status] || 'none';
    return `<li class="hv-entry${openKey === `e:${e.id}` ? ' is-sel' : ''}"><button type="button" class="hv-row" data-entry="${esc(e.id)}">
      <span class="hv-row__a">${stamp(e.t)}</span><span class="hv-row__b">${esc(e.file || 'bản ghi')}</span>
      <span class="hv-chip" data-st="${st}">${e.mark ? 'Mốc' : `${SHORT[e.v?.status] || 'Bản ghi'}${rel}`}</span></button>
      <button type="button" class="hv-btn hv-btn--sm" data-mark-toggle="${esc(e.id)}" aria-pressed="${e.mark ? 'true' : 'false'}" title="Dùng bản ghi này làm mốc của tổ">Mốc</button>
      <button type="button" class="hv-btn hv-btn--sm" data-del="${esc(e.id)}" aria-label="Xoá bản ghi ${stamp(e.t)}">Xoá</button></li>`;
  }).join('');
}

const sampleCache = new Map([[D.first.id, D.first]]);
async function openSample(id) {
  openKey = `s:${id}`;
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
      if (openKey === `s:${id}`) openEl.innerHTML = '<div class="hv-open"><p class="hv-wait">Chưa tải được bản ghi này. Kiểm tra kết nối rồi bấm lại.</p></div>';
      return;
    }
  }
  if (openKey !== `s:${id}`) return;
  const a = s.analysis;
  openEl.innerHTML = analysisHTML(a, { title: `Tổ ${s.hive} · ${stamp(s.time)}`, sub: `${s.recorder} · ${mmss(a.duration_s)} · ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây`, audio: s.file, log: s.notes.label, hive: s.hive });
  wireStrip(openEl, a);
  openEl.parentElement.scrollTop = 0;
}
function openEntry(id) {
  const h = hive();
  const e = h && h.entries.find((x) => x.id === id);
  if (!e) return;
  openKey = `e:${id}`;
  $$('.hv-entry', listEl).forEach((li) => li.classList.toggle('is-sel', $('[data-entry]', li).dataset.entry === id));
  const a = fromEntry(e);
  openEl.innerHTML = analysisHTML(a, { title: `${h.name} · ${stamp(e.t)}`, sub: `${e.file || 'bản ghi'} · ${mmss(a.duration_s || 0)} · ${a.n_windows} đoạn ${Math.round(a.window_seconds)} giây${e.mark ? ' · đang là mốc' : ''}` });
  wireStrip(openEl, a);
  openEl.parentElement.scrollTop = 0;
}
function openDefault() {
  const h = hive();
  if (source === 'hive' && h && h.entries.length) openEntry(byTimeDesc(h)[0].id);
  else if (source === 'hive') { openKey = null; openEl.innerHTML = `<div class="hv-open"><p class="hv-wait">Bản ghi vừa thêm sẽ mở ở đây: kết luận, từng đoạn ${WS} giây, ảnh phổ và ghi chú cảm biến.</p></div>`; }
  else openSample(openKey && openKey.startsWith('s:') ? openKey.slice(2) : D.first.id);
}
function setSource(next) { source = next; renderDay(); openDefault(); }

function csvOf(h, mon) {
  const rows = [['to', 'thoi_gian', 'tep', 'la_moc', 'diem_tho', 'diem_so_voi_moc', 'diem_ngay', 'ban_ghi_trong_ngay', 'muc_ngay', 'ket_luan_ban_ghi', ...SENSORS.map((s) => s[0])]];
  const later = h.entries.filter((e) => !e.mark && Number.isFinite(e.score_raw) && !Number.isNaN(wall(e.t))).sort((a, b) => wall(a.t) - wall(b.t));
  const day = new Map(later.map((e, i) => [e.id, mon.series[i]]));
  for (const e of h.entries.slice().sort((a, b) => wall(a.t) - wall(b.t))) {
    const s = day.get(e.id);
    rows.push([h.name, e.t, e.file || '', e.mark ? 1 : 0, e.score_raw ?? '', s ? s.score : '', s ? s.day : '', s ? s.recordings : '', s ? s.level : '', e.v?.status || '', ...SENSORS.map(([k]) => e.s?.values?.[k] ?? '')]);
  }
  return rows.map((r) => r.map((c) => (/[",\n;]/.test(String(c)) ? `"${String(c).replace(/"/g, '""')}"` : String(c))).join(',')).join('\r\n');
}

const confirmEl = $('[data-confirm]'), footMain = $('[data-foot-main]');
const askDelete = (on) => { confirmEl.hidden = !on; footMain.hidden = on; };
recsEl.addEventListener('click', async (ev) => {
  const el = (q) => ev.target.closest(q);
  const h = hive();
  let b;
  if ((b = el('[data-src]'))) { askDelete(false); setSource(b.dataset.src); return; }
  if ((b = el('[data-sample]'))) { setView(recsEl, 'open'); openSample(b.dataset.sample); return; }
  if ((b = el('[data-entry]'))) { setView(recsEl, 'open'); openEntry(b.dataset.entry); return; }
  if ((b = el('[data-mark-toggle]')) && h) {
    const e = h.entries.find((x) => x.id === b.dataset.markToggle);
    if (e) { e.mark = !e.mark; save(); await renderDay(); if (openKey === `e:${e.id}`) openEntry(e.id); }
    return;
  }
  if ((b = el('[data-del]')) && h) {
    const id = b.dataset.del;
    h.entries = h.entries.filter((x) => x.id !== id);
    pictures.delete(id);
    save();
    await renderDay();
    if (openKey === `e:${id}`) openDefault();
    return;
  }
  if (el('[data-csv]') && h) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['﻿', csvOf(h, monitorLocal(h.entries))], { type: 'text/csv;charset=utf-8' }));
    a.download = `so-to-${h.name.replace(/[^\p{L}\p{N}]+/gu, '-').toLowerCase() || 'to'}.csv`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    return;
  }
  if (el('[data-hive-del]') && h) { $('[data-confirm-text]').textContent = `Xoá ${h.name} cùng ${h.entries.length} bản ghi của tổ này khỏi sổ?`; askDelete(true); return; }
  if (el('[data-confirm-no]')) { askDelete(false); return; }
  if (el('[data-confirm-yes]') && h) {
    h.entries.forEach((e) => pictures.delete(e.id));
    book.hives = book.hives.filter((x) => x.id !== h.id);
    book.current = book.hives[0]?.id || null;
    save();
    askDelete(false);
    renderHives();
    setSource(hive() && hive().entries.length ? 'hive' : 'samples');
  }
});

// ---------------------------------------------------------------- the form
hiveSel.addEventListener('change', () => { book.current = hiveSel.value; save(); askDelete(false); setSource(hive().entries.length ? 'hive' : source); });
$('[data-hive-add]').addEventListener('click', () => { hiveNew.hidden = !hiveNew.hidden; if (!hiveNew.hidden) hiveName.focus(); });
$('[data-hive-save]').addEventListener('click', () => {
  const name = hiveName.value.trim();
  if (!name) { say('Đặt tên cho tổ, ví dụ: Tổ số 3.'); hiveName.focus(); return; }
  addHive(name);
  say('');
  setSource('hive');
});
$('[data-pick]').addEventListener('click', () => fileIn.click());
fileIn.addEventListener('change', () => {
  const f = fileIn.files[0];
  if (!f) return;
  if (!/\.(wav|flac|ogg|mp3)$/i.test(f.name)) { say('Chỉ nhận tệp WAV, FLAC, OGG hoặc MP3.'); fileIn.value = ''; return; }
  if (f.size > 200 * 1024 * 1024) { say('Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.'); fileIn.value = ''; return; }
  picked = { blob: f, name: f.name };
  fileName.textContent = `${f.name} · ${(f.size / 1e6).toFixed(1).replace('.', ',')} MB`;
  say('');
});

// the microphone: mono, untouched by the browser's noise filters, kept as 16-bit WAV
let rec = null;
function wavOf(chunks, rate) {
  const n = chunks.reduce((a, c) => a + c.length, 0);
  const buf = new DataView(new ArrayBuffer(44 + n * 2));
  const text = (o, s) => { for (let i = 0; i < s.length; i++) buf.setUint8(o + i, s.charCodeAt(i)); };
  text(0, 'RIFF'); buf.setUint32(4, 36 + n * 2, true); text(8, 'WAVEfmt '); buf.setUint32(16, 16, true); buf.setUint16(20, 1, true); buf.setUint16(22, 1, true);
  buf.setUint32(24, rate, true); buf.setUint32(28, rate * 2, true); buf.setUint16(32, 2, true); buf.setUint16(34, 16, true); text(36, 'data'); buf.setUint32(40, n * 2, true);
  let o = 44;
  for (const c of chunks) for (let i = 0; i < c.length; i++, o += 2) { const s = Math.max(-1, Math.min(1, c[i])); buf.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); }
  return new Blob([buf], { type: 'audio/wav' });
}
function stopRecord() {
  if (!rec) return;
  const { stream, ctx, proc, src, chunks, timer } = rec;
  const rate = ctx.sampleRate;
  const seconds = chunks.reduce((a, c) => a + c.length, 0) / rate;
  clearInterval(timer);
  proc.disconnect(); src.disconnect();
  stream.getTracks().forEach((tr) => tr.stop());
  ctx.close();
  rec = null;
  recBtn.setAttribute('aria-pressed', 'false');
  recText.textContent = 'Thu âm';
  if (seconds < R.min_windows * WS) { say(`Bản thu mới dài ${Math.floor(seconds)} giây. Thu ít nhất ${R.min_windows * WS} giây rồi dừng.`); return; }
  const d = new Date();
  picked = { blob: wavOf(chunks, rate), name: `thu-am-${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}-${pad2(d.getHours())}${pad2(d.getMinutes())}.wav` };
  fileName.textContent = `${picked.name} · ${mmss(seconds)}`;
  timeIn.value = nowLocal();
  say('');
}
recBtn.addEventListener('click', async () => {
  if (rec) { stopRecord(); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 } }); } catch {
    say('Trình duyệt chưa được dùng micro. Cho phép micro rồi bấm Thu âm lại, hoặc chọn một tệp có sẵn.');
    return;
  }
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const src = ctx.createMediaStreamSource(stream);
  const proc = ctx.createScriptProcessor(4096, 1, 1);
  const chunks = [];
  const t0 = performance.now();
  proc.onaudioprocess = (e) => { chunks.push(new Float32Array(e.inputBuffer.getChannelData(0))); if ((performance.now() - t0) / 1000 >= 600) stopRecord(); };
  src.connect(proc); proc.connect(ctx.destination);
  rec = { stream, ctx, proc, src, chunks, timer: setInterval(() => { recText.textContent = `Dừng ${mmss((performance.now() - t0) / 1000)}`; }, 500) };
  recBtn.setAttribute('aria-pressed', 'true');
  recText.textContent = 'Dừng 0:00';
  say('');
});

form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  if (busy || !server) return;
  let h = hive();
  const typed = hiveName.value.trim();
  if (!hiveNew.hidden && typed) h = addHive(typed);
  if (!h) { say('Đặt tên cho tổ trước, ví dụ: Tổ số 3.'); hiveName.focus(); return; }
  if (!picked) { say('Chọn một tệp ghi âm, hoặc bấm Thu âm.'); return; }
  const t = timeIn.value;
  if (!t || Number.isNaN(wall(t))) { say('Ghi ngày và giờ của bản ghi.'); timeIn.focus(); return; }
  const fd = new FormData();
  fd.append('file', picked.blob, picked.name);
  for (const [k, name, lo, hi] of SENSORS) {
    const raw = $(`[data-sensor="${k}"]`).value.trim().replace(',', '.');
    if (!raw) continue;
    const v = Number(raw);
    if (!Number.isFinite(v) || v < lo || v > hi) { say(`${name} phải nằm trong khoảng ${lo} đến ${hi}.`); $('.hv-more').open = true; return; }
    fd.append(k, String(v));
  }
  const ms = wall(t);
  fd.append('hour', String(new Date(ms).getUTCHours() + new Date(ms).getUTCMinutes() / 60));
  const mark = markOf(h);
  if (mark != null && Math.abs(mark) <= 20) fd.append('mark', String(mark));
  busy = true;
  submitBtn.disabled = true;
  say('Đang phân tích. Bản ghi đầu tiên mất vài giây.', 'wait');
  try {
    const r = await fetch('api/analyze', { method: 'POST', body: fd });
    const j = await r.json().catch(() => null);
    if (!r.ok || !j || !j.verdict) { say(typeof j?.detail === 'string' ? j.detail : 'Máy phân tích chưa trả lời được. Thử lại sau ít phút.'); return; }
    const e = toEntry(j, { t, mark: markIn.checked, file: picked.name });
    if (j.picture) pictures.set(e.id, j.picture);
    h.entries.push(e);
    const kept = save();
    picked = null; fileIn.value = ''; fileName.textContent = fileHint; markIn.checked = false;
    say(kept ? '' : 'Trình duyệt hết chỗ lưu. Bản ghi này chỉ còn tới khi đóng trang; xuất CSV để giữ lại.');
    source = 'hive';
    await renderDay();
    openEntry(e.id);
    setView(bookEl, 'open');
  } catch {
    say('Mất kết nối tới máy phân tích. Kiểm tra rồi thử lại.');
  } finally {
    busy = false;
    submitBtn.disabled = false;
  }
});

// ---------------------------------------------------------------- the diary of the four sample hives
const diary = $('[data-diary]');
function renderDiary(id) {
  const h = D.hives.find((x) => x.id === id) || D.hives[0];
  const t = h.t.map(wall);
  $$('[data-diary-tab]', diary).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.diaryTab === h.id)));
  $('[data-diary-facts]', diary).textContent = `${h.recorder}: ${h.hours} giờ có bản ghi, từ ${stamp(h.from)} đến ${stamp(h.to)}. Theo sổ nuôi, ${h.trouble_hours} giờ trong đó tổ có vấn đề.`;
  const cell = (s, k) => (k === 'delay' ? (s.delay_hours == null ? 'không báo' : `${Math.round(s.delay_hours)} giờ`) : pct(s[k]));
  $('[data-diary-sum]', diary).innerHTML = `<table class="hv-sum"><thead><tr><th scope="col">Tổ ${esc(h.id)}</th><th scope="col">Vạch theo dõi ${num(h.thresholds.watch)}</th><th scope="col">Vạch báo động ${num(h.thresholds.alarm)}</th></tr></thead><tbody>
    <tr><th scope="row">Báo lần đầu sau khi bắt chúa</th><td>${cell(h.summary.watch, 'delay')}</td><td>${cell(h.summary.alarm, 'delay')}</td></tr>
    <tr><th scope="row">Giờ có vấn đề bắt được</th><td>${cell(h.summary.watch, 'caught_share')}</td><td>${cell(h.summary.alarm, 'caught_share')}</td></tr>
    <tr><th scope="row">Giờ yên ổn báo nhầm</th><td>${cell(h.summary.watch, 'false_alarm_share')}</td><td>${cell(h.summary.alarm, 'false_alarm_share')}</td></tr></tbody></table>`;
  $('[data-diary-legend]', diary).innerHTML = legend([['dots', 'Điểm từng giờ'], ['a', 'Điểm ngày, và số đo trong tổ'], ['b', 'Số đo ngoài trời'], ['watch', `Vạch theo dõi ${num(h.thresholds.watch)}`], ['alarm', `Vạch báo động ${num(h.thresholds.alarm)}`],
    ['band-mark', 'Giờ làm mốc'], ['band-watch', 'Giờ ở mức theo dõi'], ['band-alarm', 'Giờ ở mức báo động']]);
  $('[data-diary-events]', diary).innerHTML = `<ol class="hv-events">${h.events.map((e, i) => `<li><b>${i + 1}</b><span>${esc(e.label)}</span><time>${stamp(e.t)}</time></li>`).join('')}</ol>`;
  const el = $('[data-diary-chart]', diary);
  mount(el, () => drawChart(el, {
    t, breakAt: 2.5 * 3600e3, label: `Nhật ký từng giờ của tổ ${h.id}: điểm ngày so với hai vạch, nhiệt độ và độ ẩm`,
    events: h.events.map((e) => ({ t: wall(e.t), label: e.label })),
    strips: [{ cls: 'mark', values: h.baseline }, { cls: 'watch', values: h.level.map((l) => l === 1) }, { cls: 'alarm', values: h.level.map((l) => l === 2) }],
    panels: [
      { weight: 5, title: 'Điểm so với mốc', fmt: (v) => num(v, 1), lines: [{ v: h.thresholds.watch, cls: 'watch' }, { v: h.thresholds.alarm, cls: 'alarm' }],
        series: [{ type: 'dots', values: h.hourly }, { type: 'line', cls: 'a', values: h.score }] },
      { weight: 2, title: 'Nhiệt độ, °C', fmt: (v) => num(v, 0), series: [{ type: 'line', cls: 'b', values: h.weather_temp }, { type: 'line', cls: 'a', values: h.hive_temp }] },
      { weight: 2, title: 'Độ ẩm, %', fmt: (v) => num(v, 0), series: [{ type: 'line', cls: 'b', values: h.weather_humidity }, { type: 'line', cls: 'a', values: h.hive_humidity }] },
    ],
    tip: (i) => `<b>${stamp(h.t[i])}</b><span>Điểm ngày ${num(h.score[i])} · ${h.baseline[i] ? 'giờ làm mốc' : SHORT[LEVELS[h.level[i]]]}</span><span>Điểm giờ ${num(h.hourly[i])}</span><span>Sổ nuôi: ${esc(D.status[String(h.status[i])]?.label || '')}</span><span>Nhiệt độ: tổ ${num(h.hive_temp[i], 1)} °C, ngoài ${num(h.weather_temp[i], 1)} °C</span><span>Độ ẩm: tổ ${num(h.hive_humidity[i], 0)}%, ngoài ${num(h.weather_humidity[i], 0)}%</span>`,
  }));
}
if (diary) {
  $('[data-diary-tabs]', diary).innerHTML = D.hives.map((h) => `<button type="button" class="tab" data-diary-tab="${esc(h.id)}" aria-pressed="false">Tổ ${esc(h.id)}</button>`).join('');
  diary.addEventListener('click', (ev) => { const b = ev.target.closest('[data-diary-tab]'); if (b) renderDiary(b.dataset.diaryTab); });
  renderDiary(diary.dataset.diary);
}

// ---------------------------------------------------------------- the page around the app
// The kit puts an English pause disc on the hero's moving ground; the page speaks Vietnamese. The disc
// becomes a toggle: one name, aria-pressed for its state, a tooltip that says what a click does.
const PAUSED = { 'Pause animation': false, 'Play animation': true };
function localisePause(btn) {
  const label = btn.getAttribute('aria-label');
  if (!(label in PAUSED)) return;
  const paused = PAUSED[label];
  btn.setAttribute('aria-label', 'Tạm dừng hình động');
  btn.setAttribute('aria-pressed', String(paused));
  btn.title = paused ? 'Cho hình động chạy tiếp' : 'Tạm dừng hình động';
}
new MutationObserver((list) => {
  for (const m of list) {
    if (m.type === 'attributes') { if (m.target.classList?.contains('loop-pause')) localisePause(m.target); continue; }
    for (const n of m.addedNodes) {
      if (n.nodeType !== 1) continue;
      if (n.classList.contains('loop-pause')) localisePause(n);
      n.querySelectorAll('.loop-pause').forEach(localisePause);
    }
  }
}).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ['aria-label'] });
$$('.loop-pause').forEach(localisePause);

// the nav marks the section that holds the middle of the screen
const navLinks = new Map($$('.nav__links > .nav__item > .nav__link').map((a) => [a.getAttribute('href'), a]));
if ('IntersectionObserver' in window) {
  const mark = (id) => navLinks.forEach((a, href) => { if (href === `#${id}`) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
  const io = new IntersectionObserver((list) => { for (const e of list) if (e.isIntersecting) mark(e.target.id); }, { rootMargin: '-50% 0px -50% 0px' });
  $$('main > section').forEach((s) => io.observe(s));
}

// ---------------------------------------------------------------- start
async function probe() {
  if (location.protocol === 'file:') return false;
  try {
    const c = new AbortController();
    const timer = setTimeout(() => c.abort(), 1500);
    const r = await fetch('api/health', { signal: c.signal, cache: 'no-store' });
    clearTimeout(timer);
    return r.ok && (await r.json()).ok === true;
  } catch { return false; }
}
timeIn.value = nowLocal();
renderHives();
source = hive() && hive().entries.length ? 'hive' : 'samples';
renderDay();
openDefault();
probe().then((on) => {
  server = on;
  root.dataset.server = on ? 'on' : 'off';
  $('[data-off]').hidden = on;
  $$('input, button, textarea', form).forEach((c) => { c.disabled = !on; });
  if (on) renderDay();   // the server's own count replaces the browser's
});
