// The work that follows a finding, with two hands at it: one scene for each step of web/static/acts.js that words alone leave in doubt. The page shows its
// picture (stills.py) in the sheet, and the scene itself when the picture is pressed. The keeper stands on the side of +x, as at the hive.
import {
  BoxGeometry,
  BufferGeometry,
  CanvasTexture,
  CatmullRomCurve3,
  CircleGeometry,
  Color,
  CylinderGeometry,
  DoubleSide,
  Group,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  PlaneGeometry,
  Quaternion,
  RepeatWrapping,
  SphereGeometry,
  SRGBColorSpace,
  TubeGeometry,
  Vector2,
  Vector3,
} from 'three';
import { CAPS } from './hive/comb.js';
import { GRIPS, aim, mountHands } from './hive/hands.js';
import { lead } from './hive/lead.js';
import { middleFrame } from './hive/middle.js';
import { arrow } from './hive/tools.js';
import {
  LAMP,
  Swarm,
  TAU,
  beeMaterials,
  clamp,
  ease,
  hiveMaterials,
  lerp,
  loadBees,
  loadHands,
  loadKit,
  newHole,
  piece,
  seeded,
  smooth,
} from './kit.js';
import { coarse, openStage, pool } from './stage.js';

const V = new Vector3();
// what only these pictures hold: a hand hold of a box, the fingers curled into it from below
Object.assign(GRIPS, {
  hold: [
    [0.5, 0.9, 0.5, 0.5, 0.9, 0.5, 0.5, 0.95, 0.5, 0.5, 1, 0.5],
    [0.12, -0.82, -0.04, -0.15, -0.04, -0.23, -0.25, -0.02, -0.23],
    [-0.018, -0.082, 0.002],
  ].flat(),
  // a jar as wide as a palm, the thumb on its other side
  jar: [
    [0.42, 0.62, 0.42, 0.42, 0.64, 0.42, 0.42, 0.66, 0.44, 0.44, 0.7, 0.46],
    [-0.5, 0.75, 0.35, 0.45, 0.05, -0.2, 0.1, 0.05, 0.05],
    [-0.036, -0.062, 0.0],
  ].flat(),
});

/** A box with its frames, open above. ``legs``: it stands on its floor and its stand; ``bars``: the places that hold a frame; ``aside``: how far one is moved over. */
function openBox({
  kit,
  legs = true,
  floor = legs,
  wired = legs,
  bars = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
  aside = () => 0,
}) {
  const z = kit.size,
    hole = newHole(),
    mat = hiveMaterials(kit, hole),
    g = new Group();
  if (legs) hole.uTop.value = z.topZ; // it is dark between the frames
  hole.uHalf.value.set(z.W / 2 - 0.018, z.H / 2 + 0.0005, z.L / 2 - 0.018);
  for (const n of [...(floor ? ['floor'] : []), 'box', ...(legs ? ['stand', 'side_box', 'side_lamp'] : [])])
    g.add(piece(kit, mat, n, n !== 'side_lamp'));
  mat.lamp.emissive.set(LAMP.ok);
  if (wired) {
    const inside = new Group(); // where the comb with the microphone hangs
    inside.position.set(0.5 * z.gap, z.hang, 0);
    g.add(inside);
    inside.updateMatrixWorld(true);
    lead({ hive: g, mid: inside, z, lampAt: kit.parts.side_lamp[0].geometry.boundingSphere.center, inHands: true })(0);
  }
  for (const name of ['frame', 'comb'])
    for (const p of kit.parts[name]) {
      const m = new InstancedMesh(p.geometry, mat[p.material], bars.length);
      m.castShadow = name === 'frame';
      m.receiveShadow = true;
      bars.forEach((i, k) => {
        m.setMatrixAt(
          k,
          new Matrix4().makeRotationY(i % 2 ? Math.PI : 0).setPosition((i - 4.5) * z.gap + aside(i), z.hang, 0),
        );
        m.setColorAt(k, new Color().setScalar(0.92 + 0.06 * (i % 3)));
      });
      g.add(m);
    }
  return g;
}

/** A page of a newspaper, seen from too far to be read: a head, columns, two pictures; and the cuts that the keeper has made in it. */
function newsprint() {
  const c = document.createElement('canvas'),
    [w, h] = [1536, 1280],
    r = seeded(31);
  c.width = w;
  c.height = h;
  const g = c.getContext('2d');
  g.fillStyle = '#e4dfd2';
  g.fillRect(0, 0, w, h);
  for (let page = 0; page < 2; page++) {
    const x0 = 48 + page * 750,
      wide = 690;
    g.fillStyle = '#6a665e';
    g.fillRect(x0, 60, wide, 5);
    g.fillRect(x0, 74, wide * (page ? 0.72 : 0.9), page ? 34 : 60);
    g.fillRect(x0, page ? 128 : 154, wide, 2);
    const columns = 4,
      gap = 20,
      one = (wide - gap * (columns - 1)) / columns;
    for (let k = 0; k < columns; k++) {
      let y = page ? 150 : 176;
      while (y < h - 70) {
        if (r() < 0.05 && y < h - 260) {
          g.fillStyle = '#b3aea2';
          g.fillRect(x0 + k * (one + gap), y, one, 96);
          y += 112;
        } else if (r() < 0.045) {
          g.fillStyle = '#7d786f';
          g.fillRect(x0 + k * (one + gap), y, one * (0.6 + 0.4 * r()), 13);
          y += 26;
        }
        g.fillStyle = '#aaa59a';
        g.fillRect(x0 + k * (one + gap), y, one * (r() < 0.12 ? 0.3 + 0.5 * r() : 0.97), 4.4);
        y += 11.5;
      }
    }
  }
  // the cuts: four fingers long, a few of them, their edges lifted a little
  for (const [x, y, a] of [
    [430, 420, 0.1],
    [900, 330, -0.14],
    [640, 720, 0.05],
    [1120, 690, 0.16],
    [880, 980, -0.08],
  ]) {
    g.save();
    g.translate(x, y);
    g.rotate(a);
    g.fillStyle = 'rgba(255,254,248,1)';
    g.fillRect(-140, -21, 280, 9);
    g.fillStyle = '#120d08';
    g.beginPath();
    g.ellipse(0, 0, 138, 12.5, 0, 0, 7);
    g.fill();
    g.restore();
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 16;
  return t;
}

/** How far something has come between two moments of a work, slow at both ends. ``k``: how much of the work is done. */
const gone = (k, a, b) => ease(clamp((k - a) / (b - a), 0, 1));

/*
  Each work gives { want, view, pose, rest, lasts, arrows, ready }:
    want    which hand holds what (hands.js); ``free``: from which moment on both have let go
    pose    (k, seconds) puts everything where it is when k of the work is done
    rest    the moment that its picture shows
    after   where the camera goes when ``turns`` of the work is done
    lasts   seconds from beginning to end
*/
const WORK = {
  /** Two colonies are joined: a newspaper over the frames of the one with a queen, a few cuts in it, and the box of the other set on top. */
  paper({ kit, room }) {
    const z = kit.size,
      low = openBox({ kit }),
      high = openBox({ kit, legs: false }),
      [wide, long] = [0.45, 0.545],
      sheet = new Mesh(
        new PlaneGeometry(long, wide, 90, 76).rotateX(-Math.PI / 2).rotateY(Math.PI / 2),
        new MeshStandardMaterial({ map: newsprint(), roughness: 0.92, side: DoubleSide }),
      ),
      at = sheet.geometry.attributes.position;
    for (let i = 0; i < at.count; i++) {
      const [x, u] = [at.getX(i), at.getZ(i)],
        over = Math.max(0, Math.abs(x) - z.W / 2 + 0.004, Math.abs(u) - z.L / 2 + 0.004);
      at.setY(
        i,
        0.0016 +
          0.0009 * Math.sin(x * 61 + u * 13) * Math.sin(u * 37 - x * 9) +
          0.0008 * Math.sin(x * 23 - u * 51) -
          9 * over * over -
          0.3 * over,
      );
    }
    sheet.geometry.computeVertexNormals();
    sheet.castShadow = sheet.receiveShadow = true;
    sheet.position.set(0.002, z.topZ + 0.001, 0.003);
    sheet.rotation.y = 0.02;
    high.rotation.y = Math.PI; // the side that carried a recorder is turned away
    room.add(low, high, sheet, pool(1.9, [1, 0.91, 0.8], 0.16));
    const end = (s) => (o) => {
        o.at.set(-0.01, z.boxZ + z.H * 0.7 - 0.004, -s * (z.L / 2 - 0.004)).applyMatrix4(high.matrixWorld);
        o.from = o.to = 'hold';
        aim(
          new Vector3(0, 1, 0).applyQuaternion(high.quaternion),
          new Vector3(-1, 0, 0).applyQuaternion(high.quaternion),
          o.q,
        );
        o.arm.set(0.75, -0.55, s * 0.62);
      },
      down = arrow([
        [0.3, 0.86, 0],
        [0.3, 0.74, 0],
        [0.3, 0.6, 0],
      ]);
    room.add(down);
    return {
      want: { right: end(-1), left: end(1) },
      free: 0.92,
      arrows: [down],
      lasts: 3.6,
      pose(k) {
        const t = gone(k, 0.12, 0.8);
        high.position.set(lerp(-0.07, 0, t), z.H + lerp(0.115, 0.0035, t), 0);
        high.rotation.z = lerp(-0.2, 0, gone(k, 0.12, 0.62));
        high.updateMatrixWorld(true);
      },
      view: { at: V.set(0, 0.545, 0).clone(), az: 0.98, el: 0.42, fov: 24, w: 1.0, h: 0.63, light: 0.8 },
    };
  },

  /** A frame with eggs from a healthy hive goes into the middle of the one that lost its queen; a mark on its top bar tells it from the others. */
  eggs({ kit, room }) {
    const z = kit.size,
      mat = hiveMaterials(kit, newHole()),
      open = openBox({ kit, bars: [0, 1, 2, 3, 6, 7, 8, 9], aside: (i) => (i > 5 ? -0.012 : 0) }),
      given = new Group(),
      ink = new MeshStandardMaterial({ color: '#1f5fd0', roughness: 0.5 });
    given.add(piece(kit, mat, 'frame'), piece(kit, mat, 'comb'));
    for (const a of [-1, 1]) {
      const stroke = new Mesh(new BoxGeometry(0.0052, 0.0005, 0.046), ink);
      stroke.position.set(0, 0.0003, 0.02);
      stroke.rotation.y = a * 0.5;
      given.add(stroke);
    }
    room.add(open, given, pool(1.9, [1, 0.91, 0.8], 0.16));
    const face = new Vector3(1, 0, 0),
      up = new Vector3(0, 1, 0),
      end = (s) => (o) => {
        o.at.set(0, -0.0048, s * 0.2328).add(given.position);
        o.from = o.to = 'lug';
        aim(face.clone().negate(), up, o.q);
        o.arm.set(0.42, -0.2, s * 1.15);
      },
      down = arrow([
        [0.12, 0.78, -0.12],
        [0.12, 0.7, -0.12],
        [0.12, 0.6, -0.12],
      ]);
    room.add(down);
    return {
      want: { right: end(-1), left: end(1) },
      free: 0.9,
      arrows: [down],
      lasts: 3.4,
      pose(k) {
        given.position.set(0.004, z.hang + lerp(0.165, 0, gone(k, 0.12, 0.82)), 0);
      },
      view: { at: V.set(0.01, 0.535, 0).clone(), az: 1.2, el: 0.56, fov: 24, w: 0.86, h: 0.54, light: 0.7 },
    };
  },

  /** A queen in a small cage, wedged between two combs, with its wire cloth towards the bees. */
  cage({ kit, room, base, tag }) {
    const z = kit.size,
      open = openBox({ kit, wired: false, aside: (i) => (i >= 5 ? 0.016 + (i > 5 ? 0.002 : 0) : 0) }),
      cage = new Group(),
      wood = new MeshStandardMaterial({ map: kit.wood, normalMap: kit.woodN, color: '#e8c79a', roughness: 0.7 }),
      cloth = wireCloth(),
      [w, h, t] = [0.034, 0.086, 0.0165]; // as wide as three fingers are thick, and a match box long
    for (const [x, y, a, b] of [
      [0, h / 2 - 0.004, w, 0.008],
      [0, -h / 2 + 0.009, w, 0.018],
      [-w / 2 + 0.003, 0, 0.006, h],
      [w / 2 - 0.003, 0, 0.006, h],
    ]) {
      const m = new Mesh(new BoxGeometry(t, b, a), wood);
      m.position.set(0, y, x);
      m.castShadow = m.receiveShadow = true;
      cage.add(m);
    }
    for (const s of [-1, 1]) {
      const net = new Mesh(new PlaneGeometry(w - 0.006, h - 0.02), cloth);
      net.rotation.y = (s * Math.PI) / 2;
      net.position.set(s * (t / 2 - 0.0006), 0.004, 0);
      cage.add(net);
    }
    const hang = z.hang + 0.014;
    cage.position.set(0.5 * z.gap + 0.0005, hang, 0.03);
    room.add(open, cage, pool(1.9, [1, 0.91, 0.8], 0.16));
    const ready = loadBees(base, tag).then((p) => {
      const full = new Swarm(p.queen, beeMaterials(kit), 1).addTo(cage);
      full.begin();
      full.put(
        new Matrix4()
          .makeRotationX(-Math.PI / 2)
          .multiply(new Matrix4().makeRotationZ(-Math.PI / 2))
          .scale(V.setScalar(0.00104))
          .setPosition(-0.002, 0.004, 0),
      );
      full.end();
    });
    return {
      ready,
      free: 0.88,
      lasts: 3.2,
      rest: 0.42,
      pose(k) {
        cage.position.y = hang + lerp(0.046, -0.05, gone(k, 0.05, 0.8)); // until its top is level with the bars
      },
      want: {
        right: (o) => {
          o.at.set(0, h / 2 - 0.002, -0.004).add(cage.position);
          o.from = o.to = 'pinch';
          aim(new Vector3(-0.35, -0.9, 0.2), new Vector3(0.2, 0, 1), o.q);
          o.arm.set(0.6, 0.85, -0.5);
        },
      },
      view: {
        at: V.copy(cage.position)
          .add(new Vector3(0, 0.022, 0))
          .clone(),
        az: 1.28,
        el: 0.52,
        fov: 24,
        w: 0.215,
        h: 0.134,
        light: 0.3,
      },
    };
  },

  /** The test with a stick: put into a dead larva, turned and drawn out slowly. A thread longer than two and a half centimetres means the bad kind. */
  rope({ kit, room }) {
    const mat = hiveMaterials(kit, newHole()),
      middle = middleFrame({ kit, mat, slotX: 0, comb: 'sick', closeUp: true }),
      { mid } = middle,
      z = kit.size,
      face = z.combT / 2;
    mid.position.set(0, 0.4, 0);
    mid.updateMatrixWorld(true);
    room.add(mid);
    const root = new Vector3(face - 0.004, 0.4 + z.combZ + CAPS.v - 0.004, CAPS.u + 0.002),
      end = root.clone().add(new Vector3(0.042, 0.004, 0.004)), // as far as the stick is drawn out
      tip = new Vector3(),
      hold = new Vector3(),
      eye = new Vector3(),
      way = new Vector3(0.86, 0.34, 0.2).normalize(),
      stick = new Mesh(
        new CylinderGeometry(0.0012, 0.0012, 0.1, 12),
        new MeshStandardMaterial({ map: kit.wood, color: '#ffe3b8', roughness: 0.8 }),
      ),
      slime = new MeshPhysicalMaterial({
        color: '#6b3a14',
        roughness: 0.14,
        clearcoat: 1,
        clearcoatRoughness: 0.1,
        emissive: '#1a0b02',
      }),
      string = new Mesh(new BufferGeometry(), slime),
      drop = new Mesh(new SphereGeometry(0.0017, 20, 14), slime);
    stick.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), way);
    drop.quaternion.copy(stick.quaternion);
    drop.scale.set(1, 1.5, 1);
    stick.castShadow = string.castShadow = drop.castShadow = true;
    string.frustumCulled = false;
    room.add(stick, string, drop);
    /** The thread between the cell and the stick: thick at both ends, hanging a little, thinner the further it is drawn. */
    function thread(far) {
      const at = (t, low) =>
          root
            .clone()
            .lerp(tip, t)
            .add(new Vector3(0, -low * far, 0)),
        line = new CatmullRomCurve3([root, at(0.35, 0.0016), at(0.75, 0.0012), tip]),
        g = new TubeGeometry(line, 60, 0.0016, 12),
        p = g.attributes.position,
        c = new Vector3();
      for (let i = 0; i <= 60; i++) {
        line.getPointAt(i / 60, c);
        const k = lerp(0.8, 0.24, far) + 1.5 * Math.exp(-i / 5) + 1.15 * Math.exp(-(60 - i) / 5);
        for (let n = 0; n <= 12; n++) {
          const q = i * 13 + n;
          V.fromBufferAttribute(p, q).sub(c).multiplyScalar(k).add(c);
          p.setXYZ(q, V.x, V.y, V.z);
        }
      }
      g.computeVertexNormals();
      string.geometry.dispose();
      string.geometry = g;
    }
    let drawn = -1;
    return {
      lasts: 5.5,
      rest: 1,
      pose(k) {
        // stirred in the cell first, then drawn out as slowly as the text says
        const far = lerp(0.1, 1, gone(k, 0.28, 1)),
          stir = 0.0011 * smooth(0.3, 0.22, k);
        tip.lerpVectors(root, end, far);
        tip.y += stir * Math.sin(k * 95);
        tip.z += stir * Math.cos(k * 95);
        stick.position.copy(tip).addScaledVector(way, 0.0475);
        drop.position.copy(tip);
        hold.copy(tip).addScaledVector(way, 0.054);
        if (k !== drawn) thread(far);
        drawn = k;
      },
      want: {
        right: (o) => {
          o.at.copy(hold);
          o.from = o.to = 'pinch';
          aim(new Vector3(-0.85, -0.1, -0.3), new Vector3(0, 0.95, -0.1), o.q);
          o.arm.set(0.95, -0.1, 0.25);
        },
      },
      run(stage) {
        mid.worldToLocal(eye.copy(stage?.camera.position || V.set(1, 1, 0)));
        middle.near(eye, 20);
        middle.sharpen([CAPS.u, CAPS.v, 0.12], false, [640, 400]);
      },
      view: {
        at: root.clone().add(new Vector3(0.043, 0.008, 0)),
        az: 0.2,
        el: 0.17,
        fov: 24,
        w: 0.138,
        h: 0.0863,
        light: 0.16,
      },
    };
  },

  /** Counting mites: the jar is turned over and shaken above a white tray with a little water. The bees stay behind the wire, white with sugar. */
  jar({ kit, room }) {
    const r = seeded(17),
      table = new MeshStandardMaterial({ map: kit.wood, normalMap: kit.woodN, color: '#8c6b4d', roughness: 0.8 });
    for (let i = 0; i < 7; i++) {
      const board = new Mesh(new BoxGeometry(0.148, 0.03, 1.5), table),
        { uv, position } = board.geometry.attributes;
      for (let k = 0; k < uv.count; k++) uv.setXY(k, position.getZ(k) + 0.27 * i, position.getX(k) * 2 + 0.31 * i);
      board.position.set(-0.45 + 0.15 * i, 0.015, 0);
      board.receiveShadow = true;
      room.add(board);
    }
    const enamel = new MeshPhysicalMaterial({ color: '#f6f5f0', roughness: 0.22, clearcoat: 0.6, side: DoubleSide }),
      tray = new Mesh(
        new LatheGeometry(
          [
            [0, 0.0015],
            [0.118, 0.0015],
            [0.128, 0.005],
            [0.142, 0.026],
            [0.149, 0.0285],
            [0.1505, 0.027],
            [0.143, 0.0235],
            [0.131, 0.002],
            [0.12, 0],
            [0, 0],
          ].map((q) => new Vector2(...q)),
          96,
        ),
        enamel,
      ),
      water = new Mesh(
        new CircleGeometry(0.1345, 96).rotateX(-Math.PI / 2),
        new MeshPhysicalMaterial({
          color: '#dfe9ea',
          roughness: 0.03,
          transparent: true,
          opacity: 0.32,
          depthWrite: false,
        }),
      );
    tray.position.y = 0.0305;
    water.position.y = 0.0415;
    tray.castShadow = tray.receiveShadow = true;
    room.add(tray, water);
    // what has fallen: some sugar, still white, and the mites, flat red-brown shields a millimetre and a half wide
    const mites = new InstancedMesh(
        new SphereGeometry(1, 16, 10),
        new MeshStandardMaterial({ color: '#8a2a12', roughness: 0.24 }),
        9,
      ),
      sugar = new InstancedMesh(
        new SphereGeometry(1, 5, 4),
        new MeshStandardMaterial({ color: '#ffffff', roughness: 1 }),
        900,
      ),
      m = new Matrix4();
    for (let i = 0; i < 9; i++) {
      const a = r() * TAU,
        d = 0.022 + 0.05 * Math.sqrt(r());
      m.makeRotationY(r() * TAU)
        .scale(V.set(0.00095, 0.00042, 0.00068))
        .setPosition(0.03 + d * Math.cos(a), 0.0419, d * Math.sin(a));
      mites.setMatrixAt(i, m);
    }
    const jar = new Group(),
      held = 0.168, // how high
      mouth = new Vector3();
    jar.position.y = held;
    jar.rotation.set(0.1, 0, -0.16);
    jar.updateMatrixWorld(true);
    mouth.set(0, -0.06, 0).applyMatrix4(jar.matrixWorld);
    // a good half of the sugar is still falling, the rest lies on the water
    const grains = Array.from({ length: 900 }, (_, i) => {
      const falls = i < 520,
        a = r() * TAU,
        d = (falls ? 0.039 : 0.075) * Math.sqrt(r());
      return {
        falls,
        q: 0.00012 + 0.00022 * r(),
        x: (falls ? mouth.x : 0.012) + d * Math.cos(a),
        z: (falls ? mouth.z : 0) + d * Math.sin(a),
        at: r(),
      };
    });
    const snow = (seconds) => {
      grains.forEach((g, i) => {
        if (!g.falls && seconds) return;
        const down = (g.at + seconds * 1.7) % 1;
        sugar.setMatrixAt(
          i,
          m.makeScale(g.q, g.q, g.q).setPosition(g.x, g.falls ? 0.0425 + (mouth.y - 0.044) * (1 - down) : 0.042, g.z),
        );
      });
      sugar.instanceMatrix.needsUpdate = true;
    };
    snow(0);
    mites.castShadow = true;
    room.add(mites, sugar, jar);
    // the jar, upside down: glass, a ring that holds the wire cloth, and half a cup of bees on it
    const glass = new Mesh(
        new LatheGeometry(
          [
            [0.0005, 0.0645],
            [0.034, 0.0645],
            [0.0395, 0.0615],
            [0.041, 0.055],
            [0.041, -0.036],
            [0.0385, -0.043],
            [0.036, -0.047],
            [0.036, -0.058],
          ].map((q) => new Vector2(...q)),
          72,
        ),
        new MeshPhysicalMaterial({
          color: '#dfeeea',
          roughness: 0.04,
          transparent: true,
          opacity: 0.3,
          depthWrite: false,
          side: DoubleSide,
          envMapIntensity: 3,
          specularIntensity: 1,
        }),
      ),
      ring = new Mesh(
        new LatheGeometry(
          [
            [0.0325, -0.0605],
            [0.0375, -0.0605],
            [0.0392, -0.058],
            [0.0392, -0.0465],
            [0.0378, -0.0455],
          ].map((q) => new Vector2(...q)),
          72,
        ),
        new MeshStandardMaterial({ color: '#c9a24a', metalness: 1, roughness: 0.34, side: DoubleSide }),
      ),
      net = new Mesh(new CircleGeometry(0.0335, 48).rotateX(Math.PI / 2), wireCloth(0.067)),
      dust = beeMaterials(kit),
      bees = new Swarm(kit.parts.worker_mid, dust, 130).addTo(jar);
    glass.renderOrder = 5;
    net.position.y = -0.0598;
    glass.castShadow = false;
    ring.castShadow = true;
    jar.add(glass, ring, net);
    for (const k of ['bee_skin', 'bee_fur']) (dust[k].emissive.set('#b9ad97'), (dust[k].emissiveIntensity = 0.3));
    bees.begin();
    for (let i = 0; i < 130; i++) {
      const wall = i % 3 === 0,
        a = r() * TAU,
        y = -0.054 + (wall ? 0.068 * r() : 0.03 * r() ** 1.3),
        d = wall ? 0.0355 : 0.03 * Math.sqrt(r()),
        out = new Vector3(Math.cos(a), 0, Math.sin(a));
      if (wall) {
        const up = new Vector3(0, 1, 0).applyAxisAngle(out, r() * TAU);
        out.negate(); // feet on the glass
        m.makeBasis(new Vector3().crossVectors(up, out), out, up.clone().negate());
        out.negate();
      } else
        m.makeRotationFromQuaternion(
          new Quaternion().setFromAxisAngle(V.set(r() - 0.5, 1.5, r() - 0.5).normalize(), r() * TAU),
        );
      m.scale(V.setScalar(0.00098)).setPosition(
        out.x * d + (wall ? out.x * 0.0045 : 0),
        y,
        out.z * d + (wall ? out.z * 0.0045 : 0),
      );
      bees.put(m, r() * TAU, 0);
    }
    bees.end();
    const shake = [-1, 1].map((s) => {
      const a = arrow(
        [
          [0.02, 0.165 + s * 0.004, 0.072],
          [0.02, 0.165 + s * 0.02, 0.072],
          [0.02, 0.165 + s * 0.044, 0.072],
        ],
        0.0022,
      );
      room.add(a);
      return a;
    });
    return {
      want: {
        right: (o) => {
          o.at.set(0.0, 0.022, 0).applyMatrix4(jar.matrixWorld);
          o.from = o.to = 'jar';
          aim(new Vector3(-0.6, 0.05, 0.8), new Vector3(0.05, 1, 0), o.q);
          o.arm.set(0.8, 0.1, -0.85);
        },
      },
      arrows: shake,
      lasts: 5,
      rest: 1,
      pose(k, seconds) {
        // twice a second up and down, for as long as it takes the mites to come through the wire
        const hard = smooth(0, 0.08, k) * smooth(1, 0.9, k);
        jar.position.y = held + 0.013 * hard * Math.sin(seconds * TAU * 2.2);
        jar.updateMatrixWorld(true);
        mites.count = Math.round(9 * smooth(0.12, 0.88, k));
        if (hard) snow(seconds);
      },
      view: { at: V.set(0.012, 0.133, -0.01).clone(), az: 0.95, el: 0.4, fov: 24, w: 0.42, h: 0.265, light: 0.34 },
    };
  },

  /** A colony that has left hangs from a branch near by: an empty box is held under it, and the whole cluster is knocked in. */
  swarm({ kit, room, touch, fine }) {
    const r = seeded(8),
      z = kit.size,
      bark = new MeshStandardMaterial({ map: kit.wood, normalMap: kit.woodN, color: '#6d5138', roughness: 0.95 }),
      leaf = new MeshStandardMaterial({ color: '#4f7a35', roughness: 0.6, side: DoubleSide }),
      tree = new Group(),
      limb = (points, thick) => {
        const t = new Mesh(
          new TubeGeometry(new CatmullRomCurve3(points.map((q) => new Vector3(...q))), 60, thick, 14),
          bark,
        );
        t.castShadow = t.receiveShadow = true;
        tree.add(t);
        return t.geometry.parameters.path;
      },
      main = limb(
        [
          [-0.75, 1.02, -0.42],
          [-0.4, 1.0, -0.2],
          [-0.1, 0.985, -0.03],
          [0.1, 0.99, 0.06],
          [0.2, 1.02, 0.12],
        ],
        0.017,
      ),
      twigs = [
        [
          [0.1, 0.99, 0.06],
          [0.16, 1.06, 0.13],
          [0.2, 1.1, 0.22],
        ],
        [
          [-0.2, 0.99, -0.08],
          [-0.22, 1.07, 0.06],
          [-0.3, 1.1, 0.2],
        ],
        [
          [-0.05, 0.985, 0],
          [0, 1.07, -0.1],
          [0.06, 1.12, -0.2],
        ],
        [
          [-0.4, 1.0, -0.2],
          [-0.44, 0.93, -0.08],
          [-0.5, 0.9, 0.02],
        ],
      ].map((q) => limb(q, 0.006)),
      blade = new SphereGeometry(1, 14, 10).scale(0.013, 0.036, 0.0012),
      leaves = new InstancedMesh(blade, leaf, 190),
      m = new Matrix4();
    for (let i = 0; i < 190; i++) {
      const way = i % 5 === 4 ? main : twigs[i % 4],
        q = way.getPoint(0.15 + 0.85 * r());
      m.makeRotationFromQuaternion(
        new Quaternion().setFromAxisAngle(V.set(r() - 0.5, r() * 0.4, r() - 0.5).normalize(), 1.1 + 1.6 * r()),
      );
      m.setPosition(q.x + 0.05 * (r() - 0.5), q.y + 0.045 * (r() - 0.35), q.z + 0.05 * (r() - 0.5));
      leaves.setMatrixAt(i, m);
      leaves.setColorAt(i, new Color().setHSL(0.25 + 0.05 * r(), 0.42, 0.42 + 0.3 * r()));
    }
    leaves.castShadow = leaves.receiveShadow = true;
    tree.add(leaves);
    // the cluster: a drop as long as a forearm, bees hanging head up over one another; for its picture (``fine``) three thousand of them, fewer and plainer ones where they are drawn again and again
    const many = fine ? 3000 : touch ? 340 : 900,
      cluster = new Group(),
      bees = new Swarm(fine ? kit.parts.worker_mid : kit.parts.worker_far, beeMaterials(kit), many, fine).addTo(
        cluster,
      ),
      wide = (k) => 0.012 + 0.076 * Math.sin(Math.PI * Math.min(1, 0.16 + 0.84 * k ** 0.8)) ** 0.8,
      under = new MeshStandardMaterial({ map: beeCloth(), roughness: 0.9 }), // the bees underneath, painted
      core = new Mesh(
        new LatheGeometry(
          Array.from(
            { length: 25 },
            (_, i) => new Vector2(i < 24 ? wide(i / 24) - 0.004 : 0.0001, 0.975 - (0.248 * i) / 24),
          ).reverse(),
          36,
        ),
        under,
      ),
      crown = new Mesh(new CircleGeometry(wide(0) - 0.004, 36).rotateX(-Math.PI / 2), under);
    for (let i = 0, uv = crown.geometry.attributes.uv; i < uv.count; i++)
      uv.setXY(i, 0.3 * uv.getX(i), 0.42 * uv.getY(i));
    core.position.set(0.04, 0, 0.035);
    crown.position.set(0.04, 0.975, 0.035);
    core.castShadow = true;
    cluster.add(core, crown);
    bees.begin();
    for (let i = 0; i < many; i++) {
      const k = i % 9 ? r() : 0, // some on top, where they hold on to the branch
        a = r() * TAU,
        d = k ? wide(k) + 0.003 * r() : wide(0) * Math.sqrt(r()),
        out = new Vector3(Math.cos(a), k > 0.8 ? -4.8 * (k - 0.8) : k ? 0.1 : 5, Math.sin(a)).normalize(),
        up = new Vector3(0, 1, 0)
          .addScaledVector(out, -out.y)
          .normalize()
          .applyAxisAngle(out, 1.5 * (r() - 0.5));
      m.makeBasis(new Vector3().crossVectors(up, out), out, up.clone().negate())
        .scale(V.setScalar(0.001))
        .setPosition(0.04 + d * Math.cos(a), 0.975 - 0.25 * k, 0.035 + d * Math.sin(a));
      bees.put(m, r() * TAU, 0);
    }
    bees.end();
    const air = new Swarm(kit.parts.flyer, beeMaterials(kit), 22).addTo(cluster);
    air.begin();
    for (let i = 0; i < 22; i++) {
      const a = r() * TAU,
        d = 0.13 + 0.2 * r();
      m.makeRotationY(r() * TAU)
        .scale(V.setScalar(0.001))
        .setPosition(0.04 + d * Math.cos(a), 0.72 + 0.3 * r(), 0.035 + d * Math.sin(a));
      air.put(m);
    }
    air.end();
    const box = openBox({ kit, legs: false, floor: true, bars: [0, 1] });
    box.position.set(0.02, 0.17, 0.03);
    box.rotation.y = Math.PI + 0.12;
    room.add(tree, cluster, box);
    const end = (s) => (o) => {
        o.at.set(0.0, z.boxZ + z.H * 0.7 - 0.004, -s * (z.L / 2 - 0.004)).applyMatrix4(box.matrixWorld);
        o.from = o.to = 'hold';
        aim(new Vector3(0, 1, 0), new Vector3(-1, 0, 0).applyQuaternion(box.quaternion), o.q);
        o.arm.set(0.75, -0.55, s * 0.62);
      },
      down = arrow([
        [0.2, 0.84, 0.12],
        [0.2, 0.76, 0.12],
        [0.2, 0.66, 0.12],
      ]);
    room.add(down);
    return {
      want: { right: end(-1), left: end(1) },
      arrows: [down],
      lasts: 5,
      pose(k) {
        // the box comes close under the cluster, the cluster drops into it in one piece, and the box is carried out from under the branch
        const away = gone(k, 0.8, 1);
        box.position.set(0.02 + 0.2 * away, 0.17 + 0.07 * gone(k, 0.05, 0.38) - 0.06 * away, 0.03);
        box.updateMatrixWorld(true);
        const fall = clamp((k - 0.52) / 0.24, 0, 1),
          flat = smooth(0.7, 1, fall), // on the floor of the box it spreads out
          [wide, high] = [1 + 0.45 * flat, 1 - 0.5 * flat];
        cluster.scale.set(wide, high, wide);
        cluster.position.set(
          0.04 * (1 - wide) + 0.2 * away,
          lerp(0.725, 0.45, fall * fall) - 0.725 * high - 0.06 * away,
          0.035 * (1 - wide),
        );
      },
      view: { at: V.set(0.02, 0.74, 0.02).clone(), az: 0.95, el: 0.3, fov: 24, w: 1.05, h: 0.66, light: 0.8 },
      after: { at: V.set(0.2, 0.56, 0.03).clone(), az: 0.95, el: 0.84, fov: 24, w: 0.9, h: 0.62, light: 0.8 }, // to look into the box
      turns: 0.6,
    };
  },
};

/** Bees over bees, painted: what shows between the ones that are modelled. */
function beeCloth() {
  const c = document.createElement('canvas');
  [c.width, c.height] = [1024, 640];
  const g = c.getContext('2d'),
    r = seeded(29);
  g.fillStyle = '#2a190b';
  g.fillRect(0, 0, 1024, 640);
  const spot = (color, x, y, a, b) => {
    g.fillStyle = color;
    g.beginPath();
    g.ellipse(x, y, a, b, 0, 0, TAU);
    g.fill();
  };
  for (let i = 0; i < 1500; i++) {
    const [x, y, turn] = [1024 * r(), 640 * r(), 1.8 * (r() - 0.5)];
    for (const wrap of [-1024, 0, 1024]) {
      if (Math.abs(x + wrap - 512) > 540) continue;
      g.setTransform(Math.cos(turn), Math.sin(turn), -Math.sin(turn), Math.cos(turn), x + wrap, y);
      spot('rgb(20 11 4 / 0.55)', 0, 2, 7.5, 16);
      spot('#c98a3c', 0, 6, 5.4, 9.5);
      g.fillStyle = '#4a2a10';
      for (const band of [4, 8, 12]) g.fillRect(-4.6, band, 9.2, 2);
      spot('#8a5c2b', 0, -5, 5, 5);
      spot('#2c1a0c', 0, -11, 3.6, 3);
      spot('rgb(236 222 196 / 0.4)', -4, 3, 2.4, 9);
      spot('rgb(236 222 196 / 0.4)', 4, 3, 2.4, 9);
    }
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = RepeatWrapping;
  t.anisotropy = 8;
  return t;
}

/** Woven wire: a square mesh, two millimetres a hole. ``across``: how wide the piece is that it covers. */
function wireCloth(across = 0.03) {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  g.strokeStyle = '#d9dddd';
  g.lineWidth = 8;
  g.strokeRect(0, 0, 64, 64);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = t.wrapT = RepeatWrapping;
  t.repeat.setScalar(across / 0.0021);
  t.anisotropy = 16;
  return new MeshStandardMaterial({
    map: t,
    transparent: true,
    alphaTest: 0.35,
    metalness: 0.7,
    roughness: 0.4,
    side: DoubleSide,
  });
}

/** ``what``: one of WORK. It is shown once from beginning to end; for who asked for no motion it stands at the moment of its picture. ``fine``: as good as it gets, for one picture. */
export async function mountDoing(host, { base = 'hive/', tag = '', what, safe, pointer, fine = false, ...view }) {
  const [kit, hand] = await Promise.all([loadKit(base, tag), loadHands(base, tag)]),
    hands = mountHands(hand),
    room = new Group(),
    {
      want,
      pose,
      arrows = [],
      rest = 0,
      free = 2,
      lasts,
      ...scene
    } = WORK[what]({ kit, room, base, tag, touch: coarse(), fine }),
    none = {};
  let seconds = 0,
    k = 0; // how much of the work is done
  pose(rest, 0);
  const stage = openStage(host, {
    views: { own: () => ({ ...scene.view, ...view }), after: () => scene.after },
    view: 'own',
    safe,
    pointer,
    update(dt) {
      const still = stage?.still ?? true;
      if (!still) {
        seconds = Math.min(seconds + dt, lasts);
        k = seconds / lasts;
        pose(k, seconds);
        if (k > scene.turns && stage.view === 'own') stage.go('after');
      }
      hands.run(dt, k > free ? none : want, still);
      for (const a of arrows) a.userData.run(dt, k < 0.7, still);
      scene.run?.(stage);
    },
  });
  room.add(hands.group);
  stage.scene.add(room);
  stage.resize();
  stage.wake();
  return Object.assign(stage, {
    /** Once more from the beginning. */
    again() {
      seconds = 0;
      stage.go('own');
    },
    /** How much of it is done, 0 to 1, and whose hands are at it. */
    done: () => k,
    hands: () => (k > free ? [] : Object.keys(want)),
    ready: scene.ready || Promise.resolve(),
  });
}
