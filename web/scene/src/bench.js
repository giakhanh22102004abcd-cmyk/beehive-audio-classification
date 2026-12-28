// The work that is done at home on the day the microphone is put in: its wire cage goes into a clean comb, and its lead along the top bar. Only still pictures are
// made of this (stills.py), so it stays out of the file that the page loads. What follows at the hive is in hive/opening.js.
import {
  BoxGeometry,
  CatmullRomCurve3,
  Group,
  Mesh,
  MeshStandardMaterial,
  TorusGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import { aim, mountHands } from './hive/hands.js';
import { middleFrame } from './hive/middle.js';
import { arrow } from './hive/tools.js';
import { hiveMaterials, loadHands, loadKit, newHole } from './kit.js';
import { openStage } from './stage.js';

const TOP = 0.03, // of the table
  V = new Vector3();

/** ``step``: 'cage' or 'cord'. The keeper sits on the side of +x, as at the hive. */
export async function mountBench(host, { base = 'hive/', tag = '', step = 'cage', safe } = {}) {
  const [kit, hand] = await Promise.all([loadKit(base, tag), loadHands(base, tag)]),
    z = kit.size,
    mat = hiveMaterials(kit, newHole()),
    middle = middleFrame({ kit, mat, slotX: 0, comb: 'drawn', closeUp: true }),
    { mid, cage } = middle,
    room = new Group(),
    hands = mountHands(hand),
    lying = step === 'cage',
    wood = new MeshStandardMaterial({ map: kit.wood, normalMap: kit.woodN, color: '#8c6b4d', roughness: 0.8 }),
    steel = new MeshStandardMaterial({ color: '#c3c7c9', metalness: 1, roughness: 0.3 });
  for (let i = 0; i < 5; i++) {
    const board = new Mesh(new BoxGeometry(0.148, TOP, 1.5), wood),
      { uv, position } = board.geometry.attributes;
    for (let k = 0; k < uv.count; k++) uv.setXY(k, position.getZ(k) + 0.27 * i, position.getX(k) * 2 + 0.31 * i);
    board.position.set(-0.3 + 0.15 * i, TOP / 2, 0);
    board.receiveShadow = true;
    room.add(board);
  }
  room.add(mid, hands.group);

  if (lying) {
    mid.quaternion.setFromAxisAngle(V.set(0, 0, 1), Math.PI / 2);
    mid.position.set(-0.11, TOP + 0.0175, 0);
    cage.position.set(0.07, 0.004, 0);
  } else {
    mid.quaternion.setFromAxisAngle(V.set(0, 0, 1), 0.06);
    mid.position.set(-0.02, TOP + 0.2325, 0);
  }
  mid.updateMatrixWorld(true);
  const at = (x, y, u) => mid.localToWorld(new Vector3(x, y, u)),
    q = mid.quaternion,
    turned = (x, y, u) => new Vector3(x, y, u).applyQuaternion(q);

  // the lead: from the microphone up through the top bar, along it under a few staples, and off its end; while the cage is still in the hands it lies on the table
  const on = (x, u) => new Vector3(x, TOP + 0.0016, u),
    way = lying
      ? [
          at(0.074, -0.004, -0.018),
          at(0.066, 0.02, -0.034),
          at(0.03, 0.045, -0.07),
          on(-0.17, -0.12),
          on(-0.185, -0.24),
          on(-0.15, -0.4),
          on(-0.12, -0.75),
        ]
      : [
          at(0.004, -0.004, -0.016),
          at(0.007, 0.0016, -0.04),
          at(0.004, 0.0014, -0.1),
          at(0.004, 0.0014, -0.236),
          at(0.006, -0.02, -0.262),
          new Vector3(0.02, TOP + 0.05, -0.288),
          on(0.05, -0.33),
          on(0.09, -0.46),
          on(0.1, -0.75),
        ];
  const flat = new CatmullRomCurve3(way, false, 'centripetal').getSpacedPoints(160); // it does not sink into the table
  for (const p of flat) p.y = Math.max(p.y, TOP + 0.0015);
  const lead = new Mesh(
    new TubeGeometry(new CatmullRomCurve3(flat), 320, 0.0014, 14),
    new MeshStandardMaterial({ color: '#1b1b1b', roughness: 0.45 }),
  );
  lead.castShadow = true;
  room.add(lead);
  if (!lying)
    for (const u of [-0.07, -0.13]) {
      const staple = new Mesh(new TorusGeometry(0.0023, 0.0005, 8, 20, Math.PI), steel);
      staple.position.copy(at(0.004, 0.0004, u));
      staple.quaternion.copy(q);
      staple.castShadow = true;
      room.add(staple);
    }
  const down = arrow([
    [-0.18, 0.26, 0],
    [-0.18, 0.21, 0],
    [-0.18, 0.15, 0],
  ]);
  if (lying) room.add(down);

  const side = (s) => (o) => {
      // both ends of the cage: thumbs on top, fingers below
      o.at.copy(at(0.07, z.recZ + 0.004, s * 0.05));
      o.from = o.to = 'board';
      aim(new Vector3(-1, -0.05, 0), new Vector3(0, 1, 0), o.q);
      o.arm.set(0.85, 0.3, s * 0.7);
    },
    press = (o) => {
      o.at.copy(at(0.004, 0.0032, -0.19));
      o.from = o.to = 'press';
      aim(new Vector3(-0.6, -0.75, 0.15), new Vector3(0.1, 0, 1), o.q);
      o.arm.set(0.65, 0.8, -0.5);
    },
    steady = (o) => {
      o.at.copy(at(0, -0.0048, 0.2328));
      o.from = o.to = 'lug';
      aim(turned(-1, 0, 0), turned(0, 1, 0), o.q);
      o.arm.set(0.8, -0.1, 1);
    },
    want = lying ? { right: side(-1), left: side(1) } : { right: press, left: steady },
    views = {
      cage: () => ({
        at: V.set(-0.09, TOP + 0.03, 0).clone(),
        az: 1.5,
        el: 0.86,
        fov: 24,
        w: 0.66,
        h: 0.44,
        light: 0.5,
      }),
      cord: () => ({
        at: V.set(-0.02, TOP + 0.2, -0.13).clone(),
        az: 1.12,
        el: 0.62,
        fov: 24,
        w: 0.46,
        h: 0.34,
        light: 0.42,
      }),
    };
  const eye = new Vector3(),
    stage = openStage(host, {
      views,
      view: step,
      safe,
      update(dt) {
        hands.run(dt, want, true);
        down.userData.run(dt, true, true);
        mid.worldToLocal(eye.copy(stage?.camera.position || V.set(1, 1, 0)));
        middle.near(eye, 20);
      },
    });
  stage.scene.add(room);
  stage.resize();
  stage.wake();
  return Object.assign(stage, { ready: Promise.resolve() });
}
