// What a keeper holds while opening a hive, and the signs that show which way a thing moves: smoker, hive tool, brush, veil, arrows, a ray of sun.
// Sizes are those of the ordinary tools, in metres. Everything is built here from simple shapes; nothing is downloaded.
import {
  BackSide,
  BoxGeometry,
  CanvasTexture,
  CatmullRomCurve3,
  Color,
  ConeGeometry,
  CylinderGeometry,
  DoubleSide,
  ExtrudeGeometry,
  Group,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  Quaternion,
  RepeatWrapping,
  SRGBColorSpace,
  ShaderMaterial,
  Shape,
  Sprite,
  SpriteMaterial,
  TorusGeometry,
  TubeGeometry,
  Vector2,
  Vector3,
} from 'three';
import { GLOW, TAU, clamp, ease, lerp, seeded, smooth } from '../kit.js';

const steel = (o) => new MeshStandardMaterial({ color: '#c3c7c9', metalness: 1, roughness: 0.3, ...o }),
  paint = (color, roughness = 0.45) => new MeshStandardMaterial({ color, roughness }),
  put = (g, x = 0, y = 0, z = 0) => {
    g.position.set(x, y, z);
    return g;
  },
  part = (geometry, material, x, y, z) => {
    const m = put(new Mesh(geometry, material), x, y, z);
    m.castShadow = m.receiveShadow = true;
    return m;
  };

/** A piece of board with its own grain: the picture of the wood is one metre by half a metre, and it is kept at that size. */
let wood = null; // the material, from the same pictures as the hive
const plank = (w, h, d, along, x, y, z, at = 0) => {
  const g = new BoxGeometry(w, h, d),
    p = g.attributes.position,
    n = g.attributes.normal,
    uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const q = [p.getX(i), p.getY(i), p.getZ(i)],
      face = [0, 1, 2].reduce((a, b) => (Math.abs(n.getComponent(i, b)) > Math.abs(n.getComponent(i, a)) ? b : a), 0),
      across = [0, 1, 2].find((k) => k !== along && k !== face) ?? 0;
    uv.setXY(i, q[along] + 0.31 + at, q[across] * 2 + 0.12 + at * 0.7);
  }
  return part(g, wood, x, y, z);
};

// ---------------------------------------------------------------- the smoker: a tin fire box, a spout that leans forward, bellows behind
function smoker() {
  const g = new Group(),
    tin = steel(),
    dark = steel({ color: '#8d9194', roughness: 0.42 }),
    top = new LatheGeometry(
      [
        [0.0535, 0],
        [0.0535, 0.008],
        [0.051, 0.012],
        [0.046, 0.03],
        [0.034, 0.055],
        [0.021, 0.076],
        [0.0135, 0.094],
        [0.0125, 0.112],
        [0.0142, 0.114],
      ].map(([x, y]) => new Vector2(x, y)),
      48,
    ),
    p = top.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + 0.9 * Math.max(0, p.getY(i) - 0.02)); // the spout leans the way it blows
  top.computeVertexNormals();
  const cap = part(
    top,
    new MeshStandardMaterial({ color: '#c3c7c9', metalness: 1, roughness: 0.3, side: DoubleSide }),
    0,
    0.15,
    0,
  );
  g.add(part(new CylinderGeometry(0.0505, 0.0505, 0.15, 48), tin, 0, 0.075, 0), cap);
  for (const y of [0.012, 0.074, 0.138])
    g.add(part(new TorusGeometry(0.0508, 0.0016, 10, 60).rotateX(Math.PI / 2), dark, 0, y, 0));
  for (let i = 0; i < 9; i++) {
    // a wire guard keeps the hand off the hot tin
    const a = 0.6 + (i / 8) * (TAU - 1.2) - Math.PI / 2 + Math.PI;
    g.add(part(new CylinderGeometry(0.0011, 0.0011, 0.13, 6), dark, 0.0575 * Math.cos(a), 0.075, 0.0575 * Math.sin(a)));
  }
  for (const y of [0.018, 0.132])
    g.add(part(new TorusGeometry(0.0575, 0.0012, 8, 60).rotateX(Math.PI / 2), dark, 0, y, 0));
  const hide = paint('#4a2a1b', 0.62),
    lungs = new Group(),
    fixed = plank(0.098, 0.165, 0.009, 1, 0, 0.088, -0.068),
    // the loose board and the leather between turn about the foot of the fixed one, like the pages of a book; the leather is folded like an accordion
    page = (m) => {
      const h = put(new Group(), 0, 0.006, -0.0725);
      h.add(m);
      return h;
    },
    loose = plank(0.098, 0.165, 0.009, 1, 0, 0.0825, -0.0045, 0.4),
    turning = page(loose),
    folds = [0.1, 0.28, 0.46, 0.64, 0.82].map((q, i) =>
      page(part(new BoxGeometry(i % 2 ? 0.098 : 0.087, i % 2 ? 0.163 : 0.152, 0.0055), hide, 0, 0.082, -0.0026)),
    ),
    nails = new InstancedMesh(
      new CylinderGeometry(0.0021, 0.0021, 0.0012, 10).rotateX(Math.PI / 2),
      steel({ color: '#caa45a', roughness: 0.35 }),
      18,
    ),
    spot = new Matrix4();
  for (let i = 0; i < 18; i++) {
    const side = i < 12 ? (i % 2 ? 1 : -1) : 0,
      row = Math.floor(i / 2);
    nails.setMatrixAt(
      i,
      spot.makeTranslation(
        side ? side * 0.0435 : -0.03 + 0.03 * ((i - 12) % 3),
        side ? -0.066 + 0.0264 * row : i < 15 ? 0.0765 : -0.0765,
        -0.0049,
      ),
    );
  }
  loose.add(nails);
  lungs.add(fixed, turning, ...folds);
  g.add(lungs, part(new CylinderGeometry(0.008, 0.008, 0.02, 16).rotateX(Math.PI / 2), dark, 0, 0.03, -0.056));
  g.userData.squeeze = (k) => {
    // k 0 at rest and open, 1 pressed
    const open = 0.34 - 0.24 * k;
    turning.rotation.x = -open;
    folds.forEach((f, i) => (f.rotation.x = -open * (0.1 + 0.18 * i)));
  };
  g.userData.squeeze(0);
  g.userData.board = loose;
  g.userData.tip = new Vector3(0, 0.263, 0.083);
  return g;
}

// ---------------------------------------------------------------- the hive tool: a flat bar, one end a blade, the other bent into a hook
function bar() {
  const g = new Group(),
    flat = new Shape(
      [
        [-0.013, -0.075],
        [0.013, -0.075],
        [0.0145, 0.058],
        [0.021, 0.104],
        [0.0225, 0.122],
        [-0.0225, 0.122],
        [-0.021, 0.104],
        [-0.0145, 0.058],
      ].map(([x, y]) => new Vector2(x, y)),
    ),
    blade = new ExtrudeGeometry(flat, {
      depth: 0.0026,
      bevelEnabled: true,
      bevelSize: 0.0006,
      bevelThickness: 0.0006,
      bevelSegments: 2,
    }).rotateX(Math.PI / 2),
    hook = new TubeGeometry(
      new CatmullRomCurve3([
        new Vector3(0, -0.0014, -0.074),
        new Vector3(0, -0.0012, -0.09),
        new Vector3(0, 0.0045, -0.103),
        new Vector3(0, 0.016, -0.107),
        new Vector3(0, 0.026, -0.103),
      ]),
      40,
      0.0022,
      8,
    ).scale(5.6, 1, 1);
  g.add(
    part(blade, steel({ roughness: 0.24 })),
    part(hook, steel({ roughness: 0.24 })),
    part(new BoxGeometry(0.0292, 0.0046, 0.104), paint('#f0a91c', 0.36), 0, -0.0014, -0.01),
  );
  return g;
}

// ---------------------------------------------------------------- the brush, and the hat with its veil
function brush() {
  const g = new Group(),
    n = 620,
    r = seeded(8),
    hair = new InstancedMesh(
      new CylinderGeometry(0.00035, 0.0002, 0.058, 4),
      new MeshStandardMaterial({ color: '#e9d9a6', roughness: 0.6 }),
      n,
    ),
    m = new Matrix4(),
    q = new Quaternion(),
    one = new Vector3(1, 1, 1);
  for (let i = 0; i < n; i++) {
    const x = (r() - 0.5) * 0.014,
      z = -0.005 + r() * 0.185;
    q.setFromAxisAngle(new Vector3(r() - 0.5, 0, r() - 0.5).normalize(), 0.12 * r());
    hair.setMatrixAt(i, m.compose(new Vector3(x, -0.034, z), q, one));
  }
  hair.castShadow = true;
  g.add(plank(0.021, 0.014, 0.2, 2, 0, 0, 0.088), plank(0.017, 0.012, 0.15, 2, 0, 0, -0.082, 0.2), hair);
  return g;
}
function hat() {
  const g = new Group(),
    c = document.createElement('canvas'),
    n = 128;
  c.width = c.height = n;
  const k = c.getContext('2d');
  k.clearRect(0, 0, n, n);
  k.strokeStyle = '#101010';
  k.lineWidth = 9;
  for (let i = 0; i <= n; i += 32) {
    k.beginPath();
    k.moveTo(i, 0);
    k.lineTo(i, n);
    k.moveTo(0, i);
    k.lineTo(n, i);
    k.stroke();
  }
  const net = new CanvasTexture(c);
  net.wrapS = net.wrapT = RepeatWrapping;
  net.repeat.set(46, 13);
  net.anisotropy = 16;
  const straw = new MeshStandardMaterial({ color: '#d9b878', roughness: 0.85, side: DoubleSide }),
    crown = new LatheGeometry(
      [
        [0.0001, 0.106],
        [0.05, 0.104],
        [0.074, 0.092],
        [0.082, 0.06],
        [0.088, 0.012],
        [0.1, 0.002],
        [0.15, -0.003],
        [0.186, -0.012],
        [0.187, -0.0145],
      ].map(([x, y]) => new Vector2(x, y)),
      72,
    ),
    veil = new Mesh(
      new CylinderGeometry(0.15, 0.165, 0.2, 60, 1, true),
      new MeshBasicMaterial({ map: net, transparent: true, opacity: 0.72, side: DoubleSide, depthWrite: false }),
    );
  g.add(
    part(crown, straw, 0, 0.2, 0),
    part(new CylinderGeometry(0.0875, 0.0895, 0.016, 60, 1, true), paint('#3a2a20', 0.7), 0, 0.222, 0),
    put(veil, 0, 0.098, 0),
  );
  g.add(part(new TorusGeometry(0.165, 0.0022, 8, 80).rotateX(Math.PI / 2), paint('#2a2a2a', 0.6), 0, 0.002, 0));
  return g;
}

// ---------------------------------------------------------------- signs: an arrow that flows the way to move, a ray of sun
let flow = null;
function flowPicture() {
  if (flow) return flow;
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 2;
  const g = c.getContext('2d'),
    q = g.createLinearGradient(0, 0, 128, 0);
  for (const [t, v] of [
    [0, 0.38],
    [0.45, 0.62],
    [0.72, 1],
    [0.86, 1],
    [1, 0.38],
  ])
    q.addColorStop(t, `rgba(${Math.round(255 * v)},${Math.round(255 * v)},${Math.round(255 * v)},1)`);
  g.fillStyle = q;
  g.fillRect(0, 0, 128, 2);
  flow = new CanvasTexture(c);
  flow.colorSpace = SRGBColorSpace;
  flow.wrapS = RepeatWrapping;
  return flow;
}
/** An arrow through some points: white with a dark edge, so that it reads on pale wood and on a dark ground alike. */
export function arrow(points, thick = 0.0052) {
  const g = new Group(),
    line = new CatmullRomCurve3(
      points.map((p) => new Vector3(...p)),
      false,
      'centripetal',
    ),
    end = line.getPoint(1),
    way = line.getTangent(1),
    long = line.getLength(),
    map = flowPicture().clone(),
    body = new MeshBasicMaterial({ map, toneMapped: false, transparent: true, depthTest: false }),
    tip = new MeshBasicMaterial({ color: '#ffffff', toneMapped: false, transparent: true, depthTest: false }),
    edge = new MeshBasicMaterial({
      color: '#17120c',
      toneMapped: false,
      transparent: true,
      side: BackSide,
      depthTest: false,
    }),
    head = (r, h) => new ConeGeometry(r, h, 28).translate(0, h * 0.36, 0),
    quat = new Quaternion().setFromUnitVectors(new Vector3(0, 1, 0), way);
  map.repeat.set(Math.max(1, Math.round(long / 0.16)), 1);
  map.needsUpdate = true;
  for (const [geometry, material, order] of [
    [new TubeGeometry(line, 80, thick * 1.55, 12), edge, 7],
    [new TubeGeometry(line, 80, thick, 12), body, 9],
  ]) {
    const m = new Mesh(geometry, material);
    m.renderOrder = order;
    g.add(m);
  }
  for (const [r, h, material, order] of [
    [thick * 3.9, thick * 8.6, edge, 8],
    [thick * 3.1, thick * 7.2, tip, 10],
  ]) {
    const m = new Mesh(head(r, h), material);
    m.position.copy(end);
    m.quaternion.copy(quat);
    m.renderOrder = order;
    g.add(m);
  }
  g.visible = false;
  let seen = 0;
  g.userData.run = (dt, want, still) => {
    seen = still ? (want ? 1 : 0) : lerp(seen, want ? 1 : 0, 1 - Math.exp(-dt * 7));
    g.visible = seen > 0.02;
    map.offset.x -= dt * 0.9;
    for (const m of [body, tip, edge]) m.opacity = seen * (m === edge ? 0.62 : 1);
  };
  return g;
}
/** Sunlight falling over the keeper's shoulder into the cells: a widening shaft, soft at its edges, brightest where it lands. */
export function ray(from, to, wide, spread) {
  const a = new Vector3(...from),
    way = new Vector3(...to).sub(a),
    long = way.length(),
    g = new CylinderGeometry(wide, spread, long, 64, 24, true).translate(0, long / 2, 0),
    m = new Mesh(
      g,
      new ShaderMaterial({
        uniforms: { uPower: { value: 0 }, uLong: { value: long } },
        vertexShader: `varying vec3 vN; varying vec3 vE; varying float vT; uniform float uLong;
          void main() { vec4 e = modelViewMatrix * vec4(position, 1.0); vE = -e.xyz; vN = normalMatrix * normal; vT = position.y / uLong; gl_Position = projectionMatrix * e; }`,
        fragmentShader: `varying vec3 vN; varying vec3 vE; varying float vT; uniform float uPower;
          void main() { float a = abs(dot(normalize(vN), normalize(vE))); gl_FragColor = vec4(1.0, 0.86, 0.58, uPower * pow(a, 2.2) * smoothstep(0.0, 0.55, vT) * (0.45 + 0.55 * vT)); }`,
        side: DoubleSide,
        ...GLOW,
      }),
    );
  m.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), way.normalize());
  m.position.copy(a);
  m.renderOrder = 6;
  m.visible = false;
  let seen = 0;
  m.userData.run = (dt, want, still, now) => {
    seen = still ? (want ? 1 : 0) : lerp(seen, want ? 1 : 0, 1 - Math.exp(-dt * 3));
    m.visible = seen > 0.02;
    m.material.uniforms.uPower.value = seen * (0.3 + 0.03 * Math.sin(now / 700));
  };
  return m;
}

// ---------------------------------------------------------------- smoke: soft clouds that leave the spout, slow down and thin out
function cloud() {
  const c = document.createElement('canvas'),
    n = 128,
    r = seeded(31);
  c.width = c.height = n;
  const g = c.getContext('2d');
  for (let i = 0; i < 46; i++) {
    const a = r() * TAU,
      d = 30 * Math.sqrt(r()),
      x = 64 + Math.cos(a) * d,
      y = 64 + Math.sin(a) * d,
      w = 12 + r() * 22,
      q = g.createRadialGradient(x, y, 0, x, y, w);
    q.addColorStop(0, 'rgba(255,255,255,.16)');
    q.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = q;
    g.fillRect(0, 0, n, n);
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  return t;
}
const PUFF = 1.5; // seconds from one press of the bellows to the next
class Smoke {
  constructor(count) {
    const map = cloud(),
      r = seeded(12);
    this.group = new Group();
    this.bits = Array.from({ length: count }, (_, i) => {
      const m = new SpriteMaterial({
          map,
          color: new Color('#e8ecee'),
          transparent: true,
          opacity: 0,
          depthWrite: false,
          rotation: r() * TAU,
        }),
        s = new Sprite(m);
      s.renderOrder = 5;
      this.group.add(s);
      return {
        s,
        m,
        born: (i / count) * PUFF * 2,
        off: [r() - 0.5, r() - 0.5, r() - 0.5],
        fast: 0.75 + 0.5 * r(),
        turn: r() - 0.5,
      };
    });
    this.power = 0;
  }
  /** ``tip`` where it leaves, ``way`` where it is blown, ``want`` 0 none, 0.3 a thread of smoke, 1 a good puff. */
  run(dt, now, tip, way, want, still) {
    this.power = still ? want : lerp(this.power, want, 1 - Math.exp(-dt * 3));
    this.group.visible = this.power > 0.02;
    if (!this.group.visible) return;
    const time = still ? 5.2 : now / 1000,
      life = 2.6;
    for (const b of this.bits) {
      const beat = (time + b.born) / PUFF,
        t = (((time + b.born) % (PUFF * 2)) / life) * b.fast,
        gust = this.power > 0.5 ? smooth(0, 0.12, beat % 1) * smooth(0.62, 0.2, beat % 1) : 1,
        go = t >= 1 ? 1 : 1 - (1 - t) ** 2.4,
        far = (this.power > 0.5 ? 0.3 : 0.05) * go,
        wide = 0.012 + (this.power > 0.5 ? 0.075 : 0.05) * go;
      b.s.position
        .copy(tip)
        .addScaledVector(way, far)
        .add(new Vector3(b.off[0] * wide, b.off[1] * wide + (this.power > 0.5 ? 0.05 : 0.2) * t * t, b.off[2] * wide));
      b.s.scale.setScalar(0.03 + (this.power > 0.5 ? 0.13 : 0.07) * go);
      b.m.rotation += b.turn * dt * 0.6;
      b.m.opacity = t >= 1 ? 0 : this.power * 0.5 * smooth(0, 0.08, t) * (1 - t) ** 1.3 * (0.55 + 0.45 * gust);
    }
  }
}

// ---------------------------------------------------------------- where each tool is at each movement
/**
 * The keeper's things. ``places`` names, for every movement, where a tool is: { at: [x, y, z], to: [x, y, z] } looks from one point to the other,
 * { at, turn: [x, y, z] } stands with those angles; ``rock`` levers it, ``puff`` is the smoke; a tool that is not named has been put away.
 */
export function mountTools(places, kit) {
  wood ??= new MeshStandardMaterial({ map: kit.wood, normalMap: kit.woodN, color: '#ffe9cf', roughness: 0.6 });
  const all = { smoker: smoker(), bar: bar(), brush: brush(), hat: hat() },
    group = new Group(),
    smoke = new Smoke(44),
    now_ = {},
    tip = new Vector3(),
    way = new Vector3(),
    look = new Matrix4(),
    up = new Vector3(0, 1, 0);
  for (const [k, g] of Object.entries(all)) {
    group.add(g);
    now_[k] = { at: new Vector3(), q: new Quaternion(), size: 0, goal: null };
    g.visible = false;
  }
  group.add(smoke.group);
  const aim = (p) => {
    const q = new Quaternion();
    if (p.to) q.setFromRotationMatrix(look.lookAt(new Vector3(...p.to), new Vector3(...p.at), up)); // +z looks where it blows
    if (p.turn) q.setFromEuler(new Group().rotation.set(...p.turn));
    return { at: new Vector3(...p.at), q };
  };
  let step = '';
  return {
    group,
    all,
    to(name, quick) {
      if (name === step && !quick) return;
      step = name;
      const here = places[name] || {};
      for (const [k, s] of Object.entries(now_)) {
        s.goal = here[k] ? aim(here[k]) : null;
        if (s.goal && (quick || s.size < 0.05)) {
          s.at.copy(s.goal.at);
          s.q.copy(s.goal.q);
        }
        if (quick) s.size = s.goal ? 1 : 0;
      }
    },
    run(dt, now, still) {
      for (const [k, s] of Object.entries(now_)) {
        const g = all[k],
          f = still ? 1 : 1 - Math.exp(-dt * 4.5);
        s.size = clamp(s.size + (s.goal ? dt : -dt) * 3.2, 0, 1);
        if (still) s.size = s.goal ? 1 : 0;
        if (s.goal) {
          s.at.lerp(s.goal.at, f);
          s.q.slerp(s.goal.q, f);
        }
        g.visible = s.size > 0.01;
        g.position.copy(s.at);
        g.quaternion.copy(s.q);
        g.scale.setScalar(Math.max(ease(s.size), 0.001));
      }
      const here = places[step]?.smoker,
        puff = here?.puff ?? 0,
        beat = ((now / 1000) % PUFF) / PUFF,
        press = !still && puff > 0.5 ? smooth(0, 0.16, beat) * smooth(0.66, 0.3, beat) : 0;
      all.smoker.userData.squeeze(press);
      all.smoker.updateMatrixWorld(true);
      group.worldToLocal(tip.copy(all.smoker.userData.tip).applyMatrix4(all.smoker.matrixWorld));
      if (puff > 0.5) way.set(0, 0.74, 0.67).applyQuaternion(now_.smoker.q);
      else way.set(0, 1, 0);
      smoke.run(dt, now, tip, way, now_.smoker.goal ? puff : 0, still);
      if (places[step]?.bar?.rock && !still) all.bar.rotateX(-0.2 * Math.max(0, Math.sin(now / 210))); // it rocks to break the glue the bees have made
    },
  };
}
