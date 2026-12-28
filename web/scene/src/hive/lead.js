// What joins the microphone to the world: the lead to the box with the lamp, and rings that go out from it while a sound plays.
import {
  BoxGeometry,
  BufferGeometry,
  CatmullRomCurve3,
  Color,
  CylinderGeometry,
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

/**
 * The lead from the comb to the box, drawn anew whenever the frame moves. It leaves the box of bees through a notch in its rim, so that no lid presses on it,
 * and hangs in a loop below the small box before it goes up into it: rain that runs along it drips off there. ``inHands``: the frame is held in the hands, and
 * not hung in the air to be looked at.
 */
export function lead({ hive, mid, z, lampAt, inHands }) {
  const rubber = new MeshStandardMaterial({ color: '#1b1b1b', roughness: 0.45 }),
    cord = new Mesh(new BufferGeometry(), rubber),
    out = z.W / 2,
    boxAt = lampAt.z + 0.022, // the middle of the small box
    notch = boxAt - 0.066,
    cut = new MeshStandardMaterial({ color: '#4a2d17', roughness: 0.9 }),
    put = (geometry, material, x, y, u) => {
      const m = new Mesh(geometry, material);
      m.position.set(x, y, u);
      m.receiveShadow = true;
      hive.add(m);
    };
  cord.castShadow = true;
  hive.add(cord);
  put(new BoxGeometry(0.0192, 0.0003, 0.0046), cut, out - 0.0095, z.topZ + 0.0001, notch);
  put(new BoxGeometry(0.0003, 0.0042, 0.0046), cut, out + 0.0001, z.topZ - 0.0021, notch);
  put(new CylinderGeometry(0.0036, 0.0044, 0.009, 20), rubber, out + 0.0137, lampAt.y - 0.0345, boxAt);
  const drawn = new Matrix4().set(...Array(16).fill(9));
  /** ``open``: how far the frame is out of the box. */
  function wire(open) {
    if (drawn.elements.every((v, i) => Math.abs(v - mid.matrixWorld.elements[i]) < 2e-4)) return;
    drawn.copy(mid.matrixWorld);
    const p = (x, y, u) => mid.localToWorld(new Vector3(x, y, u)),
      edge = new Vector3(out + 0.0012, z.topZ - 0.0012, notch),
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
        .add(inHands ? new Vector3(-0.021, 0.001 + 0.003 * open, 0) : new Vector3(-0.03, 0.001 + 0.004 * open, 0)),
      edge,
      new Vector3(out + 0.0042, z.topZ - 0.012, notch),
      new Vector3(out + 0.0036, lampAt.y + 0.012, notch - 0.001),
      new Vector3(out + 0.0044, lampAt.y - 0.04, notch + 0.004),
      new Vector3(out + 0.0085, lampAt.y - 0.071, notch + 0.03),
      new Vector3(out + 0.0128, lampAt.y - 0.066, boxAt - 0.009),
      new Vector3(out + 0.0137, lampAt.y - 0.037, boxAt),
    ];
    cord.geometry.dispose();
    cord.geometry = new TubeGeometry(new CatmullRomCurve3(pts, false, 'centripetal'), 190, 0.0014, 14);
  }
  /** Where a hand takes hold of it: in the notch, and at the bottom of the loop. */
  wire.notch = new Vector3(out - 0.006, z.topZ + 0.0008, notch);
  wire.loop = new Vector3(out + 0.009, lampAt.y - 0.0712, notch + 0.032);
  return wire;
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
