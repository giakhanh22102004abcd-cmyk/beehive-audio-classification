// One hive, close: a ten-frame Langstroth deep that opens, with the recorder in its middle comb, the queen and her court.
import {
  BufferGeometry,
  CanvasTexture,
  CapsuleGeometry,
  CatmullRomCurve3,
  CircleGeometry,
  Color,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  PointLight,
  RingGeometry,
  SRGBColorSpace,
  SphereGeometry,
  Sprite,
  SpriteMaterial,
  TubeGeometry,
  Vector2,
  Vector3,
} from 'three';
import { GLOW, LAMP, Swarm, TAU, beeMaterials, clamp, ease, hiveMaterials, lerp, loadBees, loadKit, newHole, piece, seeded, smooth } from './kit.js';
import { openStage, pool } from './stage.js';

const M = new Matrix4(),
  N = new Matrix4(),
  R = new Matrix4(),
  R2 = new Matrix4(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3();
const OUT = { turn: -0.98, side: 0.03, up: 0.285, back: 0.035 }; // how the middle frame hangs above the open box
/* What an opened comb can look like. The page chooses; it is a drawing of what to look for, not a picture of a real hive.
     ok     a laying queen: eggs, round them larvae, round those flat brown caps
     lost   the queen gone for some days: no eggs, no small larvae, a few queen cells hanging down
     sick   a brood disease: caps sunken or holed, larvae yellow and brown, gaps everywhere
     mite   the healthy comb with mites on some of the bees */
export const COMBS = ['ok', 'lost', 'sick', 'mite'];
const NEST = { u: -0.056, v: -0.034, r: 0.021 }; // where the queen laid last, from the middle of the comb
const CAPS = { u: 0.088, v: -0.058 }; // a patch of caps, clear of the queen and of where she laid last
const ROYAL = [
  [0.03, -0.03, 1],
  [0, -0.043, 0.86],
  [-0.112, -0.072, 0.94],
]; // the queen cells: along, up, size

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
  hive.add(part('stand'), part('floor'), part('box'), part('side_box'), part('side_lamp', false), cover, inner, inBox, mid);
  mid.add(part('frame'), part('recorder'), part('recorder_lamp', false));
  const slots = [0, 1, 2, 3, 4, 6, 7, 8, 9];
  for (const name of ['frame', 'comb'])
    for (const p of kit.parts[name]) {
      const m = new InstancedMesh(p.geometry, mat[p.material], slots.length);
      m.castShadow = name === 'frame';
      m.receiveShadow = true;
      inBox.add(m);
      slots.forEach((i, k) => {
        m.setMatrixAt(k, M.makeRotationY(i % 2 ? Math.PI : 0).setPosition((i - 4.5) * z.gap, z.hang, 0));
        m.setColorAt(k, new Color().setScalar(0.92 + 0.06 * (i % 3)));
      });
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
      .replace('#include <map_fragment>', `if (abs(vOwn.z) < ${cut[0]} && vOwn.y > ${cut[1]}) discard;\n#include <map_fragment>`);
  };
  const sheet = new Mesh(kit.parts.comb[0].geometry, flat);
  sheet.receiveShadow = true;
  mid.add(sheet);
  const combs = {};
  let combNow = null,
    cells = []; // the cells of the comb as it looks now, one group a side
  function wear(kind) {
    if (combNow === kind) return;
    combs[kind] ??= kind === 'mite' ? (combs.ok ??= combCells(kit, 'ok')) : combCells(kit, kind);
    for (const c of combs[kind]) if (!c.parent) mid.add(c);
    for (const list of Object.values(combs)) for (const c of list) c.visible = list === combs[kind];
    combNow = kind;
    cells = combs[kind];
  }
  wear(comb);

  // ---- the lamps glow
  const halo = new SpriteMaterial({ map: glowPicture(), color: LAMP[state], opacity: 0.95, ...GLOW }),
    far = new Sprite(halo),
    near = new Sprite(halo),
    shine = new PointLight(LAMP[state], 0.02, 0.6, 2);
  const lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone(),
    lampIn = new Vector3(z.rec[0] + 0.006, z.recZ + 0.006, -0.019);
  far.scale.setScalar(0.075);
  far.position.copy(lampAt).x += 0.008;
  shine.position.copy(lampAt).x += 0.05;
  near.scale.setScalar(0.034);
  near.position.copy(lampIn);
  hive.add(far, shine);
  mid.add(near);

  // ---- views. The middle comb looks along ``yaw`` once it is out.
  const out = (open) => {
    const b = ease(smooth(0.18, 1, open));
    mid.position.set(slotX + OUT.side * b, z.hang + OUT.up * b, OUT.back * b);
    mid.rotation.y = OUT.turn * b;
    mid.updateMatrixWorld(true);
    return b;
  };
  const face = z.combT / 2 + 0.0004,
    REST = { u: 0.058, v: z.combZ - 0.018 },
    atComb = (x, y, u) => {
      out(1);
      return mid.localToWorld(new Vector3(x, y, u));
    };
  const spot = (u, v, w, h, turn = 0, el = 0.12) => ({
    at: atComb(face, z.combZ + v, u),
    az: yaw + turn,
    el,
    fov: 24,
    w,
    h,
    light: Math.max(0.075, w * 0.75),
    open: 1,
  });
  const views = {
    comb: () => spot(0, 0.012, 0.47, 0.262, 0.1, 0.1),
    eggs: () => spot(NEST.u, NEST.v, 0.062, 0.041, 0.1, 0.16),
    cells: () => spot(ROYAL[0][0] - 0.004, ROYAL[0][1] - 0.02, 0.098, 0.066, -0.42, 0.1),
    caps: () => spot(CAPS.u, CAPS.v + 0.004, 0.078, 0.052, 0.22, 0.2),
    closed: () => ({ at: B.set(0, z.boxZ + 0.052, 0.015).clone(), az: 0.7, el: 0.27, fov: 24, w: 0.88, h: 0.8, light: 0.62, open: 0 }),
    open: () => ({ at: B.set(-0.005, 0.432, 0).clone(), az: 0.665, el: 0.27, fov: 27, w: 0.84, h: 1.15, light: 0.7, open: 1 }),
    recorder: () => ({ at: atComb(face, z.recZ - 0.01, -0.004), az: yaw + 0.3, el: 0.16, fov: 24, w: 0.185, h: 0.128, light: 0.15, open: 1 }),
    queen: () => ({ at: atComb(face, REST.v, REST.u), az: yaw - 0.12, el: 0.24, fov: 24, w: 0.088, h: 0.06, light: 0.075, open: 1 }),
    door: () => ({ at: B.set(0.01, z.boxZ + 0.012, z.L / 2).clone(), az: 0.46, el: 0.2, fov: 25, w: 0.5, h: 0.3, light: 0.36, open: 0 }),
  };

  // ---- bees on the comb. They live in the frame's own plane: u along it, v up it; heading 0 is up.
  const stage = openStage(host, { views, view, safe, pointer, update }),
    { touch, still, camera } = stage;
  stage.scene.add(hive, pool(1.9, [1, 0.91, 0.8], 0.16));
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
  const mites = new InstancedMesh(new SphereGeometry(1, 14, 10), new MeshStandardMaterial({ color: '#7a2410', roughness: 0.22 }), 60);
  mites.frustumCulled = false;
  mites.count = 0;
  mid.add(mites);
  const LIM = { u: z.combL / 2 - 0.008, lo: z.combZ - z.combH / 2 + 0.008, hi: z.combZ + z.combH / 2 - 0.008 },
    court = 9,
    walkers = [],
    // nobody walks over the recorder; in the inspection the places to look at stay clear as well
    taken = (u, v) =>
      (Math.abs(u) < 0.043 && v > LIM.hi - 0.052) ||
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
      if (Math.abs(u) > LIM.u || v < LIM.lo || v > LIM.hi || taken(u, v)) b.a += (2.2 + Math.random()) * Math.min(1, dt * 6);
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
    mid.worldToLocal(eye.copy(camera.position));
    const px = (d) => (0.0125 * stage.size[1]) / (2 * d * Math.tan((camera.fov * Math.PI) / 360)),
      row = []; // px: how long a bee is on the canvas
    for (const b of walkers) if (b.f * eye.x > -0.002) row.push([Math.hypot(eye.x - b.f * face, eye.y - b.v, eye.z - b.u), b]);
    row.sort((p, q) => p[0] - q[0]);
    let ridden = 0;
    for (const [d, b] of row) {
      const m = stand(b, b.f, b.size),
        l = px(d);
      if (combNow === 'mite' && b.rider && ridden < mites.instanceMatrix.count)
        mites.setMatrixAt(ridden++, N.copy(m).multiply(R.makeTranslation(...b.rider).multiply(R2.makeScale(0.82, 0.3, 0.58))));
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
      x: (slots[Math.floor(rnd() * 9)] - 4.5) * z.gap + (rnd() - 0.5) * 0.014,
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
    const near = full.door && stage.cam.h < 0.4;
    for (const b of idle) {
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
          .setPosition(b.x, b.bar ? z.hang + 0.0002 : board, b.z),
        b.phase,
        goes ? 1 : 0,
      );
    }
    about.end();
    full.door?.end();
    air.begin();
    fliers.forEach((b, i) => {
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
  let drawn = -1;
  function wire(open) {
    if (Math.abs(open - drawn) < 0.0005) return;
    drawn = open;
    const p = (x, y, u) => mid.localToWorld(new Vector3(x, y, u)),
      zz = lampAt.z - 0.022 + 0.022,
      edge = new Vector3(z.W / 2 + 0.0012, z.topZ + 0.0016, zz),
      bar = p(0.004, 0.001, -0.232);
    const pts = [
      p(0.004, -0.004, -0.016),
      p(0.011, 0.0012, -0.05),
      bar,
      bar
        .clone()
        .lerp(edge, 0.45)
        .add(new Vector3(0, -0.08 * open, -0.05 * open)),
      edge.clone().add(new Vector3(-0.03, 0.001 + 0.004 * open, 0)),
      edge,
      new Vector3(z.W / 2 + 0.006, z.topZ - 0.012, zz),
      new Vector3(z.W / 2 + 0.0135, lampAt.y + 0.033, zz),
    ];
    lead.geometry.dispose();
    lead.geometry = new TubeGeometry(new CatmullRomCurve3(pts, false, 'centripetal'), 90, 0.0014, 8);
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
      recorder: [mid, new Vector3(face, z.recZ - 0.02, 0.018)], // under the holes of the microphone
      queen: [mid, null],
      lamp: [hive, new Vector3(lampAt.x - 0.006, lampAt.y + 0.031, lampAt.z - 0.04)],
      door: [hive, new Vector3(0.05, z.boxZ - 0.012, z.L / 2 + 0.004)],
      frame: [mid, new Vector3(face, z.combZ - 0.075, 0.17)],
      eggs: [mid, new Vector3(face, z.combZ + NEST.v, NEST.u)],
      cells: [mid, new Vector3(face + 0.008, z.combZ + ROYAL[0][1] - 0.012, ROYAL[0][0])],
      caps: [mid, new Vector3(face, z.combZ + CAPS.v, CAPS.u)],
      lid: [cover, new Vector3(0.12, z.topZ + 0.03, z.L / 2 + 0.02)],
    };
  function update(dt, now, cam) {
    const a = ease(smooth(0, 0.62, cam.open));
    cover.position.set(-0.06 * a, 0.415 * a, -0.14 * a);
    cover.rotation.set(-0.3 * a, 0, 0.05 * a);
    inner.position.set(0, 0.335 * a, -0.05 * a);
    inner.rotation.x = -0.1 * a;
    out(cam.open);
    wire(cam.open);
    inBox.visible = cam.open > 0.01;
    for (const g of [cover, inner])
      for (const m of g.isGroup ? g.children.flatMap((c) => (c.isGroup ? c.children : [c])) : [g]) m.castShadow = cam.h > 0.35;
    if (stage?.playing !== false && !still) {
      step(dt);
      outside(dt, cam.open);
    } else outside(0, cam.open);
    onComb();
    ripple(dt);
    lampNow.lerp(lampGoal, still ? 1 : 1 - Math.exp(-dt * 5));
    mat.lamp.emissive.copy(lampNow);
    halo.color.copy(lampNow);
    shine.color.copy(lampNow);
    const p = still ? 1 : 1 + 0.16 * Math.sin(now / 420);
    mat.lamp.emissiveIntensity = 2.6 * p;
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
        left = want === 'left' || k === 'recorder' ? x > room : x + room > stage.size[0] && x > stage.size[0] / 2,
        side = want === 'under' ? want : k === 'queen' && !closeUp && y > 130 ? 'top' : left ? 'left' : 'right';
      if (el.dataset.side !== side) el.dataset.side = side;
      el.toggleAttribute('data-out', stage.moving || !front || x < 0 || y < 0 || x > stage.size[0] || y > stage.size[1]);
    }
  });
  for (let i = 0; i < 90; i++) step(0.05);
  loadBees(base, tag).then((p) => {
    full.worker = new Swarm(p.worker, bee, touch ? 14 : 30).addTo(mid);
    full.queen = new Swarm(p.queen, bee, 1).addTo(mid);
    full.door = new Swarm(p.worker, bee, 17).addTo(hive);
    stage.wake();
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
      clearOut();
      queen.want = k !== 'lost';
      wish = k === 'lost' ? 1 : 0.15;
      if (still) {
        unrest = wish;
        queen.here = queen.want ? 1 : 0;
        for (let i = 0; i < 60; i++) step(0.05);
      }
      stage.wake();
    },
    /** The sound the page is playing now: how loud (0 to 1), and whether it is the marked place. */
    hear(level, hot = false, lamp = 'ok') {
      loudGoal = clamp(level, 0, 1);
      waveGoal.set(hot ? LAMP.alarm : LAMP[lamp]);
      stage.wake();
    },
    ready: loadBees(base, tag),
  });
}

/** What every cell holds for one look of the comb. The plan of the healthy comb comes from the model; the other two are drawn from it. */
function contents(kit, look) {
  const r = seeded(look === 'sick' ? 77 : 41),
    out = [];
  for (const [x, y, up, kind, chance] of kit.plan.cells) {
    const u = -y / 1e5,
      v = up / 1e5 - kit.size.combZ,
      c = [x / 1e5, up / 1e5, u, chance / 99],
      nest = kind === 1 || kind === 5 || kind === 0,
      far = Math.hypot(u - NEST.u, (v - NEST.v) * 1.12) + 0.0022 * (r() - 0.5),
      q = r();
    let k = { 0: 'open', 1: 'brood', 2: 'honey', 3: 'nectar', 4: 'pollen', 5: 'larva' }[kind];
    if (nest && look === 'ok') {
      // she lays outwards from the middle: eggs, then larvae, then caps
      if (far < NEST.r) k = q < 0.95 ? 'egg' : 'open';
      else if (far < NEST.r + 0.011) k = q < 0.94 ? 'larva' : 'open';
      else if (k === 'open') k = q < 0.5 ? 'egg' : 'larva';
    }
    if (nest && look === 'lost') {
      if (far < NEST.r + 0.011) k = q < 0.12 ? 'nectar' : 'open';
      else if (k === 'larva') k = 'open';
      else if (k === 'brood' && q < 0.13) k = 'open';
    }
    if (nest && look === 'sick') {
      if (far < NEST.r) k = q < 0.5 ? 'egg' : 'open';
      else if (k === 'larva') k = q < 0.55 ? 'rotten' : 'larva';
      else if (k === 'brood') k = q < 0.17 ? 'open' : q < 0.31 ? 'rotten' : q < 0.44 ? 'sunken' : q < 0.55 ? 'holed' : 'brood';
    }
    out.push([k, c]);
  }
  return out;
}
let looks = null;
function cellLooks(kit) {
  if (looks) return looks;
  const wax = (o) => {
    const m = new MeshStandardMaterial({ vertexColors: true, roughness: 0.52, ...o });
    m.onBeforeCompile = (s) => {
      s.fragmentShader = s.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * diffuseColor.rgb * 0.12;',
      );
    };
    m.customProgramCacheKey = () => 'wax';
    return m;
  }; // light seeps through wax
  const R = 5.35e-3 / Math.sqrt(3),
    dish = () => {
      // a cap that has sunk: the rim of the healthy one, a dark hollow in the middle
      const rings = [
          [R, -0.0003, [0.36, 0.23, 0.09], 1],
          [R * 0.9, -0.0001, [0.3, 0.16, 0.06], 0.75],
          [R * 0.62, -0.0007, [0.17, 0.08, 0.03], 0.2],
          [R * 0.3, -0.0013, [0.1, 0.045, 0.018], 0],
        ],
        p = [],
        c = [],
        f = [],
        n = 12;
      for (const [q, x, col, square] of rings)
        for (let k = 0; k < n; k++) {
          const t = (Math.PI / 6) * k,
            edge = k % 2 ? q * (Math.cos(Math.PI / 6) * square + 1 - square) : q,
            w = q * (1 - square) + edge * square;
          p.push(x, w * Math.cos(t), w * Math.sin(t));
          c.push(...col);
        }
      p.push(-0.0015, 0, 0);
      c.push(0.08, 0.035, 0.014);
      for (let i = 0; i < rings.length - 1; i++)
        for (let k = 0; k < n; k++) {
          const j = (k + 1) % n;
          f.push(i * n + k, i * n + j, (i + 1) * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k);
        }
      const e = (rings.length - 1) * n;
      for (let k = 0; k < n; k++) f.push(e + k, e + ((k + 1) % n), e + n);
      const g = new BufferGeometry()
        .setAttribute('position', new Float32BufferAttribute(p, 3))
        .setAttribute('color', new Float32BufferAttribute(c, 3));
      g.setIndex(f);
      g.computeVertexNormals();
      return g;
    };
  const plain = wax(),
    sunken = dish(),
    g = (n) => kit.parts[n][0].geometry;
  // name: [geometry, material, how deep, the cell round it]
  looks = {
    open: [g('cell_open'), plain, 0],
    brood: [g('cell_brood'), plain, 0],
    honey: [g('cell_honey'), wax({ roughness: 0.4 }), 0],
    larva: [g('cell_larva'), new MeshStandardMaterial({ vertexColors: true, roughness: 0.25 }), -0.0066, 'open'],
    nectar: [
      g('cell_fill'),
      new MeshStandardMaterial({ color: '#8a4306', roughness: 0.06, emissive: '#3a1500', emissiveIntensity: 0.5 }),
      -0.003,
      'open',
    ],
    pollen: [g('cell_fill'), new MeshStandardMaterial({ roughness: 0.95 }), -0.0024, 'open'],
    egg: [
      new CapsuleGeometry(0.0002, 0.0012, 4, 8),
      new MeshStandardMaterial({ color: '#fbf8ef', roughness: 0.35, emissive: '#6a6456', emissiveIntensity: 0.5 }),
      -0.0082,
      'open',
    ],
    rotten: [g('cell_larva'), new MeshStandardMaterial({ roughness: 0.3 }), -0.0066, 'open'],
    sunken: [sunken, wax({ roughness: 0.3 }), 0],
    holed: [sunken, wax({ roughness: 0.3 }), 0],
    hole: [new CircleGeometry(0.0009, 9).rotateY(Math.PI / 2), new MeshBasicMaterial({ color: '#050302' }), -0.00118],
  };
  return looks;
}
function combCells(kit, look = 'ok') {
  // every cell of the middle comb, on both faces
  const L = cellLooks(kit),
    dust = ['#c98a2a', '#b0591a', '#8a4a1c', '#d3a03c'],
    ill = ['#d8c06a', '#c79a45', '#9a6a2c', '#5d3818'],
    tone = new Color(),
    lists = {};
  for (const [k, c] of contents(kit, look)) {
    (lists[k] ??= []).push(c);
    if (L[k][3]) (lists[L[k][3]] ??= []).push(c);
    if (k === 'holed') (lists.hole ??= []).push(c);
  }
  const E = new Matrix4();
  return [0, Math.PI].map((side) => {
    const g = new Group();
    for (const [name, list] of Object.entries(lists)) {
      const [geometry, material, deep] = L[name],
        m = new InstancedMesh(geometry, material, list.length);
      m.receiveShadow = true;
      m.frustumCulled = false;
      g.add(m);
      list.forEach(([x, y, u, r], i) => {
        M.makeRotationY(side).multiply(N.makeTranslation(x + deep, y, u));
        if (name === 'larva' || name === 'rotten') M.multiply(N.makeRotationX(r * TAU));
        if (name === 'rotten') M.multiply(N.makeScale(0.6, 1.12, 0.92)); // slumped against the wall
        if (name === 'egg') {
          // one egg a cell, glued to the floor by its end, leaning more each day
          const lean = 0.5 + 0.95 * ((r * 7.3) % 1);
          M.multiply(N.makeRotationX(r * TAU))
            .multiply(E.makeRotationZ(-Math.PI / 2 + lean))
            .multiply(N.makeTranslation(0, 0.0007, 0));
        }
        if (name === 'hole')
          M.multiply(N.makeTranslation(0, 0.0004 * (r - 0.5), 0.0006 * (((r * 5) % 1) - 0.5))).multiply(N.makeScale(1, 0.7 + 0.6 * r, 0.9));
        m.setMatrixAt(i, M);
        m.setColorAt(
          i,
          name === 'pollen'
            ? tone.set(dust[Math.floor(r * 3.99)])
            : name === 'rotten'
              ? tone.set(ill[Math.floor(((r * 11.7) % 1) * 3.99)])
              : name === 'brood'
                ? tone.setRGB(1, 0.98, 0.94).multiplyScalar(0.66 + 0.42 * r + 0.13 * Math.sin(u * 41 + 1) * Math.sin(y * 57))
                : name === 'egg' || name === 'hole'
                  ? tone.setScalar(1)
                  : tone.setScalar(0.84 + 0.28 * r),
        );
      });
    }
    if (look === 'lost' && !side) for (const q of ROYAL) g.add(queenCell(kit, ...q));
    return g;
  });
}
/** A queen cell: wax the size and shape of a peanut, hanging down from the face of the comb. */
function queenCell(kit, u, v, size) {
  const line = [
      [0.0001, 0],
      [0.0046, -0.0004],
      [0.0059, -0.003],
      [0.0061, -0.0075],
      [0.0056, -0.0125],
      [0.0047, -0.0175],
      [0.0036, -0.0215],
      [0.002, -0.0243],
      [0.0001, -0.0252],
    ],
    curve = new CatmullRomCurve3(line.map(([x, y]) => new Vector3(x, y, 0))),
    g = new LatheGeometry(
      curve
        .getPoints(64)
        .reverse() // from the tip up, so that its outside faces out
        .map((q) => new Vector2(Math.max(q.x, 0.00005), q.y)),
      48,
    ),
    p = g.attributes.position,
    colour = [];
  for (let i = 0; i < p.count; i++) {
    // dimpled like the shell of a peanut: rows of hollows, each row a half step on
    const x = p.getX(i),
      y = p.getY(i),
      z = p.getZ(i),
      a = Math.atan2(z, x),
      row = -y / 0.0027,
      pit = Math.max(0, Math.cos(a * 9 + (Math.floor(row) % 2) * Math.PI)) * Math.max(0, Math.sin((row % 1) * Math.PI)),
      k = 1 - 0.115 * pit;
    p.setXYZ(i, x * k, y, z * k);
    const t = 0.82 + 0.3 * (1 - pit) - 0.12 * (-y / 0.025);
    colour.push(0.55 * t, 0.33 * t, 0.125 * t);
  }
  g.setAttribute('color', new Float32BufferAttribute(colour, 3));
  g.computeVertexNormals();
  const wax = new MeshStandardMaterial({ vertexColors: true, roughness: 0.62 }),
    body = new Mesh(g, wax),
    foot = new Mesh(new SphereGeometry(0.0074, 24, 16), new MeshStandardMaterial({ color: '#b98d55', roughness: 0.62 })),
    all = new Group();
  body.position.x = 0.0052;
  foot.scale.set(0.9, 0.55, 0.98);
  foot.position.set(0.0016, -0.0022, 0);
  for (const m of [body, foot]) m.castShadow = m.receiveShadow = true;
  all.add(body, foot);
  all.scale.setScalar(size);
  all.position.set(kit.size.combT / 2, kit.size.combZ + v, u);
  return all;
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
  const g = new BufferGeometry().setAttribute('position', new Float32BufferAttribute(p, 3)).setAttribute('color', new Float32BufferAttribute(c, 3)),
    m = new InstancedMesh(g, new MeshBasicMaterial({ vertexColors: true, opacity: 0.5, side: DoubleSide, ...GLOW }), count);
  m.frustumCulled = false;
  return m;
}
