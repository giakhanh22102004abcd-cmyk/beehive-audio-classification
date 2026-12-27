// One hive, close: a ten-frame Langstroth deep that opens, with the microphone in its middle comb, the queen and her court.
import {
  BoxGeometry,
  BufferGeometry,
  CanvasTexture,
  CatmullRomCurve3,
  Color,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  PlaneGeometry,
  PointLight,
  Quaternion,
  RingGeometry,
  SRGBColorSpace,
  SphereGeometry,
  Sprite,
  SpriteMaterial,
  TubeGeometry,
  Vector3,
} from 'three';
import {
  GLOW,
  LAMP,
  Swarm,
  TAU,
  beeMaterials,
  clamp,
  ease,
  hiveMaterials,
  lerp,
  loadBees,
  loadKit,
  newHole,
  piece,
  seeded,
  smooth,
} from './kit.js';
import { CAPS, COMBS, NEST, ROYAL, combCells } from './comb.js';
import { MOVES, TILT, mountOpening, poseOf, turning } from './opening.js';
import { brand, nameplate } from './print.js';
import { coarse, openStage, pool } from './stage.js';

const M = new Matrix4(),
  N = new Matrix4(),
  R = new Matrix4(),
  R2 = new Matrix4(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3(),
  UP = new Vector3(0, 1, 0),
  Q1 = new Quaternion(),
  Q2 = new Quaternion();
const OUT = { turn: -0.98, side: 0.03, up: 0.285, back: 0.035 }; // how the middle frame hangs above the open box
export { COMBS, MOVES };

export function glowPicture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d'),
    q = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [t, a] of [
    [0, 1],
    [0.08, 0.72],
    [0.2, 0.3],
    [0.45, 0.08],
    [1, 0],
  ])
    q.addColorStop(t, `rgba(255,255,255,${a})`);
  g.fillStyle = q;
  g.fillRect(0, 0, 128, 128);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  return t;
}

export async function mountHive(
  host,
  {
    base = 'hive/',
    tag = '',
    view = 'open',
    state = 'ok',
    name = '',
    queen: hasQueen = true,
    comb = 'ok',
    near: closeUp = false,
    safe,
    marks = {},
    pointer,
  } = {},
) {
  const kit = await loadKit(base, tag),
    z = kit.size,
    rnd = seeded(11),
    hole = newHole(),
    mat = hiveMaterials(kit, hole),
    bee = beeMaterials(kit),
    part = (n, s) => piece(kit, mat, n, s);
  hole.uTop.value = z.topZ;
  hole.uHalf.value.set(z.W / 2 - 0.018, z.H / 2 + 0.0005, z.L / 2 - 0.018);
  const board = z.boxZ - 0.019 + 0.0002,
    slotX = 0.5 * z.gap,
    yaw = Math.PI / 2 + OUT.turn;

  // ---- the parts: what stands still, what lifts off, nine frames in the box and the one that comes out
  const hive = new Group(),
    cover = new Group(),
    inner = part('inner_cover'),
    inBox = new Group(),
    mid = new Group();
  cover.add(part('lid'), part('tin'));
  hive.add(
    part('stand'),
    part('floor'),
    part('box'),
    part('side_box'),
    part('side_lamp', false),
    cover,
    inner,
    inBox,
    mid,
  );
  mid.add(part('frame'), part('recorder'), part('recorder_cloth'), ...brand(z.rec, z.recZ));
  const plate = nameplate(z.W, z.L);
  plate.write(name);
  hive.add(...plate.parts);
  // in the inspection the second frame from the keeper's side leaves the box first, so it stands apart from the others
  const FIRST = 8,
    slots = [0, 1, 2, 3, 4, 6, 7, 8, 9].filter((i) => !closeUp || i !== FIRST),
    rows = [];
  for (const name of ['frame', 'comb'])
    for (const p of kit.parts[name]) {
      const m = new InstancedMesh(p.geometry, mat[p.material], slots.length);
      m.castShadow = name === 'frame';
      m.receiveShadow = true;
      inBox.add(m);
      rows.push(m);
      slots.forEach((i, k) => m.setColorAt(k, new Color().setScalar(0.92 + 0.06 * (i % 3))));
    }
  const slide = (i, b) => (i === 7 ? 0.03 * b : i === 6 ? 0.018 * b : 0); // the neighbours move over, so that nothing is rubbed when the middle frame comes up
  let slid = -1;
  function push(b) {
    if (Math.abs(b - slid) < 1e-4) return;
    slid = b;
    for (const m of rows) {
      slots.forEach((i, k) =>
        m.setMatrixAt(k, M.makeRotationY(i % 2 ? Math.PI : 0).setPosition((i - 4.5) * z.gap + slide(i, b), z.hang, 0)),
      );
      m.instanceMatrix.needsUpdate = true;
    }
  }
  push(0);
  const first = new Group();
  if (closeUp) {
    first.add(part('frame'), part('comb'));
    hive.add(first);
  }
  // from afar the middle comb is a picture with a window cut for the recorder; close by it is some three thousand cells a side
  const flat = new MeshStandardMaterial({ map: kit.comb, normalMap: kit.combN, roughness: 0.58, vertexColors: true }),
    cut = [z.rec[1] + 0.0022, z.recZ - z.rec[2] - 0.0022].map((x) => x.toFixed(5));
  flat.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOwn;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOwn = position;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOwn;')
      .replace(
        '#include <map_fragment>',
        `if (abs(vOwn.z) < ${cut[0]} && vOwn.y > ${cut[1]}) discard;\n#include <map_fragment>`,
      );
  };
  const sheet = new Mesh(kit.parts.comb[0].geometry, flat);
  // the wax foundation in the middle of the comb: no daylight along the frame or round the microphone, but through its two cloths one sees
  const core = new Group(),
    wax = new MeshStandardMaterial({ color: '#4a2f16', roughness: 0.85 }),
    [reach, foot] = [z.combL / 2 + 0.003, z.combZ - z.combH / 2 - 0.0015],
    [side, under] = [z.rec[1] - 0.002, z.recZ - z.rec[2] + 0.002];
  for (const [u0, u1, v0, v1] of [
    [-reach, reach, foot, under],
    [-reach, -side, under, foot + z.combH + 0.003],
    [side, reach, under, foot + z.combH + 0.003],
  ]) {
    const m = new Mesh(new BoxGeometry(0.001, v1 - v0, u1 - u0), wax);
    m.position.set(0, (v0 + v1) / 2, (u0 + u1) / 2);
    m.receiveShadow = true;
    core.add(m);
  }
  sheet.receiveShadow = true;
  mid.add(sheet, core);
  const combs = {};
  let combNow = null,
    cells = []; // the cells of the comb as it looks now, one group a side
  function wear(kind) {
    if (combNow === kind) return;
    const cut_ = (look) => combCells(kit, look, coarse());
    combs[kind] ??= kind === 'mite' || kind === 'dead' ? (combs.ok ??= cut_('ok')) : cut_(kind);
    for (const c of combs[kind]) if (!c.parent) mid.add(c);
    for (const list of Object.values(combs)) for (const c of list) c.visible = list === combs[kind];
    combNow = kind;
    cells = combs[kind];
  }
  wear(comb);

  // ---- behind the entrance it is dark, as in every hive: the light of this scene knows nothing of the walls round the frames
  const dark = new Mesh(
    new PlaneGeometry(0.1504, 0.0098),
    new MeshBasicMaterial({ color: '#0b0603', toneMapped: false }),
  );
  dark.position.set(0, board + 0.0049, z.L / 2 - 0.0215);
  hive.add(dark);

  // ---- the lamp on the outside wall glows; in the comb there is none, it is dark in there
  const halo = new SpriteMaterial({ map: glowPicture(), color: LAMP[state], opacity: 0.95, ...GLOW }),
    far = new Sprite(halo),
    shine = new PointLight(LAMP[state], 0.02, 0.6, 2);
  const lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone();
  far.scale.setScalar(0.075);
  far.position.copy(lampAt).x += 0.008;
  shine.position.copy(lampAt).x += 0.05;
  hive.add(far, shine);

  // ---- views. The middle comb looks along ``yaw`` once it is out.
  function hold({ up, show, tilt = 0, flip = 0 }) {
    // it turns about its own middle: round the upright, then back towards the sun; and to see its other side, top bar upright, round like a page, level again
    const [a, b, c] = turning(flip);
    Q1.setFromAxisAngle(UP, OUT.turn * show);
    A.set(1, 0, 0).applyQuaternion(Q1); // where the face looks
    B.crossVectors(A, UP);
    if (flip) {
      Q1.premultiply(Q2.setFromAxisAngle(A, (a * Math.PI) / 2));
      Q1.premultiply(Q2.setFromAxisAngle(UP, b * Math.PI));
      Q1.premultiply(Q2.setFromAxisAngle(A, (c * Math.PI) / 2));
    }
    if (tilt) Q1.premultiply(Q2.setFromAxisAngle(B, TILT * tilt));
    mid.quaternion.copy(Q1);
    mid.position
      .set(slotX + OUT.side * show, z.hang + z.combZ + OUT.up * up + 0.1 * (a - c), OUT.back * show)
      .sub(C.set(0, z.combZ, 0).applyQuaternion(Q1));
    mid.updateMatrixWorld(true);
  }
  const out = (open) => {
    const b = ease(smooth(0.18, 1, open));
    hold({ up: b, show: b });
    return b;
  };
  /** A place on the middle frame, as it is held at that view, and which way its face looks there. */
  const inHand = (pose, x, y, u) => {
      hold(pose);
      return mid.localToWorld(new Vector3(x, y, u));
    },
    facing = (pose) => {
      hold(pose);
      const n = new Vector3(1, 0, 0).applyQuaternion(mid.quaternion);
      return [Math.atan2(n.x, n.z), Math.asin(n.y)];
    };
  const face = z.combT / 2 + 0.0004,
    REST = { u: 0.058, v: z.combZ - 0.018 },
    atComb = (x, y, u) => inHand({ up: 1, show: 1 }, x, y, u);
  const spot = (u, v, w, h, turn = 0, el = 0.12, pose = { up: 1, show: 1 }) => {
    const [az, high] = facing(pose);
    return {
      at: inHand(pose, face, z.combZ + v, u),
      az: az + turn,
      el: high + el,
      fov: 24,
      w,
      h,
      light: Math.max(0.075, w * 0.75),
      open: 1,
    };
  };
  const views = {
    comb: () => spot(0, 0.012, 0.47, 0.262, 0.1, 0.1),
    eggs: () =>
      closeUp
        ? spot(NEST.u + 0.004, NEST.v, 0.054, 0.036, 0.03, 0.02, poseOf('eggs'))
        : spot(NEST.u, NEST.v, 0.062, 0.041, 0.1, 0.16),
    cells: () => spot(ROYAL[0][0] - 0.004, ROYAL[0][1] - 0.02, 0.098, 0.066, -0.42, 0.1),
    caps: () => spot(CAPS.u, CAPS.v + 0.004, 0.078, 0.052, 0.22, 0.2),
    closed: () => ({
      at: B.set(0, z.boxZ + 0.052, 0.015).clone(),
      az: 0.7,
      el: 0.27,
      fov: 24,
      w: 0.88,
      h: 0.8,
      light: 0.62,
      open: 0,
    }),
    open: () => ({
      at: B.set(-0.005, 0.432, 0).clone(),
      az: 0.665,
      el: 0.27,
      fov: 27,
      w: 0.84,
      h: 1.15,
      light: 0.7,
      open: 1,
    }),
    recorder: () => ({
      at: atComb(face, z.recZ - 0.012, -0.004),
      az: yaw + 0.3,
      el: 0.16,
      fov: 24,
      w: 0.215,
      h: 0.15,
      light: 0.15,
      open: 1,
    }),
    queen: () => ({
      at: atComb(face, REST.v, REST.u),
      az: yaw - 0.12,
      el: 0.24,
      fov: 24,
      w: 0.088,
      h: 0.06,
      light: 0.075,
      open: 1,
    }),
    door: () => ({
      at: B.set(0.01, z.boxZ + 0.012, z.L / 2).clone(),
      az: 0.46,
      el: 0.2,
      fov: 25,
      w: 0.5,
      h: 0.3,
      light: 0.36,
      open: 0,
    }),
    // ---- the eight movements of opening.js
    ready: () => ({ at: B.set(0.25, 0.2, 0.04).clone(), az: 0.72, el: 0.3, fov: 24, w: 1.34, h: 0.8, light: 0.95 }),
    smoke: () => ({ at: B.set(0.12, 0.23, 0.36).clone(), az: 0.4, el: 0.24, fov: 24, w: 0.86, h: 0.56, light: 0.62 }),
    lid: () => ({ at: B.set(0.02, 0.33, -0.27).clone(), az: 1.05, el: 0.4, fov: 26, w: 1.36, h: 0.94, light: 1.05 }),
    first: () => ({ at: B.set(0.11, 0.42, 0.02).clone(), az: 0.98, el: 0.4, fov: 25, w: 0.9, h: 0.96, light: 0.75 }),
    lift: () => ({ at: B.set(0.02, 0.56, 0).clone(), az: 0.95, el: 0.27, fov: 25, w: 0.8, h: 0.66, light: 0.62 }),
    sun: () => ({
      at: inHand(poseOf('sun'), 0, z.combZ, 0.02),
      az: yaw + 0.62,
      el: 0.34,
      fov: 24,
      w: 0.62,
      h: 0.46,
      light: 0.42,
    }),
    flip: () => ({
      at: B.set(slotX + 0.03, z.hang + OUT.up - 0.015, 0.03).clone(),
      az: yaw + 0.16,
      el: 0.27,
      fov: 24,
      w: 0.66,
      h: 0.76,
      light: 0.5,
    }),
    back: () => ({ at: B.set(0.03, 0.42, -0.04).clone(), az: 0.9, el: 0.38, fov: 26, w: 1.0, h: 0.95, light: 0.9 }),
    porch: () => ({ at: B.set(0.03, 0.09, 0.4).clone(), az: 0.5, el: 0.5, fov: 24, w: 0.5, h: 0.34, light: 0.36 }),
  };

  // where a close view looks on the comb, and how wide: there the cells are drawn in full
  const LOOK = {
    eggs: [NEST.u, NEST.v, 0.054],
    cells: [ROYAL[0][0], ROYAL[0][1] - 0.02, 0.098],
    caps: [CAPS.u, CAPS.v, 0.078],
    recorder: [-0.004, z.recZ - 0.012 - z.combZ, 0.215],
    queen: [REST.u, REST.v - z.combZ, 0.088],
  };
  function sharpen() {
    const [u, v, w] = LOOK[stage.view] || [0, 0, 0],
      [W, H] = stage.size;
    if (!w && stage.moving) return; // until the camera has left, what is near stays drawn in full
    const wide = Math.max(w, (w * 0.68 * W) / Math.max(H, 1)),
      r = w ? 0.62 * Math.hypot(wide, (wide * H) / Math.max(W, 1)) + 0.006 : 0;
    for (const g of cells) g.userData.focus(u, v, Math.round(r * 500) / 500);
  }

  // ---- bees on the comb. They live in the frame's own plane: u along it, v up it; heading 0 is up.
  let opening = null, // the movements, once the scene is up
    fallen = null, // dead bees before the door
    beesOnFirst = []; // and those on the frame that is taken out first
  const stage = openStage(host, { views, view, safe, pointer, update, lasts: (v) => opening?.lasts(v) || 0 }),
    { touch, still, camera } = stage;
  stage.scene.add(hive, pool(1.9, [1, 0.91, 0.8], 0.16));
  hold({ up: 0, show: 0 });
  const full = { worker: null, queen: null, door: null },
    many = new Swarm(kit.parts.worker_mid, bee, 240).addTo(mid),
    small = new Swarm(kit.parts.worker_far, bee, 240).addTo(mid),
    about = new Swarm(kit.parts.worker_mid, bee, 60).addTo(hive),
    air = new Swarm(kit.parts.flyer, bee, 24).addTo(hive);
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
  const LIM = { u: z.combL / 2 - 0.008, lo: z.combZ - z.combH / 2 + 0.008, hi: z.combZ + z.combH / 2 - 0.008 },
    court = 9,
    walkers = [],
    // nobody walks over the microphone's frame; in the inspection the places to look at stay clear as well
    taken = (u, v) =>
      (Math.abs(u) < z.rec[1] + 0.005 && v > z.recZ - z.rec[2] - 0.005) ||
      (closeUp &&
        (Math.hypot(u - NEST.u, v - z.combZ - NEST.v) < 0.026 ||
          Math.hypot(u - CAPS.u, v - z.combZ - CAPS.v) < 0.024 ||
          (combNow === 'lost' && ROYAL.some(([a, b]) => Math.hypot(u - a, v - z.combZ - b + 0.012) < 0.021))));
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
  let unrest = hasQueen ? 0 : 1,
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
  function stand(b, f, size) {
    A.set(0, Math.cos(b.a), f * Math.sin(b.a));
    B.set(f, 0, 0);
    C.crossVectors(A, B);
    return M.makeBasis(C, B, A.negate())
      .scale(S.setScalar(size))
      .setPosition(f * (face + (b.lift || 0)), b.v, b.u);
  }
  const eye = new Vector3();
  let close = null;
  function onComb() {
    for (const s of [many, small, full.worker, full.queen]) s?.begin();
    const here = combNow === 'empty' ? [] : walkers; // a box that its bees have left
    mid.worldToLocal(eye.copy(camera.position));
    const px = (d) => (0.0125 * stage.size[1]) / (2 * d * Math.tan((camera.fov * Math.PI) / 360)),
      row = []; // px: how long a bee is on the canvas
    for (const b of here)
      if (b.f * eye.x > -0.002) row.push([Math.hypot(eye.x - b.f * face, eye.y - b.v, eye.z - b.u), b]);
    row.sort((p, q) => p[0] - q[0]);
    let ridden = 0;
    for (const [d, b] of row) {
      const m = stand(b, b.f, b.size),
        l = px(d);
      if (combNow === 'mite' && b.rider && ridden < mites.instanceMatrix.count)
        mites.setMatrixAt(
          ridden++,
          N.copy(m).multiply(R.makeTranslation(...b.rider).multiply(R2.makeScale(0.82, 0.3, 0.58))),
        );
      if (l > 42 && !(stage.lean > 2 && full.worker?.n >= court) && full.worker?.put(m, b.phase, b.pace)) continue;
      (l > 13 ? many : small).put(m, b.phase, b.pace);
    }
    if (queen.here > 0.01) {
      queen.lift = (1 - ease(queen.here)) * 0.1;
      const m = stand(queen, 1, 0.00104 * smooth(0, 0.35, queen.here));
      if (full.queen) full.queen.put(m, queen.phase, 0.35);
      else many.put(m.scale(S.set(1, 1, 1.35)), queen.phase, 0.35);
    }
    for (const s of [many, small, full.worker, full.queen]) s?.end();
    mites.count = ridden;
    mites.instanceMatrix.needsUpdate = true;
    const pitch = px(Math.max(0.02, eye.length())) * 0.43,
      was = close;
    close = closeUp || (close ? pitch > 5.2 : pitch > 6);
    if (close !== was) {
      sheet.visible = !close;
      for (const g of cells) g.visible = close;
    }
    if (close) {
      cells[0].visible = eye.x > -0.01;
      cells[1].visible = eye.x < 0.01;
    }
  }

  // ---- bees on the bars, on the landing board and in the air
  const idle = [],
    fliers = [],
    doorAt = new Vector3(0, board + 0.004, z.L / 2 + 0.02);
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
  function outside(dt, open) {
    about.begin();
    full.door?.begin();
    const near = full.door && stage.cam.h < 0.4,
      gone = combNow === 'empty';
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
      (near && !b.bar ? full.door : about).put(
        M.makeRotationY(b.a)
          .scale(S.setScalar(0.001))
          .setPosition(b.x + (b.bar ? slide(b.slot, slid) : 0), b.bar ? z.hang + 0.0002 : board, b.z),
        b.phase,
        goes ? 1 : 0,
      );
    }
    about.end();
    full.door?.end();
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

  // ---- the lead from the comb to the box with the lamp, drawn anew whenever the frame moves
  const lead = new Mesh(new BufferGeometry(), new MeshStandardMaterial({ color: '#1b1b1b', roughness: 0.45 }));
  lead.castShadow = true;
  hive.add(lead);
  const drawn = new Matrix4().set(...Array(16).fill(9));
  function wire(open) {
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
      ...(opening
        ? [p(-0.004, 0.012 * open, -0.232 - 0.02 * open), down(0.1, 0.09), down(0.5, 0.012)]
        : [
            bar
              .clone()
              .lerp(edge, 0.45)
              .add(new Vector3(0, -0.08 * open, -0.05 * open)),
          ]),
      edge
        .clone()
        .add(opening ? new Vector3(-0.007, 0.002 + 0.003 * open, 0) : new Vector3(-0.03, 0.001 + 0.004 * open, 0)),
      edge,
      new Vector3(z.W / 2 + 0.006, z.topZ - 0.012, zz),
      new Vector3(z.W / 2 + 0.0135, lampAt.y + 0.033, zz),
    ];
    lead.geometry.dispose();
    lead.geometry = new TubeGeometry(new CatmullRomCurve3(pts, false, 'centripetal'), 150, 0.0014, 14);
  }

  // ---- rings go out from the recorder while a sound plays, as strong as the sound is at that moment
  const waves = Array.from({ length: 5 }, () => {
    const m = new Mesh(
      new RingGeometry(0.965, 1, 96).rotateY(Math.PI / 2),
      new MeshBasicMaterial({ color: LAMP.ok, side: DoubleSide, opacity: 0, toneMapped: false, ...GLOW }),
    );
    m.position.set(face + 0.0085, z.recZ, 0);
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
  function ripple(dt) {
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

  const lampNow = new Color(LAMP[state]),
    lampGoal = lampNow.clone(),
    anchors = {
      recorder: [mid, new Vector3(z.rec[0], z.recZ - 0.006, 0)], // the head of the microphone, behind the cloth
      queen: [mid, null],
      lamp: [hive, new Vector3(lampAt.x - 0.006, lampAt.y + 0.031, lampAt.z - 0.04)],
      door: [hive, new Vector3(0.05, z.boxZ - 0.012, z.L / 2 + 0.004)],
      frame: [mid, new Vector3(face, z.combZ - 0.075, 0.17)],
      eggs: [mid, new Vector3(face, z.combZ + NEST.v, NEST.u)],
      cells: [mid, new Vector3(face + 0.008, z.combZ + ROYAL[0][1] - 0.012, ROYAL[0][0])],
      caps: [mid, new Vector3(face, z.combZ + CAPS.v, CAPS.u)],
      lid: [cover, new Vector3(0.12, z.topZ + 0.03, z.L / 2 + 0.02)],
      // ---- where the hands and the tools go while a hive is opened
      entrance: [hive, new Vector3(0.03, z.boxZ + 0.004, z.L / 2 + 0.03)],
      corner: [hive, new Vector3(z.W / 2 - 0.004, z.topZ + 0.012, z.L / 2 - 0.05)],
      cover: [cover, new Vector3(-0.16, z.topZ - 0.03, -0.2)],
      second: [first, new Vector3(0, 0.002, 0.232)],
      left: [mid, new Vector3(0, -0.004, 0.234)],
      right: [mid, new Vector3(0, -0.004, -0.234)],
      nest: [mid, new Vector3(face, z.combZ + NEST.v, NEST.u)],
      topbar: [mid, new Vector3(0, 0.004, -0.09)],
      bars: [hive, new Vector3(0.0, z.hang + 0.004, 0.05)],
      smoker: [hive, new Vector3(0.5, 0.29, 0.34)],
      bar: [hive, new Vector3(0.3, 0.01, 0.52)],
      brush: [hive, new Vector3(0.64, 0.03, 0.19)],
      hat: [hive, new Vector3(0.64, 0.31, -0.06)],
    };
  function update(dt, now, cam) {
    let open = cam.open; // on the front page the lid, the inner cover and one frame hang above the box, to show what is inside
    if (opening) {
      opening.run(dt, now, still);
      open = opening.cur.inner;
      wire(ease(opening.cur.up));
    } else {
      const a = ease(smooth(0, 0.62, open));
      cover.position.set(-0.06 * a, 0.415 * a, -0.14 * a);
      cover.rotation.set(-0.3 * a, 0, 0.05 * a);
      inner.position.set(0, 0.335 * a, -0.05 * a);
      inner.rotation.x = -0.1 * a;
      out(open);
      wire(open);
    }
    inBox.visible = open > 0.01;
    for (const g of [cover, inner])
      for (const m of g.isGroup ? g.children.flatMap((c) => (c.isGroup ? c.children : [c])) : [g])
        m.castShadow = cam.h > 0.35;
    if (stage?.playing !== false && !still) {
      step(dt);
      outside(dt, open);
    } else outside(0, open);
    if (stage) sharpen();
    onComb();
    ripple(dt);
    lampNow.lerp(lampGoal, still ? 1 : 1 - Math.exp(-dt * 5));
    mat.lamp.emissive.copy(lampNow);
    halo.color.copy(lampNow);
    shine.color.copy(lampNow);
    const p = still ? 1 : 1 + 0.16 * Math.sin(now / 420);
    mat.lamp.emissiveIntensity = p;
    halo.opacity = 0.72 * p;
    shine.intensity = 0.007 * p;
  }
  stage.on('frame', () => {
    for (const [k, el] of Object.entries(marks)) {
      const [own, p] = anchors[k],
        q = own.localToWorld(p ? A.copy(p) : A.set(face, queen.v, queen.u)),
        [x, y, front] = stage.where(q);
      el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      const room = (el.lastElementChild?.offsetWidth || 90) + 50,
        want = el.dataset.want, // the page may ask for a side, so that no label covers another
        left = want === 'left' || k === 'recorder' ? x > room - 18 : x + room > stage.size[0] && x > stage.size[0] / 2,
        side =
          want === 'under' || want === 'top'
            ? want
            : k === 'queen' && !closeUp && y > 130
              ? 'top'
              : left
                ? 'left'
                : 'right';
      if (el.dataset.side !== side) el.dataset.side = side;
      el.toggleAttribute(
        'data-out',
        stage.moving || !front || x < 0 || y < 0 || x > stage.size[0] || y > stage.size[1],
      );
    }
  });
  for (let i = 0; i < 90; i++) step(0.05);
  if (closeUp) {
    // a frame that has come out of a hive is covered with bees
    const crowd = new Swarm(touch ? kit.parts.worker_far : kit.parts.worker_mid, bee, 92).addTo(first),
      r = seeded(5),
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
    // poisoned bees fall on the board and on the ground before it, on their backs or on their sides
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
    for (const m of fallen.meshes) m.visible = combNow === 'dead';
    beesOnFirst = crowd.meshes;
    for (const m of beesOnFirst) m.visible = combNow !== 'empty';
    crowd.begin();
    for (const b of sat) crowd.put(stand(b, b.f, 0.00098), b.a, 0);
    crowd.end();
    opening = mountOpening({
      kit,
      slotX,
      firstX: (FIRST - 4.5) * z.gap,
      sunFrom: stage.sun,
      nest: NEST,
      at: (pose, x, y, u) => inHand(pose, x, y, u),
      parts: { cover, inner, first, slide: push, middle: hold },
    });
    hive.add(...opening.things);
    stage.on('view', (v, quick) => opening.go(v, quick, still));
    opening.go(view, true, still);
  }
  loadBees(base, tag).then((p) => {
    full.worker = new Swarm(p.worker, bee, touch ? 14 : 30).addTo(mid);
    full.queen = new Swarm(p.queen, bee, 1).addTo(mid);
    full.door = new Swarm(p.worker, bee, 17).addTo(hive);
    stage.wake();
    stage.loaded();
  });
  stage.resize();
  stage.wake();
  return Object.assign(stage, {
    lamp(k) {
      lampGoal.set(LAMP[k] || LAMP.none);
      stage.wake();
    },
    mood(x) {
      wish = clamp(x, 0, 1);
      if (still) {
        unrest = wish;
        for (let i = 0; i < 60; i++) step(0.05);
      }
      stage.wake();
    },
    queen(here) {
      queen.want = here;
      if (still) {
        queen.here = here ? 1 : 0;
        for (let i = 0; i < 120; i++) step(0.05);
      }
      stage.wake();
    },
    /** One of COMBS: what the opened comb looks like. */
    comb(k) {
      wear(k);
      for (const m of fallen?.meshes || []) m.visible = k === 'dead';
      for (const m of beesOnFirst) m.visible = k !== 'empty';
      clearOut();
      queen.want = k !== 'lost' && k !== 'empty';
      if (k === 'empty') queen.here = 0;
      wish = k === 'lost' ? 1 : 0.15;
      if (still) {
        unrest = wish;
        queen.here = queen.want ? 1 : 0;
        for (let i = 0; i < 60; i++) step(0.05);
      }
      stage.wake();
    },
    /** What is painted on the hive. */
    name(text) {
      plate.write(text);
      stage.wake();
    },
    /** The movement on show, once more from its start. */
    again() {
      opening?.again();
      stage.wake();
    },
    /** What is moving now: a part, a tool at work, or nothing. */
    doing: () => opening?.doing || '',
    /** The sound the page is playing now: how loud (0 to 1), and whether it is the marked place. */
    hear(level, hot = false, lamp = 'ok') {
      loudGoal = clamp(level, 0, 1);
      waveGoal.set(hot ? LAMP.alarm : LAMP[lamp]);
      stage.wake();
    },
    ready: loadBees(base, tag),
  });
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
