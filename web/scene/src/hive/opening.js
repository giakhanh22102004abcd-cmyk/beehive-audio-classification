// Opening a hive the way a keeper does it: what moves, in which order, by which way, and what the tools do meanwhile.
// The order is that of the beekeeping guides named in reports/chung_cat/tai_lieu.md: smoke, lid upside down on the ground, inner cover corner by corner,
// one frame out first to make room, then the middle frame straight up; held over the open box, tilted to the sun, turned round its upright top bar;
// and everything back the same way. The sizes are those of the hive in hive.json.
import { Euler, Quaternion, Vector3 } from 'three';
import { arrow, mountTools, ray } from './tools.js';
import { clamp, ease, smooth } from '../kit.js';

/** What can move, in the order it is opened. Closing goes the other way round. */
export const ORDER = ['lid', 'inner', 'first', 'gap', 'up', 'show', 'tilt', 'flip'];
/** The eight movements the page explains, one after the other. */
export const MOVES = ['ready', 'smoke', 'lid', 'first', 'lift', 'sun', 'flip', 'back'];
export const TILT = 0.62; // how far the frame leans back for the sun to reach the floor of its cells

const pose = (...open) => Object.fromEntries(ORDER.map((k) => [k, open.includes(k) ? 1 : 0])),
  OUT = ['lid', 'inner', 'first', 'gap', 'up', 'show'],
  POSES = {
    ready: pose(),
    smoke: pose(),
    lid: pose('lid', 'inner'),
    first: pose('lid', 'inner', 'first', 'gap'),
    lift: pose('lid', 'inner', 'first', 'gap', 'up'),
    sun: pose(...OUT, 'tilt'),
    eggs: pose(...OUT, 'tilt'),
    flip: pose(...OUT, 'flip'),
    back: pose(),
    closed: pose(),
    door: pose(),
    porch: pose(),
  },
  // where nothing moves (a reader who asked for stillness, a printed picture), each movement is caught half way
  HALF = {
    lid: { ...pose('lid'), inner: 0.36 },
    first: { ...pose('lid', 'inner'), first: 0.42 },
    lift: { ...POSES.lift, up: 0.7 },
    flip: { ...POSES.flip, flip: 0.42 },
    back: pose('lid', 'inner'),
  },
  LAST = { lid: 1.7, inner: 1.6, first: 2.1, gap: 0.8, up: 1.5, show: 1.1, tilt: 1.1, flip: 3 }, // seconds a movement takes
  // before some parts move, a tool has work to do; [seconds, what the tools do]
  FIRST = {
    open: { inner: [1.7, 'pry'], first: [1.5, 'loosen'], up: [1.4, 'loosen2'] },
    shut: { inner: [2.2, 'calm'] },
  };
export const poseOf = (view) => POSES[view] || pose(...OUT);

/** A way through some places, each reached at its own time: [when, [x, y, z], [turn round x, y, z]]. */
function track(keys) {
  const k = keys.map(([t, at, turn = [0, 0, 0]]) => ({
      t,
      at: new Vector3(...at),
      q: new Quaternion().setFromEuler(new Euler(...turn, 'YXZ')),
    })),
    slope = k.map((p, i) => {
      const a = k[Math.max(0, i - 1)],
        b = k[Math.min(k.length - 1, i + 1)];
      return i === 0 || i === k.length - 1
        ? new Vector3()
        : b.at
            .clone()
            .sub(a.at)
            .divideScalar(b.t - a.t);
    });
  return (t, at, q) => {
    let i = 0;
    while (i < k.length - 2 && t > k[i + 1].t) i++;
    const a = k[i],
      b = k[i + 1],
      w = b.t - a.t,
      f = clamp((t - a.t) / w, 0, 1),
      f2 = f * f,
      f3 = f2 * f;
    at.set(0, 0, 0)
      .addScaledVector(a.at, 2 * f3 - 3 * f2 + 1)
      .addScaledVector(slope[i], (f3 - 2 * f2 + f) * w)
      .addScaledVector(b.at, 3 * f2 - 2 * f3)
      .addScaledVector(slope[i + 1], (f3 - f2) * w);
    q.slerpQuaternions(a.q, b.q, 3 * f2 - 2 * f3);
  };
}

/**
 * ``parts``: cover and inner (groups that sit at rest where they were built), first (the frame that leaves first), middle(q) which places the middle frame.
 * ``at(pose, x, y, u)`` gives a place on the middle frame as it is held in that pose.
 */
export function mountOpening({ kit, slotX, firstX, sunFrom, at, parts, nest }) {
  const z = kit.size;
  const cur = pose(),
    want = pose(),
    waited = {},
    Q = new Quaternion(),
    P = new Vector3(),
    V = new Vector3(),
    // the heavy parts turn about their own middles, not about the middle of the hive
    lidAt = new Vector3(0, 0.439, 0),
    innerAt = new Vector3(0, 0.4475, 0),
    lidWay = track([
      [0, [0, lidAt.y, 0]],
      [0.28, [0, lidAt.y + 0.17, -0.02], [-0.1, 0, 0]],
      [0.66, [0.03, 0.56, -0.56], [-1.7, 0.12, 0]],
      [1, [0.05, 0.034, -0.74], [-Math.PI, 0.3, 0]],
    ]),
    innerWay = track([
      [0, [0, innerAt.y, 0]],
      [0.2, [0, innerAt.y + 0.05, 0], [0.05, 0, 0.09]],
      [0.42, [0, innerAt.y + 0.23, -0.1], [-0.75, 0, 0]], // its underside is looked at: the queen may sit there
      [0.75, [0.05, 0.42, -0.6], [-0.35, 0.5, 0]],
      [1, [0.06, 0.077, -0.735], [0, 0.95, 0]],
    ]),
    lean = 0.17,
    firstWay = track([
      [0, [firstX, z.hang, 0]],
      [0.42, [firstX, z.hang + 0.27, 0]],
      [0.7, [0.37, 0.6, 0.05], [-0.8, 0, 0]],
      [1, [0.3 - 0.241 * Math.sin(lean) + 0.03, 0.241 * Math.cos(lean) + 0.003, 0.0], [-Math.PI / 2, 0, lean]],
    ]);
  const end = z.L / 2 - 0.028,
    top = z.topZ,
    ground = {
      bar: { at: [0.42, 0.003, 0.16], turn: [0, 0.75, 0] },
      smoker: { at: [0.5, 0, 0.34], turn: [0, -1.05, 0], puff: 0.3 },
    },
    tools = mountTools(
      {
        ready: {
          ...ground,
          bar: { at: [0.3, 0.003, 0.52], turn: [0, 0.95, 0] },
          hat: { at: [0.64, 0, -0.06], turn: [0, 0.5, 0] },
          brush: { at: [0.62, 0.011, 0.17], turn: [0, 0.95, Math.PI / 2] },
        },
        smoke: { ...ground, smoker: { at: [0.4, 0.07, 0.47], to: [0.04, -0.33, 0.32], puff: 1 } },
        lid: ground,
        pry: {
          ...ground,
          bar: {
            at: [z.W / 2 - 0.02, top + 0.034, z.L / 2 + 0.108],
            to: [z.W / 2 - 0.036, top + 0.002, z.L / 2 - 0.01],
            rock: 1,
          },
        },
        loosen: {
          ...ground,
          bar: { at: [firstX + 0.05, top + 0.075, end + 0.1], to: [firstX + 0.013, top - 0.006, end - 0.012], rock: 1 },
        },
        loosen2: {
          ...ground,
          bar: { at: [slotX + 0.055, top + 0.075, end + 0.1], to: [slotX + 0.013, top - 0.006, end - 0.012], rock: 1 },
        },
        first: ground,
        lift: ground,
        sun: ground,
        flip: ground,
        calm: { ...ground, smoker: { at: [0.5, 0.372, 0.17], to: [0, -0.23, 0.05], puff: 1 } },
        back: ground,
        none: {},
      },
      kit,
    ),
    k = z.combZ,
    held = (p, x, y, u) => at({ ...POSES.sun, tilt: 0, ...p }, x, y, u).toArray(),
    signs = {
      lid: arrow([
        [0, 0.6, 0.02],
        [0, 0.78, -0.22],
        [0.02, 0.66, -0.56],
        [0.05, 0.26, -0.75],
      ]),
      pry: arrow(
        [
          [z.W / 2 + 0.012, top + 0.045, end],
          [z.W / 2 + 0.012, top + 0.1, end],
          [z.W / 2 + 0.012, top + 0.15, end],
        ],
        0.0042,
      ),
      first: arrow([
        [firstX, 0.5, 0],
        [firstX + 0.01, 0.82, 0],
        [0.32, 0.84, 0.04],
        [0.43, 0.6, 0.1],
      ]),
      liftA: arrow([
        [slotX, 0.47, end + 0.07],
        [slotX, 0.56, end + 0.07],
        [slotX, 0.65, end + 0.07],
      ]),
      liftB: arrow([
        [slotX, 0.47, -end - 0.07],
        [slotX, 0.56, -end - 0.07],
        [slotX, 0.65, -end - 0.07],
      ]),
      tilt: arrow(
        [
          held({}, 0.05, k - 0.125, 0.16),
          held({}, 0.1, k - 0.1, 0.16),
          held({}, 0.13, k - 0.045, 0.16),
          held({}, 0.135, k + 0.02, 0.16),
        ],
        0.0042,
      ),
      flip: arrow(
        Array.from({ length: 9 }, (_, i) => {
          const a = -0.5 + (i / 8) * 4.4,
            c = at({ ...POSES.sun, tilt: 0, flip: 0.5 }, 0, k, 0);
          return [c.x + 0.15 * Math.sin(a), c.y + 0.275, c.z + 0.15 * Math.cos(a)];
        }),
        0.0046,
      ),
      down: arrow([
        [slotX, 0.86, 0],
        [slotX, 0.72, 0],
        [slotX, 0.56, 0],
      ]),
    },
    egg = at(POSES.eggs, z.combT / 2, k + nest.v, nest.u),
    beam = ray(egg.clone().addScaledVector(V.copy(sunFrom).normalize(), 1.1).toArray(), egg.toArray(), 0.034, 0.11);
  let view = 'ready',
    hurry = 1,
    doing = '',
    busy = false;

  /** What a far jump would take at the pace of a keeper; it is then played faster, but in the right order. */
  const length = (goal) =>
    ORDER.reduce((s, n) => {
      const d = Math.abs(goal[n] - cur[n]),
        w = FIRST[goal[n] > cur[n] ? 'open' : 'shut'][n];
      return s + d * LAST[n] * 0.92 + (d === 1 && w ? w[0] : 0);
    }, 0);
  function set() {
    lidWay(ease(cur.lid), P, Q);
    parts.cover.quaternion.copy(Q);
    parts.cover.position.copy(P).sub(V.copy(lidAt).applyQuaternion(Q));
    innerWay(ease(cur.inner), P, Q);
    parts.inner.quaternion.copy(Q);
    parts.inner.position.copy(P).sub(V.copy(innerAt).applyQuaternion(Q));
    firstWay(ease(cur.first), parts.first.position, parts.first.quaternion);
    parts.slide(ease(cur.gap));
    parts.middle({ up: ease(cur.up), show: ease(cur.show), tilt: ease(cur.tilt), flip: cur.flip });
  }
  return {
    cur,
    things: [tools.group, ...Object.values(signs), beam],
    get doing() {
      return doing;
    },
    get busy() {
      return busy;
    },
    /** How long the way to a view takes, for the camera to arrive with the frame and not before it. */
    lasts: (next) => (MOVES.includes(next) ? 0 : Math.min(3, length(poseOf(next)))),
    go(next, quick, still) {
      view = next;
      for (const n of ORDER) waited[n] = 0;
      Object.assign(want, still && HALF[next] ? HALF[next] : poseOf(next));
      const all = length(want);
      hurry = Math.max(1, MOVES.includes(next) ? all / 9 : all / 2.4);
      if (quick || still) Object.assign(cur, want);
      tools.to(
        still
          ? { lid: 'pry', back: 'calm' }[next] || (MOVES.includes(next) ? next : 'none')
          : MOVES.includes(next)
            ? next
            : 'none',
        quick || still,
      );
    },
    /** The same movement once more, from where the one before it ended. */
    again() {
      const i = MOVES.indexOf(view);
      if (i < 1) return;
      Object.assign(cur, poseOf(view === 'back' ? 'sun' : MOVES[i - 1]));
      this.go(view, false, false);
    },
    run(dt, now, still) {
      let act = '',
        tool = '';
      busy = false;
      if (!still)
        ORDER.forEach((n, i) => {
          const d = want[n] - cur[n];
          if (!d) return;
          busy = true;
          const free =
            d > 0
              ? ORDER.slice(0, i).every((m) => cur[m] >= want[m] - 0.12)
              : ORDER.slice(i + 1).every((m) => cur[m] <= want[m] + 0.12);
          if (!free) return;
          const w = FIRST[d > 0 ? 'open' : 'shut'][n];
          if (w && MOVES.includes(view) && cur[n] === (d > 0 ? 0 : 1) && waited[n] < w[0]) {
            waited[n] += dt * hurry;
            tool = act = w[1];
            return;
          }
          act ||= d > 0 ? n : `${n}-`;
          cur[n] = clamp(cur[n] + (Math.sign(d) * dt * hurry) / LAST[n], 0, 1);
          if (Math.abs(want[n] - cur[n]) < 1e-6) cur[n] = want[n];
        });
      doing = act;
      set();
      if (!still && MOVES.includes(view)) tools.to(tool || view, false);
      tools.run(dt, now, still);
      const show = still
        ? { lid: ['pry'], first: ['first'], lift: ['liftA', 'liftB'], sun: ['tilt'], flip: ['flip'] }[view] || []
        : MOVES.includes(view)
          ? {
              lid: ['lid'],
              pry: ['pry'],
              first: ['first'],
              up: ['liftA', 'liftB'],
              loosen2: [],
              tilt: ['tilt'],
              flip: ['flip'],
              'up-': ['down'],
              'gap-': ['down'],
            }[act] || []
          : [];
      for (const [n, a] of Object.entries(signs)) a.userData.run(dt, show.includes(n), still);
      beam.userData.run(dt, view === 'sun' && cur.tilt > 0.6, still, now);
    },
  };
}

/** How the frame turns in the hand, 0 to 1: top bar upright, round it like a page, and level again. Each a part of the way. */
export const turning = (t) => [smooth(0, 0.34, t), smooth(0.28, 0.74, t), smooth(0.68, 1, t)];
