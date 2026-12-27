// What joins the microphone to the world: the lead to the box with the lamp, and rings that go out from it while a sound plays.
import {
  BufferGeometry,
  CatmullRomCurve3,
  Color,
  DoubleSide,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  RingGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import { GLOW, LAMP, clamp, lerp, smooth } from '../kit.js';

/** The lead from the comb to the box, drawn anew whenever the frame moves. ``inHands``: the frame is held in the hands, and not hung in the air to be looked at. */
export function lead({ hive, mid, z, lampAt, inHands }) {
  const cord = new Mesh(new BufferGeometry(), new MeshStandardMaterial({ color: '#1b1b1b', roughness: 0.45 }));
  cord.castShadow = true;
  hive.add(cord);
  const drawn = new Matrix4().set(...Array(16).fill(9));
  /** ``open``: how far the frame is out of the box. */
  return function wire(open) {
    if (drawn.elements.every((v, i) => Math.abs(v - mid.matrixWorld.elements[i]) < 2e-4)) return;
    drawn.copy(mid.matrixWorld);
    const p = (x, y, u) => mid.localToWorld(new Vector3(x, y, u)),
      zz = lampAt.z - 0.022 + 0.022,
      edge = new Vector3(z.W / 2 + 0.0012, z.topZ + 0.0016, zz),
      bar = p(0.004, 0.001, -0.232);
    const aside = new Vector3(0, 1, 0).applyQuaternion(mid.quaternion).setY(0).multiplyScalar(0.05), // away from the comb, whichever way the frame is turned
      down = (t, y) =>
        bar
          .clone()
          .lerp(edge, t)
          .setY(edge.y + y * open)
          .addScaledVector(aside, 1 - t);
    const pts = [
      p(0.004, -0.004, -0.016),
      p(0.011, 0.0012, -0.05),
      bar,
      // held in the hand, the lead hangs from the end of the top bar and lies over the box
      ...(inHands
        ? [p(-0.004, 0.012 * open, -0.232 - 0.02 * open), down(0.1, 0.09), down(0.5, 0.012)]
        : [
            bar
              .clone()
              .lerp(edge, 0.45)
              .add(new Vector3(0, -0.08 * open, -0.05 * open)),
          ]),
      edge
        .clone()
        .add(inHands ? new Vector3(-0.007, 0.002 + 0.003 * open, 0) : new Vector3(-0.03, 0.001 + 0.004 * open, 0)),
      edge,
      new Vector3(z.W / 2 + 0.006, z.topZ - 0.012, zz),
      new Vector3(z.W / 2 + 0.0135, lampAt.y + 0.033, zz),
    ];
    cord.geometry.dispose();
    cord.geometry = new TubeGeometry(new CatmullRomCurve3(pts, false, 'centripetal'), 150, 0.0014, 14);
  };
}

/** Rings about the place (x, y) on the frame, as strong as the sound is at that moment. */
export function rings(mid, x, y) {
  const waves = Array.from({ length: 5 }, () => {
    const m = new Mesh(
      new RingGeometry(0.965, 1, 96).rotateY(Math.PI / 2),
      new MeshBasicMaterial({ color: LAMP.ok, side: DoubleSide, opacity: 0, toneMapped: false, ...GLOW }),
    );
    m.position.set(x, y, 0);
    m.renderOrder = 6;
    m.visible = false;
    mid.add(m);
    return m;
  });
  let loud = 0,
    loudGoal = 0,
    pace = 0;
  const waveNow = new Color(LAMP.ok),
    waveGoal = waveNow.clone();
  function run(dt) {
    loud = lerp(loud, loudGoal, 1 - Math.exp(-dt * 9));
    waveNow.lerp(waveGoal, 1 - Math.exp(-dt * 12));
    pace = (pace + dt * 0.42) % 1;
    waves.forEach((m, i) => {
      const t = (pace + i / waves.length) % 1,
        a = loud * (1 - t) ** 1.4 * smooth(0, 0.12, t);
      m.visible = a > 0.004;
      m.scale.set(1, 0.03 + 0.105 * t, 0.042 + 0.115 * t);
      m.material.opacity = Math.min(1, a * 1.5);
      m.material.color.copy(waveNow);
    });
  }
  return {
    run,
    /** ``level``: 0 to 1; ``hot``: this is the marked place of the recording; ``lamp``: the colour otherwise. */
    hear(level, hot, lamp) {
      loudGoal = clamp(level, 0, 1);
      waveGoal.set(hot ? LAMP.alarm : LAMP[lamp]);
    },
  };
}
