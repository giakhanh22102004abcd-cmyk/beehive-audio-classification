// The bees that sit on the top bars and on the landing board, and those that fly out and come home.
import {
  BufferGeometry,
  DoubleSide,
  Float32BufferAttribute,
  InstancedMesh,
  Matrix4,
  MeshBasicMaterial,
  Vector3,
} from 'three';
import { GLOW, Swarm, TAU, smooth } from '../kit.js';

const M = new Matrix4(),
  N = new Matrix4(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3();

/** ``slots``: the places of the box that hold a frame; ``aside``: how far the frame in a place has been moved over; ``board``: how high the landing board lies. */
export function porch({ kit, bee, hive, slots, aside, board, touch, rnd }) {
  const z = kit.size;
  const idle = [],
    fliers = [],
    doorAt = new Vector3(0, board + 0.004, z.L / 2 + 0.02),
    about = new Swarm(kit.parts.worker_mid, bee, 60).addTo(hive),
    air = new Swarm(kit.parts.flyer, bee, 24).addTo(hive);
  let door = null; // those on the board with every hair
  for (let i = 0; i < 34; i++)
    idle.push({
      bar: true,
      slot: -1,
      x: (slots[Math.floor(rnd() * slots.length)] - 4.5) * z.gap + (rnd() - 0.5) * 0.014,
      z: (rnd() - 0.5) * 0.4,
      a: rnd() * TAU,
      phase: rnd() * TAU,
      busy: rnd(),
    });
  for (let i = 0; i < 17; i++)
    idle.push({
      bar: false,
      x: (rnd() - 0.5) * 0.17,
      z: z.L / 2 + 0.006 + rnd() * 0.052,
      a: (rnd() < 0.5 ? 0 : Math.PI) + (rnd() - 0.5) * 1.3,
      phase: rnd() * TAU,
      busy: rnd(),
    });
  for (let i = 0; i < (touch ? 9 : 16); i++)
    fliers.push({
      t: rnd(),
      speed: 0.1 + rnd() * 0.07,
      side: (rnd() - 0.5) * 1.5,
      high: 0.1 + rnd() * 0.55,
      far: 0.75 + rnd() * 0.7,
      w: rnd() * TAU,
      size: 0.001 + rnd() * 0.0001,
    });
  for (const b of idle) if (b.bar) b.slot = Math.round(b.x / z.gap + 4.5);
  const beat = wingBeat(fliers.length);
  hive.add(beat);
  const flight = (b, t, to) => {
    const s = Math.sin(Math.PI * t),
      w = b.w + t * 9;
    return to.set(
      doorAt.x + b.side * 0.55 * s + 0.055 * Math.sin(w * 1.7) * s + (t < 0.5 ? -0.03 : 0.03),
      doorAt.y + 0.012 + b.high * s ** 1.35 + 0.035 * Math.sin(w * 2.3) * s,
      doorAt.z + b.far * s ** 0.9 + 0.05 * Math.sin(w * 1.9 + 1) * s,
    );
  };
  const inside = (b, x, y) =>
    b.bar
      ? Math.abs(y) < 0.215 && Math.abs(((((x / z.gap + 5) % 1) + 1) % 1) - 0.5) < 0.26
      : Math.abs(x) < 0.1 && y > z.L / 2 + 0.004 && y < z.L / 2 + 0.058;
  /** ``open``: how far the hive is open, or the bars are covered; ``close``: the camera is near; ``gone``: the bees have left this box. */
  function draw(dt, open, close, gone) {
    about.begin();
    door?.begin();
    const near = door && close;
    for (const b of gone ? [] : idle) {
      if (b.bar && open < 0.25) continue;
      const goes = b.busy < 0.35;
      b.phase += dt * (goes ? 9 : 2);
      if (Math.random() < dt * 0.12) b.busy = Math.random();
      if (goes) {
        b.a += (Math.random() - 0.5) * dt * 6;
        const x = b.x - Math.sin(b.a) * 0.007 * dt,
          y = b.z - Math.cos(b.a) * 0.007 * dt;
        if (inside(b, x, y)) {
          b.x = x;
          b.z = y;
        } else b.a += Math.PI * (0.7 + Math.random() * 0.6);
      }
      (near && !b.bar ? door : about).put(
        M.makeRotationY(b.a)
          .scale(S.setScalar(0.001))
          .setPosition(b.x + (b.bar ? aside(b.slot) : 0), b.bar ? z.hang + 0.0002 : board, b.z),
        b.phase,
        goes ? 1 : 0,
      );
    }
    about.end();
    door?.end();
    air.begin();
    beat.visible = !gone;
    (gone ? [] : fliers).forEach((b, i) => {
      b.t = (b.t + dt * b.speed) % 1;
      flight(b, b.t, S);
      flight(b, (b.t + 0.004) % 1, A).sub(S);
      if (A.lengthSq() < 1e-10 || A.length() > 0.2) A.set(0, 0, 1);
      A.y *= 0.45;
      A.normalize();
      C.crossVectors(A, B.set(0, 1, 0)).normalize();
      B.crossVectors(C, A);
      const size = b.size * smooth(0, 0.03, b.t) * smooth(1, 0.97, b.t);
      M.makeBasis(C, B, A.negate())
        .setPosition(S)
        .multiply(N.makeScale(size, size, size));
      air.put(M);
      beat.setMatrixAt(i, M);
    });
    air.end();
    beat.instanceMatrix.needsUpdate = true;
    beat.material.opacity = 0.42 + 0.2 * Math.random();
  }
  return {
    draw,
    /** The bees with every hair, once they have been fetched. */
    bring(parts) {
      door = new Swarm(parts.worker, bee, 17).addTo(hive);
    },
  };
}

function wingBeat(count) {
  // wings beat some two hundred times a second: the eye sees two fans of light
  const p = [],
    c = [],
    n = 14,
    shade = (q) => 0.05 + 0.3 * Math.exp(-((q / n - 0.06) ** 2) / 0.01) + 0.3 * Math.exp(-((q / n - 0.94) ** 2) / 0.01);
  for (const s of [-1, 1])
    for (let i = 0; i < n; i++) {
      const at = (q, r) => {
        const a = -0.62 + (1.75 * q) / n;
        return [s * (0.9 + Math.cos(a) * r), 1.4 + 0.03 * r, 0.3 - Math.sin(a) * r];
      };
      p.push(...at(0, 0), ...at(i, 9), ...at(i + 1, 9));
      c.push(0.12, 0.12, 0.12, ...Array(3).fill(shade(i)), ...Array(3).fill(shade(i + 1)));
    }
  const g = new BufferGeometry()
      .setAttribute('position', new Float32BufferAttribute(p, 3))
      .setAttribute('color', new Float32BufferAttribute(c, 3)),
    m = new InstancedMesh(
      g,
      new MeshBasicMaterial({ vertexColors: true, opacity: 0.5, side: DoubleSide, ...GLOW }),
      count,
    );
  m.frustumCulled = false;
  return m;
}
