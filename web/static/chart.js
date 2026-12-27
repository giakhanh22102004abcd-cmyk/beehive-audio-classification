// Nghe Tổ, the charts of the technical part. One renderer: stacked panels on one time axis, a y axis each. Text is drawn in the text colour,
// lines in the two series colours, status colours only for the two lines and the level strip.

export function start({ $, esc, num, dayMonth, clock }) {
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
      if (p.title)
        g += `<text class="hv-pt" x="${W - RIGHT}" y="${f(y + 13)}" text-anchor="end">${esc(p.title)}</text>`;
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
  return { mount, drawChart, legend, meter };
}
