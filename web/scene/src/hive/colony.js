// The bees on the combs. They live in the frame's own plane: u along it, v up it; heading 0 is up. The queen has her court about her; without her nobody rests.
import {
  CatmullRomCurve3,
  InstancedMesh,
  Matrix4,
  MeshStandardMaterial,
  SphereGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import { Swarm, TAU, clamp, ease, lerp, smooth } from '../kit.js';
import { CAPS, NEST, ROYAL } from './comb.js';

const M = new Matrix4(),
  N = new Matrix4(),
  R = new Matrix4(),
  R2 = new Matrix4(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3();

/** How far over the comb a bee may walk. */
const range = (z) => ({
  LIM: { u: z.combL / 2 - 0.008, lo: z.combZ - z.combH / 2 + 0.008, hi: z.combZ + z.combH / 2 - 0.008 },
});

/** The place of a bee that stands on side ``f`` of a comb whose surface is ``face`` from its middle. */
function stand(b, f, size, face) {
  A.set(0, Math.cos(b.a), f * Math.sin(b.a));
  B.set(f, 0, 0);
  C.crossVectors(A, B);
  return M.makeBasis(C, B, A.negate())
    .scale(S.setScalar(size))
    .setPosition(f * (face + (b.lift || 0)), b.v, b.u);
}

/** ``middle``: the frame they walk on, middle.js; ``REST``: where the queen likes to be; ``rnd``: the dice. */
export function colony({ kit, bee, middle, hasQueen, closeUp, touch, face, REST, rnd }) {
  const z = kit.size,
    { mid } = middle,
    many = new Swarm(kit.parts.worker_mid, bee, 240).addTo(mid),
    small = new Swarm(kit.parts.worker_far, bee, 240).addTo(mid),
    full = { worker: null, queen: null };
  const seat = () => {
    // somewhere on the back of the abdomen, in the bee's own millimetres
    const x = 1.1 * (rnd() - 0.5),
      back = 3 + rnd() * 2;
    return [x, 4.36 - 0.2 * (back - 3) - 0.3 * x * x, back];
  };
  // a mite is a flat, shiny, red-brown shield a millimetre and a half wide, on the back or between the plates of a bee
  const mites = new InstancedMesh(
    new SphereGeometry(1, 14, 10),
    new MeshStandardMaterial({ color: '#7a2410', roughness: 0.22 }),
    60,
  );
  mites.frustumCulled = false;
  mites.count = 0;
  mid.add(mites);
  const { LIM } = range(z),
    court = 9,
    walkers = [],
    // nobody walks over the microphone's frame; in the inspection the places to look at stay clear as well
    taken = (u, v) =>
      (Math.abs(u) < z.rec[1] + 0.005 && v > z.recZ - z.rec[2] - 0.005) ||
      (closeUp &&
        (Math.hypot(u - NEST.u, v - z.combZ - NEST.v) < 0.026 ||
          Math.hypot(u - CAPS.u, v - z.combZ - CAPS.v) < 0.024 ||
          (middle.look === 'lost' && ROYAL.some(([a, b]) => Math.hypot(u - a, v - z.combZ - b + 0.012) < 0.021))));
  const queen = { ...REST, a: 0.9, here: hasQueen ? 1 : 0, want: hasQueen, phase: 0, t: 0, lift: 0 };
  for (let i = 0; walkers.length < (touch ? 96 : 150) && i < 9000; i++) {
    const f = walkers.length % 5 < 3 ? 1 : -1,
      u = (rnd() * 2 - 1) * LIM.u,
      v = LIM.lo + rnd() * (LIM.hi - LIM.lo),
      e = Math.hypot(u / 0.17, (v - z.combZ + 0.02) / 0.09);
    if (taken(u, v) || rnd() > Math.exp(-e * e * 0.55) + 0.1) continue;
    if (walkers.every((b) => b.f !== f || Math.hypot(b.u - u, b.v - v) > 0.0088))
      walkers.push({
        f,
        u,
        v,
        rider: walkers.length % 3 === 1 ? seat() : null,
        a: rnd() * TAU,
        turn: 0,
        busy: rnd(),
        phase: rnd() * TAU,
        size: 0.00094 + rnd() * 0.00011,
        seat: -1,
        pace: 0,
      });
  }
  function clearOut() {
    for (const b of walkers)
      for (let k = 0; k < 40 && taken(b.u, b.v); k++) {
        b.u = (rnd() * 2 - 1) * LIM.u;
        b.v = LIM.lo + rnd() * (LIM.hi - LIM.lo);
      }
  }
  const toQueen = (b) => Math.hypot(b.u - queen.u, b.v - queen.v);
  walkers
    .filter((b) => b.f === 1)
    .sort((p, q) => toQueen(p) - toQueen(q))
    .slice(0, court)
    .forEach((b, i) => {
      b.seat = i;
    });
  let unrest = hasQueen ? 0 : 1, // how restless they are, and how restless they are to be
    wish = unrest;
  const turnTo = (b, goal, k) => {
    b.a += Math.atan2(Math.sin(goal - b.a), Math.cos(goal - b.a)) * k;
  };
  function step(dt) {
    queen.t += dt;
    queen.here = clamp(queen.here + (queen.want ? dt : -dt) / 1.1, 0, 1);
    unrest = lerp(unrest, wish, 1 - Math.exp(-dt / 1.8));
    if (queen.want) {
      // she wanders slowly round one spot of the brood
      const du = REST.u + 0.01 * Math.sin(queen.t * 0.1) - queen.u,
        dv = REST.v + 0.008 * Math.sin(queen.t * 0.13 + 1) - queen.v,
        k = Math.min(1, dt * 0.5);
      queen.u += du * k;
      queen.v += dv * k;
      queen.a += (0.9 + 0.35 * Math.sin(queen.t * 0.07) - queen.a) * Math.min(1, dt * 0.4);
      queen.phase += dt * (2 + 260 * Math.hypot(du, dv));
    }
    for (const b of walkers) {
      if (b.seat >= 0 && queen.want && queen.here > 0.55) {
        // her court: round her, heads towards her
        const t = (b.seat / court) * TAU + 0.2,
          r = (0.0132 + 0.0011 * (b.seat % 3)) * (1 + 0.3 * Math.abs(Math.cos(t - queen.a))),
          du = queen.u - Math.sin(queen.a) * 0.003 + Math.sin(t) * r - b.u,
          dv = queen.v - Math.cos(queen.a) * 0.003 + Math.cos(t) * r - b.v,
          d = Math.hypot(du, dv),
          go = Math.min(d * 2.2, 0.03);
        if (d > 1e-5) {
          b.u += (du / d) * go * dt;
          b.v += (dv / d) * go * dt;
        }
        turnTo(b, d > 0.006 ? Math.atan2(du, dv) : Math.atan2(queen.u - b.u, queen.v - b.v), Math.min(1, dt * 4));
        b.pace = lerp(b.pace, clamp(go / 0.018, 0, 1), Math.min(1, dt * 6));
        b.phase += dt * (3 + go * 900);
        continue;
      }
      const goes = b.busy < lerp(0.3, 0.94, unrest),
        speed = goes ? lerp(0.0065, 0.026, unrest) * (0.6 + 0.8 * b.busy) : 0;
      b.pace = lerp(b.pace, goes ? 1 : 0, Math.min(1, dt * 3));
      if (Math.random() < dt * lerp(0.1, 0.3, unrest)) b.busy = Math.random();
      b.turn += ((Math.random() - 0.5) * lerp(5, 13, unrest) - b.turn * 1.4) * dt;
      b.a += b.turn * dt * (goes ? 1 : 0.06);
      let pu = 0,
        pv = 0; // nobody walks through anybody
      for (const c of walkers) {
        if (c === b || c.f !== b.f) continue;
        const du = b.u - c.u,
          dv = b.v - c.v,
          d2 = du * du + dv * dv;
        if (d2 < 0.0000923) {
          const d = Math.sqrt(d2) + 1e-6,
            w = (0.0096 - d) / 0.0096;
          pu += (du / d) * w;
          pv += (dv / d) * w;
        }
      }
      if (b.f === 1 && queen.here > 0.2) {
        const du = b.u - queen.u,
          dv = b.v - queen.v,
          d = Math.hypot(du, dv);
        if (d < 0.024) {
          pu += (du / d) * 0.8;
          pv += (dv / d) * 0.8;
        }
      }
      const u = b.u + (Math.sin(b.a) * speed * b.pace + pu * 0.016) * dt,
        v = b.v + (Math.cos(b.a) * speed * b.pace + pv * 0.016) * dt;
      if (Math.abs(u) > LIM.u || v < LIM.lo || v > LIM.hi || taken(u, v))
        b.a += (2.2 + Math.random()) * Math.min(1, dt * 6);
      else {
        b.u = u;
        b.v = v;
      }
      b.phase += dt * (2 + speed * 1000);
    }
  }
  /** ``eye``: where the camera is, as the frame sees it; ``px``: how long a bee is on the picture at a distance; ``lean``: what a slow machine is spared. */
  function draw(eye, px, lean) {
    for (const s of [many, small, full.worker, full.queen]) s?.begin();
    const here = middle.look === 'empty' || middle.look === 'drawn' ? [] : walkers, // a box that its bees have left, a comb that is still to go in
      row = [];
    for (const b of here)
      if (b.f * eye.x > -0.002) row.push([Math.hypot(eye.x - b.f * face, eye.y - b.v, eye.z - b.u), b]);
    row.sort((p, q) => p[0] - q[0]);
    let ridden = 0;
    for (const [d, b] of row) {
      const m = stand(b, b.f, b.size, face),
        l = px(d);
      if (middle.look === 'mite' && b.rider && ridden < mites.instanceMatrix.count)
        mites.setMatrixAt(
          ridden++,
          N.copy(m).multiply(R.makeTranslation(...b.rider).multiply(R2.makeScale(0.82, 0.3, 0.58))),
        );
      if (l > 42 && !(lean > 2 && full.worker?.n >= court) && full.worker?.put(m, b.phase, b.pace)) continue;
      (l > 13 ? many : small).put(m, b.phase, b.pace);
    }
    if (queen.here > 0.01) {
      queen.lift = (1 - ease(queen.here)) * 0.1;
      const m = stand(queen, 1, 0.00104 * smooth(0, 0.35, queen.here), face);
      if (full.queen) full.queen.put(m, queen.phase, 0.35);
      else many.put(m.scale(S.set(1, 1, 1.35)), queen.phase, 0.35);
    }
    for (const s of [many, small, full.worker, full.queen]) s?.end();
    mites.count = ridden;
    mites.instanceMatrix.needsUpdate = true;
  }
  return {
    queen,
    step,
    draw,
    clearOut,
    /** How restless they are to be, 0 to 1; ``now``: they are so at once. */
    mood(x, now) {
      wish = x;
      if (now) unrest = x;
    },
    /** The bees with every hair, once they have been fetched. */
    bring(parts) {
      full.worker = new Swarm(parts.worker, bee, touch ? 14 : 30).addTo(mid);
      full.queen = new Swarm(parts.queen, bee, 1).addTo(mid);
    },
  };
}

/** A frame that has come out of a hive is covered with bees. ``r``: the dice. */
export function crowdOn({ kit, bee, frame, touch, face, r }) {
  const crowd = new Swarm(touch ? kit.parts.worker_far : kit.parts.worker_mid, bee, 92).addTo(frame),
    z = kit.size,
    { LIM } = range(z),
    sat = [];
  for (let i = 0; sat.length < 92 && i < 4000; i++) {
    const u = (r() * 2 - 1) * LIM.u,
      v = LIM.lo + r() * (LIM.hi - LIM.lo),
      f = sat.length % 4 ? 1 : -1;
    if (
      Math.hypot(u / 0.2, (v - z.combZ) / 0.09) > 0.5 + 0.7 * r() ||
      sat.some((b) => b.f === f && Math.hypot(b.u - u, b.v - v) < 0.0105)
    )
      continue;
    sat.push({ f, u, v, a: r() * TAU });
  }
  crowd.begin();
  for (const b of sat) crowd.put(stand(b, b.f, 0.00098, face), b.a, 0);
  crowd.end();
  return crowd.meshes;
}

/** The tongue of a poisoned bee hangs out: three millimetres, from under its jaws, in the bee's own millimetres. */
function tongue() {
  const way = [
      [0, 0.5, -3.1],
      [0, -0.2, -3.75],
      [0.05, -1.05, -4.2],
      [0.12, -1.9, -4.3],
    ].map((p) => new Vector3(...p)),
    [along, round] = [7, 6],
    g = new TubeGeometry(new CatmullRomCurve3(way), along, 0.2, round),
    at = g.attributes.position;
  for (let i = 0; i <= along; i++) {
    const middle = new Vector3();
    for (let k = 0; k < round; k++) middle.add(A.fromBufferAttribute(at, i * (round + 1) + k));
    middle.divideScalar(round);
    for (let k = 0; k <= round; k++) {
      const n = i * (round + 1) + k;
      A.fromBufferAttribute(at, n).lerp(middle, 0.62 * (i / along)); // thinner towards its end
      at.setXYZ(n, A.x, A.y, A.z);
    }
  }
  return g;
}

/** Poisoned bees fall on the board and on the ground before it, on their backs or on their sides. ``board``: how high the landing board lies. */
export function fallenBefore({ kit, bee, hive, board, r }) {
  const z = kit.size,
    fallen = new Swarm(kit.parts.worker_mid, bee, 170).addTo(hive);
  fallen.begin();
  for (let i = 0; i < 170; i++) {
    const there = i % 6 === 0,
      far_ = r() ** 0.75, // most of them right under the board
      turn = r() * TAU;
    M.makeRotationY(r() * TAU)
      .multiply(N.makeRotationZ(r() < 0.6 ? Math.PI + 0.5 * (r() - 0.5) : 1.35 * Math.sign(r() - 0.5)))
      .scale(S.setScalar(0.00098))
      .setPosition(
        there ? (r() - 0.5) * 0.3 : 0.02 + 0.26 * far_ * Math.cos(turn),
        there ? board + 0.0042 : 0.0042,
        there ? z.L / 2 + 0.012 + r() * 0.046 : 0.43 + 0.15 * far_ * Math.sin(turn),
      );
    fallen.put(M, r() * TAU, 0);
  }
  fallen.end();
  const out = new InstancedMesh(tongue(), new MeshStandardMaterial({ color: '#a2602a', roughness: 0.32 }), fallen.n);
  out.instanceMatrix = fallen.at;
  out.castShadow = true;
  out.frustumCulled = false;
  hive.add(out);
  return [...fallen.meshes, out];
}
