// Bees that fly out before the doors of the yard's first hives and come home again.
import { Matrix4, Vector3 } from 'three';
import { Swarm, TAU, smooth } from '../kit.js';

const M = new Matrix4(),
  P = new Vector3(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3(),
  UP = new Vector3(0, 1, 0);

/** ``bees``: how many at each door; ``rnd``: the dice. */
export function doorBees({ kit, bee, yard, max, bees, rnd }) {
  const z = kit.size;
  const swarm = new Swarm(kit.parts.worker_far, bee, Math.min(max, 12) * bees, false),
    fly = [];
  for (let i = 0; i < Math.min(max, 12) * bees; i++)
    fly.push({
      t: rnd(),
      speed: 0.1 + rnd() * 0.08,
      side: (rnd() - 0.5) * 1.1,
      high: 0.08 + rnd() * 0.45,
      far: 0.5 + rnd() * 0.6,
      w: rnd() * TAU,
    });
  const flight = (b, t, to) => {
    const s = Math.sin(Math.PI * t),
      w = b.w + t * 9;
    return to.set(
      b.side * 0.55 * s + 0.055 * Math.sin(w * 1.7) * s,
      z.boxZ - 0.004 + b.high * s ** 1.35 + 0.035 * Math.sin(w * 2.3) * s,
      z.L / 2 + 0.02 + b.far * s ** 0.9,
    );
  };
  function update(dt, still) {
    const { list, spots } = yard;
    swarm.begin();
    const few = Math.min(list.length, 12);
    for (let i = 0; i < few * bees; i++) {
      const b = fly[i],
        s = spots[i % few];
      if (list[i % few].still) continue; // a hive that has fallen silent: nobody at its door
      if (!still) b.t = (b.t + dt * b.speed) % 1;
      flight(b, b.t, P);
      flight(b, (b.t + 0.004) % 1, A).sub(P);
      if (A.lengthSq() < 1e-10 || A.length() > 0.2) A.set(0, 0, 1);
      A.y *= 0.45;
      A.normalize();
      C.crossVectors(A, UP).normalize();
      B.crossVectors(C, A);
      M.makeBasis(C, B, A.negate()).setPosition(P.x + s.x, P.y, P.z + s.z);
      S.setScalar(0.00115 * smooth(0, 0.03, b.t) * smooth(1, 0.97, b.t) * s.size);
      M.scale(S);
      swarm.put(M);
    }
    swarm.end();
  }
  return { swarm, update };
}
