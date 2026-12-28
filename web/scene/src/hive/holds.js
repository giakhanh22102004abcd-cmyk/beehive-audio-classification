// Which hand holds what at each movement, and where on it. The keeper stands beside the hive, on the side of +x, and not before the entrance where the bees fly:
// his left hand is towards the entrance (+z), his right one towards the back. The sizes are those of the hive in hive.json and of the tools in tools.js.
import { Quaternion, Vector3 } from 'three';
import { aim } from './hands.js';
import { ease, lerp, smooth } from '../kit.js';

const F = new Vector3(), // where the fingers point
  T = new Vector3(), // the side the thumb is on
  V = new Vector3(),
  Q = new Quaternion();

/** ``parts``: the groups that move (cover, inner, first), ``middle``: middle.js, ``neighbour()``: where the frame next to it hangs; ``cord``: lead.js; ``cur``: how far each has gone. */
export function holds({ kit, parts, middle, neighbour, tools, cord, cur }) {
  const z = kit.size,
    LUG = [0, -0.0048, 0.2328], // the middle of the end of a top bar
    pair = (f) => ({ right: (o) => f(o, -1), left: (o) => f(o, 1) }),
    on = (o, g, x, y, u) => o.at.set(x, y, u).applyQuaternion(g.quaternion).add(g.position);

  /** Both ends of a frame: from above while it hangs in the box, from beside once it is in the air. ``high``: 0 in the box, 1 in the air. */
  const ends = (o, s, face, up, high) => {
    const roll = (high * Math.PI) / 2,
      dip = 0.35 * (1 - high);
    o.from = 'pluck';
    o.to = 'lug';
    o.mix = high;
    V.crossVectors(face, up).multiplyScalar(s); // along the bar, outwards
    F.copy(face).multiplyScalar(-Math.cos(dip)).addScaledVector(up, -Math.sin(dip));
    T.copy(up).multiplyScalar(Math.sin(roll)).addScaledVector(V, -Math.cos(roll));
    aim(F, T, o.q);
    // the elbow is on the keeper's side and out to the left or right of him, where it covers little; it comes down as the frame goes up, and never into the box
    const wide = s * lerp(1.2, 1.5, high),
      steep = Math.abs(V.y);
    o.arm.set(face.x - face.z * wide, 0, face.z + face.x * wide);
    o.arm.y = lerp(lerp(1.4, -0.9, high), V.y > 0 ? -1.1 : 0.15, steep);
  };
  const X1 = new Vector3(1, 0, 0),
    Y1 = new Vector3(0, 1, 0),
    A = new Vector3(),
    B = new Vector3();

  return {
    lid: pair((o, s) => {
      const t = ease(cur.lid),
        end = smooth(0.7, 1, t);
      on(o, parts.cover, 0.02, z.topZ - 0.004, s * 0.2771);
      o.from = 'flat';
      o.to = 'flat';
      o.mix = 0;
      const low = lerp(0.2, 0.95, end),
        yaw = 0.3 * end;
      F.set(-Math.cos(low) * Math.cos(yaw), -Math.sin(low), Math.cos(low) * Math.sin(yaw));
      T.set(-Math.sin(low) * Math.cos(yaw), Math.cos(low), Math.sin(low) * Math.sin(yaw));
      aim(F, T, o.q);
      o.arm.set(0.8, 0.1 + 0.7 * end, s * 0.45);
    }),
    inner: pair((o, s) => {
      const t = ease(cur.inner);
      on(o, parts.inner, 0.03, z.topZ + 0.0075, s * (z.L / 2));
      o.from = 'flat';
      o.to = 'board';
      o.mix = smooth(0.06, 0.24, t);
      A.copy(X1).applyQuaternion(parts.inner.quaternion);
      B.copy(Y1).applyQuaternion(parts.inner.quaternion);
      aim(F.copy(A).negate(), T.copy(B), o.q);
      o.arm.set(0.8, 0.05, s * 0.45);
    }),
    first: pair((o, s) => {
      const t = ease(cur.first);
      on(o, parts.first, LUG[0], LUG[1], s * LUG[2]);
      A.copy(X1).applyQuaternion(parts.first.quaternion);
      B.copy(Y1).applyQuaternion(parts.first.quaternion);
      ends(o, s, A, B, smooth(0.1, 0.34, t));
      if (s < 0) o.k = 1 - smooth(0.76, 0.88, t); // this end is set down on the ground
    }),
    gap: pair((o, s) => {
      o.at.copy(neighbour());
      o.at.y += LUG[1];
      o.at.z += s * LUG[2];
      ends(o, s, X1, Y1, 0);
    }),
    mid: pair((o, s) => {
      on(o, middle.mid, LUG[0], LUG[1], s * LUG[2]);
      ends(o, s, middle.grip.face, middle.grip.up, smooth(0.1, 0.4, ease(cur.up)));
    }),
    tool: {
      left: (o) => {
        const g = tools.all.bar;
        on(o, g, 0, -0.0014, -0.01);
        o.from = o.to = 'tool';
        o.mix = 0;
        // the blade comes out beside the thumb or beside the little finger, whichever way the arm is easier
        B.set(0, 0, 1).applyQuaternion(g.quaternion);
        T.copy(B);
        if (B.y < -0.6) T.negate();
        F.set(-1, -0.15, 0);
        F.addScaledVector(T, -F.dot(T)).normalize();
        aim(F, T, o.q);
        o.arm.set(0.5, 0.8, 0.4);
      },
    },
    // the day the microphone is put in: its lead is pressed into the notch of the rim, and pulled into a loop below the small box
    notch: {
      right: (o) => {
        o.at.copy(cord.notch);
        o.from = o.to = 'press';
        o.mix = 0;
        aim(F.set(-0.55, -0.8, 0.12), T.set(0.1, 0, 1), o.q);
        o.arm.set(0.6, 0.9, -0.5);
      },
    },
    loop: {
      right: (o) => {
        o.at.copy(cord.loop);
        o.from = o.to = 'pinch';
        o.mix = 0;
        aim(F.set(-0.25, 0.9, 0.3), T.set(0, -0.3, 1), o.q);
        o.arm.set(0.55, -0.9, -0.45);
      },
    },
    smoker: {
      right: (o) => {
        const g = tools.all.smoker.userData.board; // the loose board, which goes in and out
        g.localToWorld(o.at.set(0, 0.0325, -0.0045));
        g.getWorldQuaternion(Q);
        o.from = o.to = 'bellows';
        o.mix = 0;
        aim(F.set(0, 1, 0).applyQuaternion(Q), T.set(1, 0, 0).applyQuaternion(Q), o.q);
        o.arm.set(0.8, 0.1, 0.3);
      },
    },
  };
}
