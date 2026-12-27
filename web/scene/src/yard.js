// A yard of hives by day, each with its own recorder and lamp. The page says how many there are, which zone each
// stands in, and what every lamp shows. A hive that wants a visit is ringed on the grass, and so is its zone.
import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  CylinderGeometry,
  Color,
  DoubleSide,
  DynamicDrawUsage,
  Fog,
  Group,
  InstancedBufferAttribute,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  PlaneGeometry,
  Points,
  PointsMaterial,
  Quaternion,
  RepeatWrapping,
  RingGeometry,
  SRGBColorSpace,
  SphereGeometry,
  Vector3,
  Vector4,
} from 'three';
import { GLOW, LAMP, Swarm, TAU, beeMaterials, clamp, hiveMaterials, lerp, loadKit, seeded, smooth } from './kit.js';
import { openStage } from './stage.js';
import { glowPicture } from './hive.js';
import { hedge } from './bushes.js';

const M = new Matrix4(),
  Q = new Quaternion(),
  P = new Vector3(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3(),
  UP = new Vector3(0, 1, 0);

const MANY = 12, // zones the ground can hold
  CROWNS = 6; // trees round the yard

/** Grass seen from above, four metres that repeat: dark roots first, then blade over blade up to the light tips; drawn once. */
function meadow(n = 1024) {
  const c = document.createElement('canvas'),
    r = seeded(8),
    k = n / 1024;
  c.width = c.height = n;
  const g = c.getContext('2d');
  g.fillStyle = '#2c3718';
  g.fillRect(0, 0, n, n);
  const tufts = 9000;
  for (let i = 0; i < tufts; i++) {
    const x = r() * n,
      y = r() * n,
      lean = r() * TAU,
      up = i / tufts, // what is drawn last lies on top, in the light
      dry = r() < 0.06,
      hue = dry ? 48 + r() * 8 : 68 + r() * 22;
    for (let j = 0; j < 3; j++) {
      const a = lean + (r() - 0.5) * 1.9,
        l = (13 + r() * 25) * k,
        light = (dry ? 34 : 17) + 27 * up * (0.45 + 0.55 * r());
      g.strokeStyle = `hsl(${hue} ${dry ? 34 : 38 + 10 * r()}% ${light}%)`;
      g.lineWidth = (1.5 + r() * 2) * k;
      const dx = Math.cos(a) * l,
        dy = Math.sin(a) * l,
        bx = -dy * 0.22 * (r() - 0.5),
        by = dx * 0.22 * (r() - 0.5);
      for (const ox of x < 40 * k ? [0, n] : x > n - 40 * k ? [0, -n] : [0])
        for (const oy of y < 40 * k ? [0, n] : y > n - 40 * k ? [0, -n] : [0]) {
          g.beginPath();
          g.moveTo(x + ox, y + oy);
          g.quadraticCurveTo(x + ox + dx / 2 + bx, y + oy + dy / 2 + by, x + ox + dx, y + oy + dy);
          g.stroke();
        }
    }
  }
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 16;
  return t;
}
// Broad patches in the grass, and the sun that comes through the leaves: the same numbers here and in the shader,
// so that the blades take the light of the very ground they stand on.
const fract = (x) => x - Math.floor(x),
  hash = (x, y) => {
    let a = fract(x * 0.1031),
      b = fract(y * 0.1031),
      c = a;
    const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33);
    a += d;
    b += d;
    c += d;
    return fract((a + b) * c);
  },
  cloud = (x, y) => {
    const i = Math.floor(x),
      j = Math.floor(y),
      u = smooth(0, 1, x - i),
      v = smooth(0, 1, y - j);
    return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), v);
  },
  CLOUD = `
        float hash(vec2 p) { vec3 q = fract(p.xyx * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
        float leaves(vec2 p) { return smoothstep(0.36, 0.60, 0.6 * cloud(p * 2.3 + 40.0) + 0.4 * cloud(p * 6.1 + 90.0)); }`,
  DULL = '#include <lights_physical_fragment>\n material.specularColor = vec3(0.0); material.specularF90 = 0.0;', // grass and earth have no shine
  leaves = (x, y) =>
    smooth(0.36, 0.6, 0.6 * cloud(x * 2.3 + 40, y * 2.3 + 40) + 0.4 * cloud(x * 6.1 + 90, y * 6.1 + 90));
/** The dark under a box that stands on four legs: deep in the middle, gone a hand's breadth beyond its walls. */
function dusk() {
  const c = document.createElement('canvas'),
    n = 128;
  c.width = c.height = n;
  const g = c.getContext('2d'),
    d = g.createImageData(n, n);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const e = (v) => Math.max(0, Math.abs((2 * v) / (n - 1) - 1) - 0.42) / 0.58;
      d.data.set([10, 13, 4, 190 * (1 - smooth(0, 1, Math.hypot(e(x), e(y))))], (y * n + x) * 4);
    }
  g.putImageData(d, 0, 0);
  return new CanvasTexture(c);
}
/** Arrow heads one after the other, for a way on the grass. */
export function chevrons() {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 64;
  const g = c.getContext('2d');
  g.lineJoin = g.lineCap = 'round';
  for (const [w, colour] of [
    [27, 'rgba(24,28,14,.5)'],
    [15, '#ffffff'],
  ]) {
    g.strokeStyle = colour;
    g.lineWidth = w;
    g.beginPath();
    g.moveTo(42, 15);
    g.lineTo(74, 32);
    g.lineTo(42, 49);
    g.stroke();
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = RepeatWrapping;
  t.anisotropy = 16;
  return t;
}
/** The painted board at the corner of a zone. */
function board(text) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = '#f4efe2';
  g.fillRect(0, 0, 512, 256);
  g.strokeStyle = '#2f4a2b';
  g.lineWidth = 14;
  g.strokeRect(14, 14, 484, 228);
  g.fillStyle = '#2f4a2b';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  let px = 128;
  do {
    px -= 6;
    g.font = `700 ${px}px "Be Vietnam Pro", system-ui, sans-serif`;
  } while (g.measureText(text).width > 420 && px > 40);
  g.fillText(text, 256, 134);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 16;
  return t;
}

export async function mountYard(
  host,
  {
    base = 'hive/',
    tag = '',
    hives = [], // { state, zone }: ``zone`` is a place in ``zones``
    zones = [],
    safe,
    pointer,
    onPick,
    max = 80,
    el = 0.44,
    az = 0.42,
    fov = 26,
    spread = [1.05, 1.5],
    across = 0, // hives in a row; 0: as many as suit the shape of the picture
    bees = 5,
    tags = null, // one label a hive
    signs = null, // one label a zone: over its board, or to the left of it where the picture is narrow
    paper = '#8f9f68',
    things = [], // what else stands in the grass: { object, x, z, r }, ``r`` metres round it kept free of grass and in the picture
  } = {},
) {
  const kit = await loadKit(base, tag),
    touchy = matchMedia('(pointer: coarse)').matches,
    mat = hiveMaterials(kit),
    rnd = seeded(21),
    z = kit.size,
    bee = beeMaterials(kit),
    group = new Group(),
    lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone();
  lampAt.x += 0.006;
  for (const k of ['wood', 'ply', 'end']) mat[k].color.multiplyScalar(1.45); // in the open the pine is lighter than in a dark room
  mat.tin.color.set('#dfe5e8');
  mat.tin.roughness = 0.56;
  // ---- where they stand: rows, a little uneven, the way hives stand on real ground
  const lean = zones.length ? 0 : spread[0] / 2 - spread[1] * Math.tan(az); // the back hives stand in the gaps of the front ones, as the camera sees them
  let list = [],
    names = zones,
    rows = 1,
    reach = 1,
    one = 0, // the hive the camera goes to in the view "one"
    zone = 0; // and the zone it goes to in the view "zone"
  const spots = [],
    plots = []; // a zone on the ground: [x0, z0, x1, z1]
  for (let i = 0; i < max; i++)
    spots.push({
      dx: (rnd() - 0.5) * 0.1,
      dz: (rnd() - 0.5) * 0.16,
      turn: 0.16 + (rnd() - 0.5) * 0.16,
      tone: new Color().setHSL(0.09 + rnd() * 0.03, 0.25 * rnd(), 0.8 + 0.14 * rnd()),
      size: 0,
      want: 0,
      lamp: new Color(LAMP.none),
      goal: new Color(LAMP.none),
      bright: 0.5,
      dim: 0.5,
      call: 0,
      x: 0,
      z: 0,
    });
  const area = { x0: 0, x1: 0, z0: 0, z1: 0 };
  function layout() {
    const n = list.length,
      wide = host.clientWidth && host.clientHeight ? host.clientWidth / host.clientHeight : 1.4,
      own = names.length
        ? names.map((_, k) => list.flatMap((h, i) => ((h.zone ?? 0) === k ? [i] : [])))
        : [list.map((_, i) => i)],
      most = Math.max(1, ...own.map((q) => q.length)),
      gap = names.length ? 1.5 : 0,
      misfit = (c) => {
        // how far a yard of ``c`` hives in a row is from the shape of the panel, as the camera sees it
        const deep = own.reduce((t, q) => t + Math.max(1, Math.ceil(q.length / c)) * spread[1] + gap, -gap);
        return Math.abs(Math.log((c * spread[0] + 0.6) / (deep * Math.sin(el) + 0.8 * Math.cos(el)) / wide));
      };
    let cols = across || clamp(Math.round(Math.sqrt(n * wide * 1.15)), 1, Math.max(n, 1));
    if (names.length) for (let c = (cols = Math.min(2, most)); c <= most; c++) if (misfit(c) < misfit(cols)) cols = c;
    plots.length = 0;
    let z0 = 0;
    rows = 0;
    // the first zone stands at the back, as it is read first
    for (const q of own) {
      const deep = Math.max(1, Math.ceil(q.length / cols));
      q.forEach((i, j) => {
        const s = spots[i],
          row = Math.floor(j / cols),
          inRow = Math.min(cols, q.length - row * cols);
        if (!s) return;
        s.x =
          (names.length ? (j % cols) - (cols - 1) / 2 : (j % cols) - (inRow - 1) / 2) * spread[0] +
          s.dx +
          (row % 2) * lean;
        s.z = z0 + row * spread[1] + s.dz;
      });
      if (names.length)
        plots.push([
          (-(cols - 1) / 2) * spread[0] - 0.62,
          z0 - 0.66,
          ((cols - 1) / 2) * spread[0] + 0.62,
          z0 + (deep - 1) * spread[1] + 0.86,
        ]);
      z0 += deep * spread[1] + gap;
      rows += deep;
    }
    const used = spots.slice(0, Math.max(n, 1)),
      mid = (Math.min(...used.map((s) => s.z)) + Math.max(...used.map((s) => s.z))) / 2;
    for (const s of used) s.z -= mid;
    for (const p of plots) {
      p[1] -= mid;
      p[3] -= mid;
    }
    area.x0 = Math.min(
      ...used.map((s) => s.x - 0.34),
      ...things.map((o) => o.x - o.r),
      ...plots.map((p) => p[0] - (signs ? 0.8 : 0.4)),
    );
    area.x1 = Math.max(...used.map((s) => s.x + 0.34), ...things.map((o) => o.x + o.r), ...plots.map((p) => p[2]));
    area.z0 = Math.min(...used.map((s) => s.z - 0.34), ...plots.map((p) => p[1]));
    area.z1 = Math.max(...used.map((s) => s.z + 0.34), ...plots.map((p) => p[3]));
    reach = Math.max(1.2, Math.hypot(area.x1 - area.x0, area.z1 - area.z0) / 2);
  }

  const solid = [],
    add = (m) => {
      m.frustumCulled = false;
      group.add(m);
      return m;
    };
  for (const name of ['stand', 'floor', 'box', 'side_box', 'lid', 'tin'])
    for (const p of kit.parts[name]) {
      const m = add(new InstancedMesh(p.geometry, mat[p.material], max));
      m.castShadow = m.receiveShadow = true;
      m.userData.wood = p.material === 'wood' || p.material === 'end';
      solid.push(m);
    }
  const at = solid[0].instanceMatrix.setUsage(DynamicDrawUsage);
  for (const m of solid) {
    m.instanceMatrix = at;
    if (m.userData.wood) spots.forEach((s, i) => m.setColorAt(i, s.tone));
  }
  const lens = add(
    new InstancedMesh(kit.parts.side_lamp[0].geometry, new MeshBasicMaterial({ toneMapped: false }), max),
  );
  lens.instanceMatrix = at;
  spots.forEach((s, i) => lens.setColorAt(i, s.lamp));
  // each lamp glows, and lights the grass beside it
  const glow = glowPicture(),
    dots = new BufferGeometry()
      .setAttribute('position', new BufferAttribute(new Float32Array(max * 3), 3).setUsage(DynamicDrawUsage))
      .setAttribute('color', new BufferAttribute(new Float32Array(max * 3), 3).setUsage(DynamicDrawUsage));
  const halo = add(
    new Points(
      dots,
      new PointsMaterial({
        map: glow,
        size: 0.55,
        vertexColors: true,
        sizeAttenuation: true,
        toneMapped: false,
        ...GLOW,
      }),
    ),
  );
  halo.renderOrder = 4;
  const flatQuad = new PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    spill = add(new InstancedMesh(flatQuad, new MeshBasicMaterial({ map: glow, toneMapped: false, ...GLOW }), max));
  spill.renderOrder = 1;
  spots.forEach((s, i) => spill.setColorAt(i, s.lamp));

  // a small light floats over every hive that wants a visit, so it is seen across the whole yard
  const ball = add(new InstancedMesh(new SphereGeometry(1, 20, 14), new MeshBasicMaterial({ toneMapped: false }), max));
  ball.instanceMatrix.setUsage(DynamicDrawUsage);
  spots.forEach((s, i) => ball.setColorAt(i, s.lamp));
  const air = new BufferGeometry()
      .setAttribute('position', new BufferAttribute(new Float32Array(max * 3), 3).setUsage(DynamicDrawUsage))
      .setAttribute('color', dots.attributes.color.clone().setUsage(DynamicDrawUsage)),
    aura = add(new Points(air, halo.material.clone()));
  aura.material.size = 0.9;
  aura.renderOrder = 5;

  // under every hive the ground is dark: no sky reaches it
  const under = add(
    new InstancedMesh(flatQuad, new MeshBasicMaterial({ map: dusk(), transparent: true, depthWrite: false }), max),
  );
  under.renderOrder = -1;

  // a ring on the grass round every hive that wants a visit
  const ringOf = new RingGeometry(0.44, 0.5, 64).rotateX(-Math.PI / 2),
    ring = add(
      new InstancedMesh(
        ringOf,
        new MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, opacity: 0.95 }),
        max,
      ),
    );
  ring.instanceMatrix.setUsage(DynamicDrawUsage);
  ring.renderOrder = 2;
  spots.forEach((s, i) => ring.setColorAt(i, s.lamp));

  // ---- the ground: grass, a trodden path round every zone, and a line round the zone in the colour of its worst lamp
  const ground = new Mesh(
      new PlaneGeometry(2, 2).rotateX(-Math.PI / 2),
      new MeshStandardMaterial({
        map: meadow(touchy ? 512 : 1024),
        roughness: 1,
        transparent: true,
        depthWrite: false,
      }),
    ),
    land = {
      uReach: { value: 3 },
      uN: { value: 0 },
      uPlot: { value: Array.from({ length: MANY }, () => new Vector4()) },
      uEdge: { value: Array.from({ length: MANY }, () => new Color()) },
      uHot: { value: new Array(MANY).fill(0) },
      uCrown: { value: Array.from({ length: CROWNS }, () => new Vector3()) }, // x, z, how wide
    };
  ground.receiveShadow = true;
  ground.renderOrder = -2;
  ground.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, land);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vG;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvG = (modelMatrix * vec4(position, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
        varying vec3 vG; uniform float uReach; uniform int uN; uniform vec4 uPlot[${MANY}]; uniform vec3 uEdge[${MANY}]; uniform float uHot[${MANY}]; uniform vec3 uCrown[${CROWNS}]; vec3 edge = vec3(0.0); float sun = 1.0;
        ${CLOUD}
        float toPlot(vec2 p, vec4 r) { vec2 q = abs(p - 0.5 * (r.xy + r.zw)) - 0.5 * (r.zw - r.xy) + 0.3; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.3; }`,
      )
      .replace(
        '#include <map_fragment>',
        `#ifdef USE_MAP
        vec3 near = texture2D(map, vG.xz * 0.25, -0.7).rgb;
        float wide = 0.6 * cloud(vG.xz * 0.55 + 7.0) + 0.4 * cloud(vG.xz * 1.7 + 19.0);
        vec3 grass = near * mix(vec3(0.74, 0.86, 0.66), vec3(1.42, 1.42, 0.98), wide);
        float d = 9.0;
        for (int i = 0; i < ${MANY}; i++) {
          if (i >= uN) break;
          float k = toPlot(vG.xz, uPlot[i]);
          d = min(d, k);
          float line = smoothstep(0.050, 0.030, abs(k)) * mix(0.55, 1.0, uHot[i]);
          edge += uEdge[i] * line * 0.9;
          diffuseColor.a = 1.0;
          grass = mix(grass, uEdge[i], line) * (1.0 - 0.7 * line);
        }
        if (d > -0.5 && d < 1.8) { // the trodden way: a cheap phone works this out only where the way is
          float grit = 0.5 * cloud(vG.xz * 21.0) + 0.3 * cloud(vG.xz * 47.0) + 0.2 * cloud(vG.xz * 5.0);
          vec3 earth = mix(vec3(0.150, 0.105, 0.062), vec3(0.330, 0.250, 0.160), smoothstep(0.10, 0.90, grit)) * (0.8 + 0.4 * wide);
          grass = mix(grass, earth, smoothstep(0.10, 0.34, d + 0.5 * (cloud(vG.xz * 4.3) - 0.5) - 0.9 * (near.g - 0.12)) * (1.0 - smoothstep(0.80, 1.12, d + 0.6 * (cloud(vG.xz * 3.1 + 5.0) - 0.5) + 0.9 * (near.g - 0.12))));
        }
        float crown = 0.0;
        for (int i = 0; i < ${CROWNS}; i++) crown = max(crown, 1.0 - smoothstep(0.55, 1.0, distance(vG.xz, uCrown[i].xy) / max(uCrown[i].z, 0.01)));
        if (crown > 0.0) sun = 1.0 - crown * leaves(vG.xz);
        diffuseColor.rgb *= grass;
        #endif
        diffuseColor.a = 1.0 - smoothstep(uReach * 3.2, uReach * 6.0, length(vG.xz));`,
      )
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += edge;')
      .replace('#include <lights_physical_fragment>', DULL)
      .replace(
        '#include <aomap_fragment>',
        '#include <aomap_fragment>\n reflectedLight.directDiffuse *= mix(0.16, 1.0, sun);',
      );
  };
  const blades = grass();
  group.add(ground);
  for (const o of things) {
    o.object.position.set(o.x, 0, o.z);
    group.add(o.object);
  }

  // ---- painted boards at the corner of the zones
  const posts = new Group(),
    wood = mat.wood.clone();
  wood.color.set('#d8c4a4');
  group.add(posts);
  const boardSize = () => clamp(0.62 + reach * 0.045, 0.7, 1.15);
  function raise() {
    for (const o of [...posts.children]) {
      posts.remove(o);
      o.traverse((q) => {
        if (q.isMesh) {
          q.geometry.dispose();
          for (const m of [q.material].flat())
            if (m !== wood) {
              m.map?.dispose();
              m.dispose();
            }
        }
      });
    }
    plots.forEach((p, k) => {
      const g = new Group(),
        size = boardSize(),
        leg = new Mesh(new CylinderGeometry(0.018, 0.022, 0.86 * size, 10), wood),
        face = new Mesh(new BoxGeometry(0.62 * size, 0.31 * size, 0.018), [
          wood,
          wood,
          wood,
          wood,
          new MeshStandardMaterial({ map: board(names[k]), roughness: 0.7 }),
          wood,
        ]);
      leg.position.y = 0.43 * size;
      face.position.set(0, 0.72 * size, 0.024);
      for (const m of [leg, face]) m.castShadow = m.receiveShadow = true;
      g.add(leg, face);
      g.position.set(p[0] - 0.1, 0, p[3] + 0.04);
      g.rotation.y = az;
      posts.add(g);
    });
  }

  // ---- fruit trees stand just outside the picture: only the shade of their leaves falls on the yard, never on a zone
  const crowns = land.uCrown.value;
  function plant() {
    [
      [-0.96, -0.62, 0.7],
      [0.98, -0.86, 0.66],
      [-1.06, 0.72, 0.62],
      [1.12, 0.56, 0.6],
      [0.1, -1.24, 0.6],
      [0.3, 1.16, 0.55],
    ].forEach(([x, y, w], i) => crowns[i].set(x * reach, y * reach, w * reach));
  }
  // ---- bushes behind the yard and on both sides of it: they frame it, and leave the paths and the painted boards free
  const green = hedge({ cards: touchy ? 70 : 130 }),
    foot = add(new InstancedMesh(flatQuad, under.material, 40)); // the ground is dark under a bush as well
  foot.renderOrder = -1;
  green.parts.forEach(add);
  function border() {
    const r = seeded(29),
      list_ = [],
      put = (x, z) => {
        const wide = 0.5 + 0.32 * r();
        if (r() < 0.22) return; // a gap to go through
        list_.push({ x: x + 0.3 * (r() - 0.5), z: z + 0.3 * (r() - 0.5), r: wide, h: wide * (1.25 + 0.35 * r()) });
      },
      [x0, x1, z0, z1] = [area.x0 - 1.5, area.x1 + 1.35, area.z0 - 1.75, area.z1 + (list.length > 8 ? 0.4 : -0.6)]; // a small yard is looked at from close by
    for (let x = x0; x <= x1; x += 1.05) put(x, z0);
    for (let z = z0 + 1.1; z <= z1; z += 1.15) {
      put(x0, z);
      put(x1, z);
    }
    green.grow(list_);
    list_
      .slice(0, 40)
      .forEach((b, i) =>
        foot.setMatrixAt(i, M.compose(P.set(b.x, 0.004, b.z), Q.identity(), S.set(b.r * 3.1, 1, b.r * 3.1))),
      );
    foot.count = Math.min(40, list_.length);
    foot.instanceMatrix.needsUpdate = true;
  }
  /** How much sun reaches a blade of grass at (x, y): 1 all of it, 0 none. */
  const sunAt = (x, y) =>
    1 -
    leaves(x, y) *
      Math.max(...crowns.map((c) => 1 - smooth(0.55, 1, Math.hypot(x - c.x, y - c.y) / Math.max(c.z, 0.01))));

  const swarm = new Swarm(kit.parts.worker_far, bee, Math.min(max, 12) * bees, false).addTo(group),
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
  // ---- names over the hives: they keep their size on the screen, however far the camera stands
  const NAME = 0.84, // how high over the ground a name points
    POINTER = 8; // and how far above that its letters begin, in px
  /** The names that ``seen`` finds a place for, with the room each takes; the others are put away. */
  const plates = (seen) =>
    (tags || []).flatMap((t, i) => {
      const b = t.firstElementChild,
        at = b && i < list.length && seen(i);
      t.toggleAttribute('data-out', !at);
      return at ? [{ t, i, x: at[0], y: at[1], w: b.offsetWidth, h: b.offsetHeight, up: 0 }] : [];
    });
  /** No two names lie over each other: from the front of the yard to the back, each is lifted above those already placed. */
  function stack(names) {
    names.sort((a, b) => b.y - a.y);
    names.forEach((n, k) => {
      n.up = 0;
      for (let more = true, tries = 0; more && tries < 8; tries++) {
        more = false;
        for (const q of names.slice(0, k)) {
          const beside = Math.abs(q.x - n.x) >= (q.w + n.w) / 2 + 4,
            above = q.y - q.up - q.h - 5; // the lowest place over that name
          if (beside || n.y - n.up <= above || n.y - n.up - n.h >= q.y - q.up + 5) continue;
          n.up = n.y - above;
          more = true;
        }
      }
      if (n.up > 3 * n.h) n.up = 0; // in a very full yard names may touch rather than float away from their hives
    });
  }
  /** A zone's name stands over its painted board; in a narrow picture beside its middle, where there is room. */
  const slim = () => host.clientWidth < 440,
    signAt = (k) => {
      const [x0, z0, , z1] = plots[k];
      return slim() ? P.set(x0 - 0.1, 0.02, (z0 + z1) / 2) : P.set(x0 - 0.1, 0.72 * boardSize(), z1 + 0.06);
    };
  /** How far back the camera must stand for a piece of the ground to fit, hives and names and all, and where its middle then is. */
  const fit = (area) => {
    const tall = 0.8,
      corner = [],
      inside = (s) => s.x > area.x0 && s.x < area.x1 && s.z > area.z0 && s.z < area.z1,
      named = plates((i) => inside(spots[i]) && [0, 0]);
    for (const x of [area.x0, area.x1])
      for (const d of [area.z0, area.z1])
        for (const y of [0, d > 0 && rows > 1 ? 0.5 : tall]) corner.push(new Vector3(x, y, d));
    const [bx0, by0, bx1, by1] = safe?.() || [0, 0, host.clientWidth || 1, host.clientHeight || 1],
      shape = (bx1 - bx0) / (by1 - by0),
      back = new Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)),
      right = new Vector3(Math.cos(az), 0, -Math.sin(az)),
      up = new Vector3().crossVectors(back, right),
      mid = new Vector3(0, 0.3, 0),
      t = 2 * Math.tan((fov * Math.PI) / 360),
      dots_ = (by1 - by0) / t; // px in one unit of the picture plane
    let far = 4 * reach,
      w = 1,
      h = 1;
    for (let k = 0; k < 14; k++) {
      let x0 = 9,
        x1 = -9,
        y0 = 9,
        y1 = -9;
      const on = (p) => {
        A.copy(p).sub(mid);
        const deep = far - A.dot(back);
        return [A.dot(right) / deep, A.dot(up) / deep];
      };
      for (const c of corner) {
        const [px, py] = on(c);
        x0 = Math.min(x0, px);
        x1 = Math.max(x1, px);
        y0 = Math.min(y0, py);
        y1 = Math.max(y1, py);
      }
      for (const n of named) {
        const [px, py] = on(P.set(spots[n.i].x, NAME, spots[n.i].z));
        n.x = px * dots_;
        n.y = -py * dots_;
      }
      stack(named);
      for (const n of named) {
        x0 = Math.min(x0, (n.x - n.w / 2) / dots_);
        x1 = Math.max(x1, (n.x + n.w / 2) / dots_);
        y1 = Math.max(y1, (n.up + n.h + POINTER - n.y) / dots_);
      }
      mid.addScaledVector(right, ((x0 + x1) / 2) * far * 0.9).addScaledVector(up, ((y0 + y1) / 2) * far * 0.9);
      const need = Math.max((x1 - x0) / (t * shape), (y1 - y0) / t) * 1.06;
      far = lerp(far, far * need, 0.75);
      w = h = 0;
      if (k > 11) {
        h = far * t;
        w = h * shape;
      }
    }
    return { at: mid, az, el, fov, w, h, light: Math.max(0.9, reach * 1.12), open: 0 };
  };
  const close = () => {
    const s = spots[one] || spots[0];
    return {
      at: new Vector3(s.x, 0.4, s.z),
      az,
      el: 0.6,
      fov,
      w: 2.4,
      h: 1.7,
      light: Math.max(0.9, reach * 1.12),
      open: 0,
    };
  };
  const plot = () => {
    const p = plots[zone];
    return p ? { ...fit({ x0: p[0], z0: p[1], x1: p[2], z1: p[3] }), light: Math.max(0.9, reach * 1.12) } : fit(area);
  };
  const stage = openStage(host, {
    views: { all: () => fit(area), one: close, zone: plot },
    view: 'all',
    safe,
    pointer,
    update,
    sway: 0.03,
    tiltRange: [-0.2, 0.45],
    turnRange: 1.1,
    exposure: 1.3,
    sky: true,
    shadow: zones.length ? 4096 : 2048,
  });
  stage.scene.add(group);
  stage.scene.fog = new Fog(paper, 5, 40);
  stage.key.color.set('#fff0d6'); // the sun of a clear morning
  stage.key.intensity = 4.7;
  stage.scene.environmentIntensity = 0.72;
  if (blades) group.add(blades);

  function grass() {
    // a tuft of five blades, each bent in three pieces, as high as it is told to be; its seat says where it stands and how it sways
    const n = touchy ? 5000 : 22000,
      r = seeded(3),
      at = [],
      face = [];
    for (let k = 0; k < 5; k++) {
      const a = (k / 5) * TAU + r(),
        turn = r() * TAU,
        out = 0.12 + 0.3 * r(),
        tall = 0.62 + 0.38 * r(),
        w = 0.03 + 0.018 * r(),
        i = at.length / 3;
      for (const [side, y] of [
        [-1, 0],
        [1, 0],
        [-0.72, 0.55],
        [0.72, 0.55],
        [0, 1],
      ])
        at.push(
          Math.cos(a) * out * (0.4 + y * y) + Math.cos(turn) * side * w,
          y * tall,
          Math.sin(a) * out * (0.4 + y * y) + Math.sin(turn) * side * w,
        );
      face.push(i, i + 1, i + 2, i + 1, i + 3, i + 2, i + 2, i + 3, i + 4);
    }
    const g = new BufferGeometry()
      .setAttribute('position', new BufferAttribute(new Float32Array(at), 3))
      .setAttribute('normal', new BufferAttribute(new Float32Array(at.map((_, i) => (i % 3 === 1 ? 1 : 0))), 3));
    g.setIndex(face);
    const seat = new InstancedBufferAttribute(new Float32Array(n * 4), 4),
      m = new MeshStandardMaterial({ roughness: 0.9, side: DoubleSide }),
      mesh = new InstancedMesh(g, m, n);
    g.setAttribute('aSeat', seat);
    mesh.frustumCulled = false;
    mesh.receiveShadow = true;
    const time = { uTime: { value: 0 } };
    mesh.userData.time = time;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, time);
      s.vertexShader = s.vertexShader
        .replace(
          '#include <common>',
          '#include <common>\nattribute vec4 aSeat; uniform float uTime; varying float vUp; varying float vSun;',
        )
        .replace(
          '#include <begin_vertex>',
          'vUp = position.y; vSun = aSeat.z;\n vec3 transformed = position; transformed.x += position.y * position.y * 0.09 * sin(uTime * 1.3 + aSeat.w * 6.3 + aSeat.x);',
        );
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vUp; varying float vSun;')
        .replace('#include <map_fragment>', 'diffuseColor.rgb *= 0.38 + 0.66 * vUp;')
        .replace('#include <lights_physical_fragment>', DULL)
        .replace('#include <aomap_fragment>', 'reflectedLight.directDiffuse *= mix(0.16, 1.0, vSun);')
        .replace(
          '#include <normal_fragment_begin>',
          'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;',
        );
    };
    mesh.userData.seat = seat;
    return mesh;
  }
  function sow() {
    // tall outside the zones, mown inside them, thin on the paths, and none through the wood
    if (!blades) return;
    const r = seeded(5),
      n = blades.count,
      tone = new Color(),
      R = reach * 1.5 + 0.8,
      big = clamp(reach / 2.6, 0.9, 1.5),
      m4 = new Matrix4(),
      stands = [...spots.slice(0, list.length), ...things],
      toPlot = (x, y, p) => {
        const a = Math.max(p[0] - x, x - p[2]),
          b = Math.max(p[1] - y, y - p[3]);
        return Math.max(a, b);
      };
    for (let i = 0; i < n; i++) {
      let x = 0,
        y = 0,
        mown = false;
      for (let k = 0; k < 6; k++) {
        const q = r() ** 0.62 * R * (0.75 + 0.6 * r()), // thinner and thinner outwards, without an edge
          a = r() * TAU;
        x = q * Math.cos(a) * 1.12;
        y = q * Math.sin(a);
        const d = plots.length ? Math.min(...plots.map((p) => toPlot(x, y, p))) : 9,
          near = Math.min(...stands.map((s) => Math.max(Math.abs(x - s.x) / 0.25, Math.abs(y - s.z) / 0.3)));
        mown = d < 0.08 || near < 2.4; // round a hive too, or the ring about it could not be seen
        if (d > 0.1 && d < 0.95 && r() < 0.93) continue;
        if (near > 1) break;
      }
      const tall = (mown ? 0.024 + 0.022 * r() : 0.05 + 0.065 * r() ** 1.6) * big,
        wide = 0.6 * cloud(x * 0.55 + 7, y * 0.55 + 7) + 0.4 * cloud(x * 1.7 + 19, y * 1.7 + 19);
      m4.compose(
        P.set(x, 0, y),
        Q.setFromAxisAngle(UP, r() * TAU),
        S.set(tall * (mown ? 1.5 : 1), tall, tall * (mown ? 1.5 : 1)),
      );
      blades.setMatrixAt(i, m4);
      blades.setColorAt(
        i,
        r() < 0.05
          ? tone.setHSL(0.135 + 0.02 * r(), 0.42, 0.5 + 0.12 * r(), SRGBColorSpace)
          : tone.setHSL(
              0.25 - 0.045 * wide - 0.03 * r(),
              0.42 + 0.14 * r(),
              0.3 + 0.1 * wide + 0.12 * r(),
              SRGBColorSpace,
            ),
      );
      blades.userData.seat.setXYZW(i, x, y, sunAt(x, y), r());
    }
    blades.instanceMatrix.needsUpdate = blades.instanceColor.needsUpdate = blades.userData.seat.needsUpdate = true;
  }
  // ---- the round of the day: chevrons on the grass from hive to hive, in the order they are opened
  let walk = null, // the line on the ground
    round = [], // the hives on it, first to last
    pace = 0;
  function route(order = []) {
    round = order.filter((i) => i < list.length);
    if (walk) {
      group.remove(walk);
      walk.geometry.dispose();
      walk.material.map.dispose();
      walk.material.dispose();
      walk = null;
    }
    if (round.length) {
      // the keeper walks behind the rows and stops behind each hive, never in front of its door; from row to row he goes through a gap
      const behind = 0.5,
        gap = spread[0] / 2,
        [first] = round,
        p = plots[list[first].zone ?? 0],
        way = [[(p ? p[0] : spots[first].x - 1) - 0.42, spots[first].z - behind]];
      for (const i of round) {
        const { x, z: d } = spots[i],
          [px, pz] = way.at(-1),
          to = d - behind;
        if (Math.abs(to - pz) > spread[1] / 2) {
          const through = px + (x < px - 0.1 ? -gap : gap);
          way.push([through, pz], [through, to]);
        }
        way.push([x, to]);
      }
      let line = way.filter((q, i) => !i || Math.hypot(q[0] - way[i - 1][0], q[1] - way[i - 1][1]) > 0.02);
      for (let k = 0; k < 3; k++)
        line = line.flatMap((q, i) => {
          const n = line[i + 1];
          if (!n) return [q];
          const long = Math.hypot(n[0] - q[0], n[1] - q[1]),
            cut = Math.min(0.25, 0.16 / Math.max(long, 1e-6)); // round corners, straight ways between them
          return [
            i ? [lerp(q[0], n[0], cut), lerp(q[1], n[1], cut)] : q,
            [lerp(q[0], n[0], 1 - cut), lerp(q[1], n[1], 1 - cut)],
            ...(i === line.length - 2 ? [n] : []),
          ];
        });
      const wide = 0.05 + 0.013 * reach,
        pos = [],
        uv = [],
        face = [];
      let long = 0;
      line.forEach((q, i) => {
        const a = line[Math.max(0, i - 1)],
          b = line[Math.min(line.length - 1, i + 1)],
          dx = b[0] - a[0],
          dz = b[1] - a[1],
          l = Math.hypot(dx, dz) || 1;
        if (i) long += Math.hypot(q[0] - a[0], q[1] - a[1]);
        for (const side of [-1, 1]) {
          pos.push(q[0] - (side * wide * dz) / l, 0.05, q[1] + (side * wide * dx) / l);
          uv.push(long / (wide * 4), side < 0 ? 0 : 1);
        }
        if (i) face.push(2 * i - 2, 2 * i, 2 * i - 1, 2 * i - 1, 2 * i, 2 * i + 1);
      });
      const g = new BufferGeometry()
        .setAttribute('position', new BufferAttribute(new Float32Array(pos), 3))
        .setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
      g.setIndex(face);
      walk = new Mesh(
        g,
        new MeshBasicMaterial({
          map: chevrons(),
          transparent: true,
          depthWrite: false,
          side: DoubleSide,
          toneMapped: false,
        }),
      );
      walk.renderOrder = 3;
      group.add(walk);
    }
    stage?.wake();
  }
  let shape = '',
    wording = ''; // what the names over the hives say
  function set(next, zonesNow = names) {
    list = next.slice(0, max);
    names = zonesNow.slice(0, MANY);
    const was = shape,
      said = wording;
    shape = `${list.length}|${names.join('|')}|${list.map((h) => h.zone ?? 0).join('')}`;
    wording = (tags || []).map((t) => t.textContent).join('|');
    const many = shape !== was;
    if (many) {
      layout();
      sow();
      raise();
      plant();
      border();
      ground.scale.setScalar(reach * 6.2);
      land.uReach.value = reach;
      land.uN.value = plots.length;
      plots.forEach((p, k) => land.uPlot.value[k].set(...p));
      stage.scene.fog.near = reach * 5;
      stage.scene.fog.far = reach * 22;
    }
    spots.forEach((s, i) => {
      s.want = i < list.length ? 1 : 0;
      const k = list[i]?.state || 'none';
      s.goal.set(LAMP[k]);
      s.dim = k === 'none' ? 0.18 : k === 'ok' ? 0.55 : 1;
    });
    plots.forEach((_, k) => {
      // a zone wears the colour of its worst lamp
      const here = list.filter((h) => (h.zone ?? 0) === k).map((h) => h.state),
        worst = here.includes('alarm') ? 'alarm' : here.includes('watch') ? 'watch' : null;
      land.uEdge.value[k].set(worst ? LAMP[worst] : '#f3efdf');
      land.uHot.value[k] = worst === 'alarm' ? 1 : worst ? 0.5 : 0;
    });
    if (stage.still)
      for (const s of spots) {
        s.size = s.want;
        s.lamp.copy(s.goal);
        s.bright = s.dim;
        s.call = s.dim > 0.9 ? s.want : 0;
      }
    if (many && round.length) route(round);
    if (many || (wording !== said && stage.view === 'all')) stage.go('all'); // other names need other room
    stage.wake();
  }
  const flight = (b, t, to) => {
    const s = Math.sin(Math.PI * t),
      w = b.w + t * 9;
    return to.set(
      b.side * 0.55 * s + 0.055 * Math.sin(w * 1.7) * s,
      z.boxZ - 0.004 + b.high * s ** 1.35 + 0.035 * Math.sin(w * 2.3) * s,
      z.L / 2 + 0.02 + b.far * s ** 0.9,
    );
  };
  function update(dt, now) {
    const pos = dots.attributes.position,
      col = dots.attributes.color,
      pulse = stage?.still ? 1 : 1 + 0.12 * Math.sin(now / 420);
    let n = 0;
    spots.forEach((s, i) => {
      s.size = Math.abs(s.want - s.size) < 0.002 ? s.want : lerp(s.size, s.want, 1 - Math.exp(-dt * (6 - 0.03 * i)));
      if (s.size > 0) n = i + 1;
      const q = 1 - Math.exp(-dt * 6);
      s.lamp.lerp(s.goal, q);
      s.bright = lerp(s.bright, s.dim, q);
      const k = s.size * (1 + 0.18 * Math.sin(Math.PI * clamp(s.size, 0, 1)));
      M.compose(P.set(s.x, 0, s.z), Q.setFromAxisAngle(UP, s.turn), S.setScalar(Math.max(k, 1e-4)));
      M.toArray(at.array, i * 16);
      under.setMatrixAt(i, C4.compose(P.set(s.x, 0.003, s.z), Q, S.set(0.78 * s.size, 1, 0.86 * s.size)));
      A.copy(lampAt)
        .applyMatrix4(M)
        .toArray(pos.array, i * 3);
      const urgent = s.dim > 0.9 ? pulse : 1;
      lens.setColorAt(i, C2.copy(s.lamp).multiplyScalar(0.55 + 0.9 * s.bright));
      C2.copy(s.lamp)
        .multiplyScalar(s.bright * urgent * (s.size > 0.02 ? 1 : 0))
        .toArray(col.array, i * 3);
      const wide = s.dim > 0.9 ? 1.9 : 1.1;
      M.compose(P.set(s.x + 0.12, 0.004, s.z), Q.identity(), S.set(wide * s.size, 1, wide * s.size));
      spill.setMatrixAt(i, M);
      spill.setColorAt(i, C2.copy(s.lamp).multiplyScalar((s.dim > 0.9 ? 0.4 : 0.1) * s.bright * urgent));
      s.call = lerp(s.call, s.dim > 0.9 && s.want ? 1 : 0, 1 - Math.exp(-dt * 5));
      const up = 0.74 + (stage?.still ? 0 : 0.022 * Math.sin(now / 640 + i)),
        big = (0.026 + 0.008 * reach) * s.call * s.size + 1e-5;
      M.compose(P.set(s.x, up, s.z), Q.identity(), S.setScalar(big));
      ball.setMatrixAt(i, M);
      ball.setColorAt(i, C2.copy(s.lamp).multiplyScalar(1.25));
      const beat =
        s.call *
          s.size *
          (stage?.still ? 1 : 1 + 0.05 * Math.sin(now / 420)) *
          (i === one && stage?.view === 'one' ? 1.12 : 1) +
        1e-5;
      M.compose(P.set(s.x, 0.014, s.z + 0.03), Q.identity(), S.set(beat, 1, beat));
      ring.setMatrixAt(i, M);
      ring.setColorAt(i, C2.copy(s.lamp));
      P.set(s.x, up, s.z).toArray(air.attributes.position.array, i * 3);
      C2.copy(s.lamp)
        .multiplyScalar(0.55 * s.call * s.size * pulse)
        .toArray(air.attributes.color.array, i * 3);
    });
    if (walk && !stage?.still) walk.material.map.offset.x = pace = (pace - dt * 0.35) % 1;
    for (const m of [...solid, lens, spill, ball, ring, under]) m.count = n;
    under.instanceMatrix.needsUpdate = true;
    dots.setDrawRange(0, n);
    air.setDrawRange(0, n);
    ring.instanceMatrix.needsUpdate = ring.instanceColor.needsUpdate = true;
    ball.instanceMatrix.needsUpdate =
      ball.instanceColor.needsUpdate =
      air.attributes.position.needsUpdate =
      air.attributes.color.needsUpdate =
        true;
    at.needsUpdate =
      pos.needsUpdate =
      col.needsUpdate =
      lens.instanceColor.needsUpdate =
      spill.instanceMatrix.needsUpdate =
      spill.instanceColor.needsUpdate =
        true;
    const seconds = stage?.still ? 0 : now / 1000;
    if (blades) blades.userData.time.uTime.value = seconds;
    green.sway(seconds);
    swarm.begin();
    const few = Math.min(list.length, 12);
    for (let i = 0; i < few * bees; i++) {
      const b = fly[i],
        s = spots[i % few];
      if (list[i % few].still) continue; // a hive that has fallen silent: nobody at its door
      if (!stage?.still) b.t = (b.t + dt * b.speed) % 1;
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
  const C2 = new Color(),
    C4 = new Matrix4();
  // ---- where the names stand in this frame, and a click that finds the nearest hive
  const lifted = []; // how far each name stands above its usual place
  stage.on('frame', () => {
    const names = plates((i) => {
      const at = stage.where(P.set(spots[i].x, NAME, spots[i].z));
      return at[2] && at;
    });
    stack(names);
    for (const { t, i, x, y, up } of names) {
      const high = (lifted[i] = stage.still ? up : lerp(lifted[i] ?? up, up, 0.15));
      t.style.transform = `translate(${x.toFixed(1)}px, ${(y - high).toFixed(1)}px)`;
      t.style.setProperty('--up', `${high.toFixed(1)}px`); // a line ties a lifted name to its hive
      t.style.zIndex = high > 1 ? 0 : 1; // and passes behind the names in front
    }
    // a few hives seen from near: there the painted boards can be read, and a name over them would only be in the way
    const legible = (at) =>
        (0.62 * boardSize() * host.clientHeight) / (2 * at[3] * Math.tan((fov * Math.PI) / 360)) > 66,
      boards = (signs || []).map((t, k) => (t.firstElementChild && plots[k] ? [...stage.where(signAt(k))] : null)),
      spare = !slim() && boards.every((at) => !at || legible(at));
    signs?.forEach((t, k) => {
      const b = t.firstElementChild,
        at = boards[k];
      t.toggleAttribute('data-out', spare || !at?.[2]);
      if (spare || !at?.[2]) return;
      const w = b.offsetWidth,
        h = b.offsetHeight;
      let x = at[0] - (slim() ? w / 2 + 4 : 0);
      for (const q of names)
        if (
          Math.abs(q.x - x) < (q.w + w) / 2 + 4 &&
          Math.abs(q.y - q.up - POINTER - q.h / 2 - at[1]) < (q.h + h) / 2 + 3
        )
          x = q.x - (q.w + w) / 2 - 6; // a hive that calls comes first: the zone's name steps aside
      t.style.transform = `translate(${Math.max(w / 2 + 6, x).toFixed(1)}px, ${at[1].toFixed(1)}px)`;
    });
  });
  const surface = pointer || host;
  let start = null;
  surface.addEventListener('pointerdown', (e) => {
    start = [e.clientX, e.clientY];
  });
  surface.addEventListener('pointerup', (e) => {
    if (
      !start ||
      !onPick ||
      e.target.closest('button, a, input, label') ||
      Math.hypot(e.clientX - start[0], e.clientY - start[1]) > 6
    )
      return;
    const b = host.getBoundingClientRect();
    let best = null,
      near = 90;
    for (let i = 0; i < list.length; i++) {
      const [x, y] = stage.where(P.set(spots[i].x, 0.26, spots[i].z)),
        d = Math.hypot(x - e.clientX + b.left, y - e.clientY + b.top);
      if (d < near) {
        near = d;
        best = i;
      }
    }
    if (best != null) onPick(best, list[best]);
  });
  set(hives, zones);
  for (const s of spots) {
    s.size = s.want;
    s.lamp.copy(s.goal);
    s.bright = s.dim;
    s.call = s.dim > 0.9 ? s.want : 0;
  }
  stage.resize();
  stage.go('all', true);
  stage.loaded();
  return Object.assign(stage, {
    set,
    /** The round of the day: the numbers of the hives in the order they are opened; none takes the line away. */
    route,
    /** The camera goes to one hive (its number), to one zone ({ zone }), or back to the whole yard. */
    look(to) {
      if (to == null) stage.go('all');
      else if (typeof to === 'number') {
        one = to;
        stage.go('one');
      } else {
        zone = to.zone;
        stage.go('zone');
      }
    },
  });
}
