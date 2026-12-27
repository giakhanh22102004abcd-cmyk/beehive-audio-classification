// The scenes of the introduction film. film.py hands over every word and number (window.FILM), asks for one scene (?scene=…), and then, for
// each picture, calls frame(t) and lets the clock of the 3D go on. Nothing here knows what time it is by itself.
import * as S from './hive/still3d.js';
import { monitor } from './engine.js';
import { decode, picture } from './why.js';

const F = window.FILM,
  name = new URLSearchParams(location.search).get('scene'),
  { seconds, words } = F.scenes[name],
  $ = (s) => document.querySelector(s),
  scene = $('#scene'),
  flat = $('#flat'),
  say = $('#say'),
  STATE = { queenright: 'ok', watch: 'watch', alarm: 'alarm' },
  COLOUR = { ok: '#2fd98b', watch: '#ffb020', alarm: '#ff4a2b' },
  SIGN = { ok: '✓', watch: '…', alarm: '!' };
const clamp = (x) => Math.min(1, Math.max(0, x)),
  ease = (a, b, t) => {
    const x = clamp((t - a) / (b - a));
    return x * x * (3 - 2 * x);
  },
  /** A value that goes through some points: [when, value]. */
  way = (points, t) => {
    const i = points.findIndex((p) => p[0] > t);
    if (i === 0) return points[0][1];
    if (i < 0) return points.at(-1)[1];
    const [a, b] = [points[i - 1], points[i]];
    return a[1] + ((b[1] - a[1]) * (t - a[0])) / (b[0] - a[0]);
  };
let cues = [], // [second, what happens then], each once
  each = () => {}; // what moves in every picture

const SCENES = {
  /** Forty hives, and nobody knows which one. */
  async yard() {
    const x = await S.mountYard(scene, {
      hives: Array.from({ length: F.hives }, () => ({ state: 'none' })),
      el: 0.36,
      az: 0.62,
      fov: 24,
      bees: 9,
    });
    each = () => x.nudge(-0.0018);
    return x;
  },
  /** Where the recorder sits: the box outside, the microphone inside. */
  async place() {
    document.body.classList.add('left');
    const x = await S.mountHive(scene, {
      view: 'closed',
      state: 'ok',
      comb: 'ok',
      name: 'Tổ 6',
      safe: () => [930, 50, 1880, 1020],
    });
    cues = [
      [3.9, () => x.go('open')],
      [6.4, () => x.go('recorder')],
    ];
    return x;
  },
  /** The same hive in good health and after its queen was gone, one under the other. */
  async hear() {
    flat.innerHTML = F.sounds
      .map(
        (s, i) =>
          `<div class="strip" style="top:${56 + i * 322}px"><p>${s.title}<span class="mono">${s.when}</span></p><div><canvas width="1728" height="240"></canvas><i></i><u></u>${s.mark ? '<b hidden></b>' : ''}</div></div>`,
      )
      .join('');
    const strips = [...flat.querySelectorAll('.strip')];
    for (const [i, s] of F.sounds.entries()) {
      const x = await decode(await (await fetch(s.file)).arrayBuffer()),
        at = (sec) => Math.round(sec * x.rate);
      picture(strips[i].querySelector('canvas'), x.y.subarray(at(s.from), at(s.from + s.long) + 1024), x.rate);
      if (!s.mark) continue;
      const box = strips[i].querySelector('b'),
        [from, to, low, high] = s.mark;
      Object.assign(box.style, {
        left: `${((from - s.from) / s.long) * 100}%`,
        width: `${((to - from) / s.long) * 100}%`,
        top: `${(1 - high / 1200) * 100}%`,
        height: `${((high - low) / 1200) * 100}%`,
      });
    }
    each = (t) => {
      for (const [i, s] of F.sounds.entries()) {
        const k = clamp((t - s.at) / s.long),
          [cover, head, box] = ['i', 'u', 'b'].map((q) => strips[i].querySelector(`div > ${q}`));
        cover.style.left = `${k * 100}%`;
        head.style.left = `${k * 100}%`;
        head.style.opacity = k > 0 && k < 1 ? 1 : 0;
        if (box) box.hidden = t < s.at + s.mark[1] - s.from;
      }
    };
  },
  /** Two days of a real hive: its daily score, its lamp, and what the keeper's log says. */
  async lamp() {
    const x = await S.mountHive(scene, {
      view: 'closed',
      state: 'ok',
      comb: 'ok',
      name: 'Tổ S4',
      safe: () => [1330, 60, 1890, 760],
    });
    flat.innerHTML = '<canvas id="line" width="1200" height="620"></canvas>';
    const run = monitor(F.day.entries, F.rules).series.filter((s) => s.recordings >= F.rules.monitor_min_recordings),
      ms = (iso) => Date.parse(`${iso}Z`),
      [from, to] = F.day.span.map(ms),
      clock = F.day.way.map(([sec, iso]) => [sec, ms(iso)]),
      g = $('#line').getContext('2d'),
      [L, R, T, B] = [8, 1040, 96, 560],
      [low, high] = [-0.12, 0.42],
      X = (t) => L + ((t - from) / (to - from)) * (R - L),
      Y = (v) => B - ((v - low) / (high - low)) * (B - T),
      font = (px, w = 400) => (g.font = `${w} ${px}px Epilogue`);
    let lamp = '';
    each = (t) => {
      const now = way(clock, t),
        seen = run.filter((s) => ms(s.t) <= now),
        last = seen.at(-1),
        state = STATE[last?.level] || 'ok';
      if (state !== lamp) x.lamp((lamp = state));
      g.clearRect(0, 0, 1200, 620);
      g.fillStyle = '#141210'; // no bee flies through the figures
      g.fillRect(L, T, R - L, B - T);
      const { monitor_watch: w, monitor_threshold: a } = F.rules;
      for (const [v0, v1, c, text] of [
        [low, w, COLOUR.ok, 'đèn xanh'],
        [w, a, COLOUR.watch, 'đèn vàng'],
        [a, high, COLOUR.alarm, 'đèn đỏ'],
      ]) {
        g.globalAlpha = 0.17;
        g.fillStyle = c;
        g.fillRect(L, Y(v1) + 2, R - L, Y(v0) - Y(v1) - 4);
        g.globalAlpha = 1;
        font(27, 600);
        g.fillText(text, R + 14, (Y(v0) + Y(v1)) / 2 + 9);
      }
      g.fillStyle = '#9d968c';
      for (let h = from; h <= to; h += 6 * 3600e3) {
        const d = new Date(h),
          hour = d.getUTCHours();
        font(25);
        g.textAlign = h === from ? 'left' : 'center';
        g.fillText(hour ? `${hour} giờ` : `${d.getUTCDate()}/${d.getUTCMonth() + 1}`, X(h), B + 40);
      }
      g.textAlign = 'left';
      const out = ms(F.day.out);
      if (now >= out) {
        g.strokeStyle = '#fff';
        g.lineWidth = 3;
        g.setLineDash([9, 9]);
        g.beginPath();
        g.moveTo(X(out), T - 34);
        g.lineTo(X(out), B);
        g.stroke();
        g.setLineDash([]);
        g.fillStyle = '#fff';
        font(30, 600);
        g.fillText('bắt chúa ra', X(out) + 14, T - 12);
      }
      const before = seen.filter((s) => ms(s.t) >= from);
      g.strokeStyle = '#fff';
      g.lineWidth = 6;
      g.lineJoin = g.lineCap = 'round';
      g.beginPath();
      for (const [i, s] of before.entries()) g[i ? 'lineTo' : 'moveTo'](X(ms(s.t)), Y(s.day));
      const next = run[run.indexOf(last) + 1],
        k = next ? clamp((now - ms(last.t)) / (ms(next.t) - ms(last.t))) : 0,
        head = [X(Math.min(now, next ? ms(next.t) : now)), Y(last.day + (next ? (next.day - last.day) * k : 0))];
      g.lineTo(...head);
      g.stroke();
      g.fillStyle = COLOUR[state];
      g.shadowColor = COLOUR[state];
      g.shadowBlur = 34;
      g.beginPath();
      g.arc(...head, 17, 0, 7);
      g.fill();
      g.shadowBlur = 0;
      g.fillStyle = '#1a0d08';
      font(24, 700);
      g.textAlign = 'center';
      g.fillText(SIGN[state], head[0], head[1] + 8);
      g.textAlign = 'left';
    };
    return x;
  },
  /** The message, and the four things it says. */
  async phone() {
    document.body.classList.add('left');
    const [title, why, what] = F.message;
    flat.innerHTML = `<div class="phone"><div class="phone__in"><img src="hive/lock.webp" alt=""><h2>06:30</h2><p>${F.date}</p><div class="card"><span class="lamp">!</span><div><p>${title}</p><p>${why}</p><p>${what}</p></div></div></div></div>`;
    const card = $('.card');
    each = (t) => {
      const k = ease(F.ring, F.ring + 0.45, t);
      card.style.opacity = k;
      card.style.transform = `translateY(${(1 - k) * -70}px) scale(${0.94 + 0.06 * k})`;
      for (const [i, li] of [...say.querySelectorAll('li')].entries())
        li.style.opacity = ease(F.ring + 0.7 + i * 0.6, F.ring + 1 + i * 0.6, t);
    };
  },
  /** The hive is opened, movement by movement, until the comb shows what the sound meant. */
  async open() {
    const x = await S.mountHive(scene, {
      near: true,
      view: 'ready',
      state: 'alarm',
      comb: 'lost',
      queen: false,
      name: 'Tổ 6',
      safe: () => [60, 30, 1860, 830],
    });
    cues = F.moves.map(([sec, view]) => [sec, () => x.go(view)]);
    return x;
  },
  /** The sheet of what to do, as the page gives it. */
  async sheet() {
    document.body.classList.add('left');
    flat.innerHTML = '<div class="sheet"><img src="film-sheet.png" alt=""></div>';
    const img = $('.sheet img');
    await img.decode();
    const way0 = img.getBoundingClientRect().height - 1080;
    each = (t) => {
      img.style.transform = `translateY(${120 - ease(0.6, seconds, t) * Math.max(0, way0 + 240)}px)`;
    };
  },
  /** How often it was right, and where it was not. */
  async truth() {
    flat.innerHTML = `<div class="hundreds">${F.hundreds
      .map(
        (h) =>
          `<div style="--c:${h.colour}"><h2>${h.title}</h2><p>${h.note}</p><div class="hundreds__row"><strong></strong><div class="dots">${'<i></i>'.repeat(100)}</div></div></div>`,
      )
      .join('')}</div><p class="rule">${F.rule}</p>`;
    const boxes = [...flat.querySelectorAll('.hundreds > div')];
    each = (t) => {
      for (const [i, h] of F.hundreds.entries()) {
        const k = Math.round(h.n * ease(h.at, h.at + 1.5, t));
        boxes[i].style.opacity = ease(h.at - 0.4, h.at, t);
        boxes[i].querySelector('strong').textContent = k;
        for (const [j, dot] of [...boxes[i].querySelectorAll('.dots i')].entries())
          dot.toggleAttribute('data-on', j < k);
      }
    };
  },
  async end() {
    document.body.classList.add('left');
    const x = await S.mountHive(scene, {
      view: 'open',
      state: 'ok',
      comb: 'ok',
      name: 'Tổ 6',
      safe: () => [1130, 40, 1890, 1040],
    });
    flat.innerHTML = `<div class="end">${F.end}</div>`;
    return x;
  },
};

let shown = null;
/** Everything as it is at this second of the scene. */
window.frame = (t) => {
  while (cues.length && t >= cues[0][0]) cues.shift()[1]();
  const now = words.find(([from, to]) => t >= from && t < to);
  if (now !== shown) {
    shown = now;
    say.innerHTML = now ? now[2] : '';
  }
  if (now) {
    const come = ease(now[0], now[0] + 0.4, t);
    say.style.opacity = come * (1 - ease(now[1] - 0.28, now[1], t));
    say.style.transform = `translateY(${(1 - come) * 16}px)`;
  }
  each(t);
  $('#veil').style.opacity = Math.max(1 - ease(0, 0.36, t), ease(seconds - 0.36, seconds - 0.02, t));
};
const stage = await SCENES[name]();
$('#shade').hidden = !scene.children.length;
await stage?.ready;
await document.fonts.ready;
window.stage = stage;
window.frame(0);
window.up = true;
