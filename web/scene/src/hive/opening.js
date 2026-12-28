// Opening a hive the way a keeper does it: what moves, in which order, by which way, and what the tools do meanwhile.
// The order is that of the beekeeping guides named in reports/chung_cat/tai_lieu.md: smoke, lid upside down on the ground, inner cover corner by corner,
// one frame out first to make room, then the middle frame straight up; held over the open box, tilted to the sun, turned round its upright top bar;
// and everything back the same way. The sizes are those of the hive in hive.json. The keeper stands beside the hive, on the side of +x (holds.js).
import { Euler, Quaternion, Vector3 } from 'three';
import { holds } from './holds.js';
import { arrow, mountTools, ray } from './tools.js';
import { clamp, ease, smooth } from '../kit.js';

/** What can move, in the order it is opened. Closing goes the other way round. */
export const ORDER = ['lid', 'inner', 'first', 'gap', 'up', 'show', 'tilt', 'flip'];
/** The eight movements the page explains, one after the other. */
export const MOVES = ['ready', 'smoke', 'lid', 'first', 'lift', 'sun', 'flip', 'back'];
/** The last three of the five on the day the microphone is put in: only pictures are taken of them (stills.py); the first two are in bench.js. */
export const FIT = ['put', 'notch', 'box'];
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
    put: pose('lid', 'inner', 'first', 'gap', 'up'),
    notch: pose('lid', 'inner'),
    box: pose(),
    closed: pose(),
    door: pose(),
    porch: pose(),
  },
  // where nothing moves (a reader who asked for stillness, a printed picture), each movement is caught half way
  HALF = {
    lid: { ...pose('lid'), inner: 0.48 },
    first: { ...pose('lid', 'inner'), first: 0.42 },
    lift: { ...POSES.lift, up: 0.7 },
    flip: { ...POSES.flip, flip: 0.42 },
    back: pose('lid', 'inner'),
    put: { ...pose('lid', 'inner', 'first', 'gap'), up: 0.62 },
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
 * ``parts``: cover and inner (groups that sit at rest where they were built), first (the frame that leaves first); ``middle``: middle.js, whose
 * ``inHand(pose, x, y, u)`` gives a place on the middle frame as it is held in that pose; ``neighbour()``: where the frame beside it hangs.
 */
export function mountOpening({ kit, slotX, firstX, sunFrom, parts, middle, neighbour, cord, nest }) {
  const z = kit.size,
    at = middle.inHand;
  const cur = pose(),
    want = pose(),
    waited = {},
    Q = new Quaternion(),
    P = new Vector3(),
    V = new Vector3(),
    // the heavy parts turn about their own middles, not about the middle of the hive
    lidAt = new Vector3(0, 0.439, 0),
    innerAt = new Vector3(0, 0.4475, 0),
    // both are held at the two short ends by a keeper who steps aside with them, and turned between the hands with the near edge up and away
    lidWay = track([
      [0, [0, lidAt.y, 0]],
      [0.24, [0, lidAt.y + 0.16, -0.02], [0, 0, 0.04]],
      [0.5, [0.02, 0.62, -0.57], [0, 0.05, 0.6]],
      [0.76, [0.04, 0.36, -0.73], [0, 0.2, 2.3]],
      [1, [0.05, 0.034, -0.74], [0, 0.3, Math.PI]],
    ]),
    innerWay = track([
      [0, [0, innerAt.y, 0]],
      [0.2, [0.01, innerAt.y + 0.06, 0], [-0.03, 0, 0.07]],
      [0.45, [0.02, innerAt.y + 0.25, -0.06], [0, 0, 0.95]], // its underside is looked at: the queen may sit there
      [0.72, [0.05, 0.56, -0.68], [0, 0.3, 0.35]],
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
    between = (x) => ({ at: [x + 0.05, top + 0.09, end - 0.03], to: [x, top - 0.02, end - 0.03], rock: 1 }),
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
        // its blade goes down between two top bars, and the fist above it is turned
        loosen: { ...ground, bar: between(firstX + z.gap / 2) },
        loosen2: { ...ground, bar: between(slotX + z.gap / 2) },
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
            c = at({ ...POSES.sun, tilt: 0, flip: 0.5 }, 0, 0, 0);
          return [c.x + 0.15 * Math.sin(a), c.y + 0.275, c.z + 0.15 * Math.cos(a)];
        }),
        0.0046,
      ),
    },
    // these two go up and down with the middle frame, above its top bar where they cover nothing
    own = {
      up: arrow([
        [0, 0.045, 0],
        [0, 0.105, 0],
        [0, 0.165, 0],
      ]),
      down: arrow([
        [0, 0.185, 0],
        [0, 0.125, 0],
        [0, 0.065, 0],
      ]),
    },
    egg = at(POSES.eggs, z.combT / 2, k + nest.v, nest.u),
    beam = ray(egg.clone().addScaledVector(V.copy(sunFrom).normalize(), 1.1).toArray(), egg.toArray(), 0.034, 0.11);
  middle.mid.add(...Object.values(own));
  const hold = holds({ kit, parts, middle, neighbour, tools, cord, cur }),
    // what the hands are at while a part moves or a tool is at work; a frame that is out stays in them
    HANDS = {
      lid: hold.lid,
      inner: hold.inner,
      first: hold.first,
      gap: hold.gap,
      pry: hold.tool,
      loosen: hold.tool,
      loosen2: hold.tool,
      smoke: hold.smoker,
      calm: hold.smoker,
      put: hold.mid,
      notch: hold.notch,
      box: hold.loop,
    },
    FREE = {};
  let view = 'ready',
    hurry = 1,
    doing = '',
    busy = false,
    hands = null, // hands.js, once its file is there
    inHand = FREE, // what they were asked to hold, and whether they do
    held_ = false;
  const handsAt = (act, still) => {
    if (FIT.includes(view)) return HANDS[view];
    if (!MOVES.includes(view)) return cur.up > 0.6 ? hold.mid : FREE;
    if (/^(up|show|tilt|flip)/.test(act) || (cur.up > 0 && !act)) return hold.mid;
    if (still) return HANDS[{ lid: 'inner', back: 'calm' }[view] || view] || FREE;
    return HANDS[act.replace('-', '')] || (act ? FREE : HANDS[view === 'smoke' ? view : '']) || FREE;
  };

  /** What a far jump would take at the pace of a keeper; it is then played faster, but in the right order. */
  const length = (goal) =>
    ORDER.reduce((s, n) => {
      const d = Math.abs(goal[n] - cur[n]),
        w = FIRST[goal[n] > cur[n] ? 'open' : 'shut'][n];
      return s + d * LAST[n] * 0.92 + (d === 1 && w ? w[0] : 0) + (hands && d && HANDS[n] ? 0.6 : 0);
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
    middle.hold({ up: ease(cur.up), show: ease(cur.show), tilt: ease(cur.tilt), flip: cur.flip });
  }
  return {
    cur,
    things: [tools.group, ...Object.values(signs), beam],
    /** The two hands come when their file is there; until then the parts move by themselves. */
    bring(two) {
      hands = two;
    },
    get doing() {
      return doing;
    },
    get busy() {
      return busy;
    },
    /** Which hands are at work, for whoever wants to know: ['left'], both, or none. */
    get hands() {
      return hands ? Object.keys(inHand).sort() : [];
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
        still ? { back: 'calm' }[next] || (MOVES.includes(next) ? next : 'none') : MOVES.includes(next) ? next : 'none',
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
      const moves = MOVES.includes(view);
      if (!still)
        // what is opened first comes first, what is closed first too
        for (const n of [
          ...ORDER.filter((n) => want[n] > cur[n]),
          ...ORDER.filter((n) => want[n] < cur[n]).reverse(),
        ]) {
          const d = want[n] - cur[n],
            i = ORDER.indexOf(n);
          busy = true;
          const free =
            d > 0
              ? ORDER.slice(0, i).every((m) => cur[m] >= want[m] - 0.12)
              : ORDER.slice(i + 1).every((m) => cur[m] <= want[m] + 0.12);
          if (!free) continue;
          const w = FIRST[d > 0 ? 'open' : 'shut'][n];
          if (w && moves && cur[n] === (d > 0 ? 0 : 1) && waited[n] < w[0]) {
            if (act) continue; // the hands are still busy with the part before
            waited[n] += dt * hurry;
            tool = act = w[1];
            continue;
          }
          const name = d > 0 ? n : `${n}-`;
          if (hands && moves && (act ? handsAt(name) !== handsAt(act) : inHand !== handsAt(name) || !held_)) {
            act ||= name; // nothing moves by itself: first the hands take hold of it
            continue;
          }
          act ||= name;
          cur[n] = clamp(cur[n] + (Math.sign(d) * dt * hurry) / LAST[n], 0, 1);
          if (Math.abs(want[n] - cur[n]) < 1e-6) cur[n] = want[n];
        }
      doing = act;
      set();
      if (!still && moves) tools.to(tool || view, false);
      tools.run(dt, now, still);
      if (hands) {
        inHand = handsAt(act, still);
        held_ = hands.run(dt * hurry, inHand, still);
      }
      const show = still
        ? { first: ['first'], lift: ['up'], sun: ['tilt'], flip: ['flip'], put: ['down'] }[view] || []
        : MOVES.includes(view)
          ? {
              lid: ['lid'],
              pry: ['pry'],
              first: ['first'],
              up: ['up'],
              tilt: ['tilt'],
              flip: ['flip'],
              'up-': ['down'],
            }[act] || []
          : [];
      for (const [n, a] of Object.entries({ ...signs, ...own })) a.userData.run(dt, show.includes(n), still);
      beam.userData.run(dt, view === 'sun' && cur.tilt > 0.6, still, now);
    },
  };
}

/** How the frame turns in the hand, 0 to 1: top bar upright, round it like a page, and level again. Each a part of the way. */
export const turning = (t) => [smooth(0, 0.34, t), smooth(0.28, 0.74, t), smooth(0.68, 1, t)];
