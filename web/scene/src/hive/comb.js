// The comb seen close: every cell of the middle frame, what lies in it, and the fine relief of wax that a close look needs.
// All of it is a drawing of what to look for. The plan of the healthy comb comes from the model (hive.json); the others are drawn from it.
import {
  BufferGeometry,
  CatmullRomCurve3,
  Color,
  Float32BufferAttribute,
  Group,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  ShaderChunk,
  SphereGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { TAU, clamp, lerp, seeded, tile } from '../kit.js';

/* What an opened comb can look like. The page chooses.
     ok     a laying queen: eggs, round them larvae, round those flat brown caps
     lost   the queen gone for some days: no eggs, no small larvae, a few queen cells hanging down
     laying no queen for weeks, so workers lay: several eggs to a cell, many of them on its walls, and what comes of them is drones,
            whose caps stand up like bullets out of cells built for workers
     sick   a brood disease: caps sunken or holed, larvae yellow and brown, gaps everywhere
     mite   the healthy comb with mites on some of the bees
     dead   the healthy comb, and dead bees before the door
     empty  the colony gone: no bee, no honey, hardly any brood, and the silk and droppings of wax moth larvae
   And one that no hive shows, only the pictures of how the microphone is put in: drawn, a clean comb that nobody has used yet. */
export const COMBS = ['ok', 'lost', 'laying', 'sick', 'mite', 'dead', 'empty'];
export const QUEENLESS = ['lost', 'laying', 'empty', 'drawn'];
export const NEST = { u: -0.056, v: -0.034, r: 0.021 }; // where the queen laid last, from the middle of the comb
export const CAPS = { u: 0.088, v: -0.058 }; // a patch of caps, clear of the queen and of where she laid last
export const ROYAL = [
  [0.03, -0.03, 1],
  [0, -0.043, 0.86],
  [-0.112, -0.072, 0.94],
]; // the queen cells: along, up, size

const M = new Matrix4(),
  N = new Matrix4(),
  E = new Matrix4();
const PITCH = 5.35e-3,
  R = PITCH / Math.sqrt(3); // from the middle of a cell to its corner

/** What every cell holds for one look of the comb: [kind, [x, y, u, chance, age]]. */
function contents(kit, look) {
  const r = seeded(look === 'sick' ? 77 : 41),
    out = [];
  for (const [x, y, up, kind, chance] of kit.plan.cells) {
    const u = -y / 1e5,
      v = up / 1e5 - kit.size.combZ,
      nest = kind === 1 || kind === 5 || kind === 0,
      far = Math.hypot(u - NEST.u, (v - NEST.v) * 1.12) + 0.0022 * (r() - 0.5),
      q = r(),
      c = [x / 1e5, up / 1e5, u, chance / 99, clamp(0.72 + 0.4 * (chance / 99), 0, 1)];
    let k = { 0: 'open', 1: 'brood', 2: 'honey', 3: 'nectar', 4: 'pollen', 5: 'larva' }[kind];
    if (nest && look === 'ok') {
      // she lays outwards from the middle: eggs, then larvae, each ring a day or two older, then caps
      if (far < NEST.r) k = q < 0.95 ? 'egg' : 'open';
      else if (far < NEST.r + 0.013) {
        k = q < 0.95 ? 'larva' : 'open';
        c[4] = clamp(0.34 + 0.62 * ((far - NEST.r) / 0.013), 0.3, 1);
      } else if (k === 'open') k = q < 0.5 ? 'egg' : 'larva';
    }
    if (nest && look === 'lost') {
      if (far < NEST.r + 0.013)
        k = q < 0.12 && far > 0.013 ? 'nectar' : 'open'; // where she laid last there is nothing at all
      else if (k === 'larva') k = 'open';
      else if (k === 'brood' && q < 0.13) k = 'open';
    }
    if (nest && look === 'laying') {
      // workers lay where they please; the last brood of the queen has long hatched
      if (far < NEST.r + 0.013) k = q < 0.8 ? 'eggs' : q < 0.88 ? 'bullet' : 'open';
      else if (k === 'larva') k = q < 0.4 ? 'larva' : q < 0.75 ? 'eggs' : 'open';
      else if (k === 'brood') k = q < 0.3 ? 'bullet' : q < 0.5 ? 'eggs' : q < 0.62 ? 'larva' : 'open';
    }
    if (nest && look === 'sick') {
      if (far < NEST.r) k = q < 0.5 ? 'egg' : 'open';
      else if (k === 'larva') k = q < 0.55 ? 'rotten' : 'larva';
      else if (k === 'brood')
        k = q < 0.17 ? 'open' : q < 0.31 ? 'rotten' : q < 0.44 ? 'sunken' : q < 0.55 ? 'holed' : 'brood';
    }
    if (look === 'drawn') k = 'open';
    if (look === 'empty') {
      // a colony that leaves drinks its honey first; a little pollen and a few caps are what stays
      if (k === 'pollen') k = q < 0.4 ? 'pollen' : 'open';
      else k = k === 'brood' && q < 0.05 ? 'brood' : 'open';
    }
    out.push([k, c]);
  }
  return out;
}

/** The eggs of laying workers in one cell, two to eight: where each stands on the floor or the wall, which way it leans and how far. */
function clutch(r) {
  return Array.from({ length: 2 + Math.floor(r() * 6.99) }, () => {
    const a = r() * TAU,
      wall = r() < 0.34, // their bodies are too short to reach the floor every time
      far = wall ? 0.0022 : 0.0017 * Math.sqrt(r());
    return [
      wall ? -0.0072 + 0.0034 * r() : FLOOR + 0.0002 + 0.42 * far,
      far * Math.cos(a),
      far * Math.sin(a),
      wall ? a + Math.PI + 0.9 * (r() - 0.5) : r() * TAU,
      wall ? 0.5 + 0.7 * r() : 0.25 + 1.05 * r(),
    ];
  });
}

/** What wax moth larvae leave on an empty comb: tunnels of white silk that wander over the cells, and black droppings along them. */
function silk(kit) {
  const r = seeded(19),
    g = new Group(),
    lift = kit.size.combT / 2,
    white = (opacity) =>
      new MeshStandardMaterial({
        color: '#fffaf0',
        emissive: '#6b6455',
        roughness: 0.7,
        transparent: true,
        opacity,
        depthWrite: false,
      }),
    threads = [],
    tunnels = [],
    paths = [
      [0.05, -0.022, 0.5, 13],
      [0.13, -0.07, 2.9, 11],
      [0.062, -0.082, 0.2, 10],
      [0.108, -0.034, 4.4, 8],
    ].map(([u, v, a, n]) => {
      const way = [];
      for (let i = 0; i < n; i++) {
        way.push(new Vector3(lift + 0.0006 + 0.0007 * r(), v, u));
        a += (r() - 0.5) * 1.7;
        u = clamp(u + Math.cos(a) * 0.0085, 0.025, 0.175);
        v = clamp(v + Math.sin(a) * 0.0075, -0.1, -0.008);
      }
      return new CatmullRomCurve3(way);
    });
  for (const path of paths) {
    const long = path.getLength(),
      steps = Math.round(long / 0.0012),
      tunnel = new TubeGeometry(path, steps, 0.0034, 9);
    // no tunnel is round: it swells and thins, and lies flat on the wax
    const at = tunnel.attributes.position;
    for (let i = 0; i <= steps; i++) {
      const p = path.getPointAt(i / steps),
        q = 0.62 + 0.3 * Math.sin(i * 0.31 + long * 90) + 0.25 * r();
      for (let k = 0; k <= 9; k++) {
        const j = i * 10 + k;
        at.setXYZ(j, p.x + (at.getX(j) - p.x) * 0.42, p.y + (at.getY(j) - p.y) * q, p.z + (at.getZ(j) - p.z) * q);
      }
    }
    tunnel.computeVertexNormals();
    tunnels.push(tunnel);
    for (let k = 0; k < long / 0.00115; k++) {
      // one thread: it follows its tunnel for a while, from one wall of it to the other
      const t0 = r() * 0.86,
        far = (0.006 + 0.02 * r()) / long,
        wide = 0.0036 * (0.45 + 0.75 * r()),
        turn = r() * TAU,
        some = Array.from({ length: 6 }, (_, i) => {
          const q = turn + i * (0.7 + 0.7 * r());
          return path
            .getPointAt(clamp(t0 + (far * i) / 5, 0, 1))
            .add(new Vector3(0.0009 * (1 + Math.sin(q)), wide * Math.cos(q), wide * Math.sin(q * 0.8 + k)));
        });
      threads.push(new TubeGeometry(new CatmullRomCurve3(some), 12, 0.00006 + 0.00009 * r(), 4));
    }
  }
  g.add(new Mesh(mergeGeometries(tunnels), white(0.26)), new Mesh(mergeGeometries(threads), white(0.85))); // two things to draw, not three hundred
  const grains = new InstancedMesh(
    new SphereGeometry(1, 8, 6),
    new MeshStandardMaterial({ color: '#1d130c', roughness: 0.9 }),
    210,
  );
  for (let i = 0; i < 210; i++) {
    const p = paths[i % paths.length].getPointAt(r()),
      s = 0.0003 + 0.00034 * r();
    M.makeRotationX(r() * TAU).scale(new Vector3(s, s * 1.5, s));
    M.setPosition(p.x + 0.0009, p.y + (r() - 0.5) * 0.0085, p.z + (r() - 0.5) * 0.0085);
    grains.setMatrixAt(i, M);
  }
  grains.frustumCulled = false;
  g.add(grains);
  g.position.y = kit.size.combZ;
  return g;
}

// ---------------------------------------------------------------- the relief of wax
/** Felt of short fibres, lumps and pores: what a worker's cap is made of. */
const felt = () =>
  (felt.kept ??= tile(5, 2.6, (g, n, r) => {
    const wrap = (x, y, m, f) => {
      for (const ox of x < m ? [0, n] : x > n - m ? [0, -n] : [0])
        for (const oy of y < m ? [0, n] : y > n - m ? [0, -n] : [0]) f(x + ox, y + oy);
    };
    for (let i = 0; i < 90; i++) {
      const w = 26 + r() * 60,
        light = r() < 0.5 ? 255 : 0;
      wrap(r() * n, r() * n, w, (x, y) => {
        const q = g.createRadialGradient(x, y, 0, x, y, w);
        q.addColorStop(0, `rgba(${light},${light},${light},.13)`);
        q.addColorStop(1, `rgba(${light},${light},${light},0)`);
        g.fillStyle = q;
        g.fillRect(x - w, y - w, w * 2, w * 2);
      });
    }
    g.lineCap = 'round';
    for (let i = 0; i < 6200; i++) {
      const a = r() * TAU,
        l = 7 + r() * 26,
        bend = (r() - 0.5) * 0.9,
        light = r() < 0.56 ? 255 : 0;
      g.strokeStyle = `rgba(${light},${light},${light},${(0.1 + 0.2 * r()).toFixed(3)})`;
      g.lineWidth = 0.7 + r() * 1.5;
      wrap(r() * n, r() * n, l, (x, y) => {
        g.beginPath();
        g.moveTo(x, y);
        g.quadraticCurveTo(
          x + Math.cos(a) * l * 0.5,
          y + Math.sin(a) * l * 0.5,
          x + Math.cos(a + bend) * l,
          y + Math.sin(a + bend) * l,
        );
        g.stroke();
      });
    }
    for (let i = 0; i < 900; i++) {
      const w = 0.6 + r() * 1.5;
      g.fillStyle = `rgba(0,0,0,${(0.2 + 0.4 * r()).toFixed(3)})`;
      wrap(r() * n, r() * n, 3, (x, y) => {
        g.beginPath();
        g.arc(x, y, w, 0, TAU);
        g.fill();
      });
    }
  }));

// ---------------------------------------------------------------- sun in a cell
/* A cell is ten millimetres deep and five wide: whether the sun reaches its floor depends on how the frame is held. That is the reason to tilt it,
   so the picture works it out for every point: from there towards the light, does the line leave through the mouth of the cell or meet a wall? */
const IN_CELL = `
varying vec3 vCell; varying vec3 vUp; varying vec3 vSide; varying vec3 vOut;
vec3 cellSun(vec3 toLight) {
  float x = max(0.0, -vCell.x);
  vec2 hit = abs(vCell.yz + vec2(dot(toLight, vUp), dot(toLight, vSide)) * x / max(dot(toLight, vOut), 0.04));
  float edge = max(hit.y, hit.y * 0.5 + hit.x * 0.8660) / ${((PITCH / 2) * 0.94).toFixed(6)};
  return mix(vec3(0.31, 0.205, 0.105), vec3(1.0), max(1.0 - smoothstep(0.94, 1.03, edge), step(x, 0.0002)));
}`,
  LIT = ShaderChunk.lights_fragment_begin.replace(
    'getDirectionalLightInfo( directionalLight, directLight );',
    'getDirectionalLightInfo( directionalLight, directLight );\n directLight.color *= cellSun( directLight.direction );',
  );
/** What lies in a cell: its own places are turned and scaled, so the cell is found again from where the copy stands. */
function lies(m, surface) {
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        '#include <common>\nvarying vec3 vCell; varying vec3 vUp; varying vec3 vSide; varying vec3 vOut;',
      )
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>
      vec3 inComb = (instanceMatrix * vec4(position, 1.0)).xyz; float face = instanceMatrix[3].x > 0.0 ? 1.0 : -1.0;
      vCell = vec3(inComb.x * face - ${surface.toFixed(5)}, inComb.y - instanceMatrix[3].y, (inComb.z - instanceMatrix[3].z) * face);
      vOut = normalize(normalMatrix * vec3(face, 0.0, 0.0)); vUp = normalize(normalMatrix * vec3(0.0, 1.0, 0.0)); vSide = normalize(normalMatrix * vec3(0.0, 0.0, face));`,
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>${IN_CELL}`)
      .replace('#include <lights_fragment_begin>', LIT)
      .replace(
        '#include <aomap_fragment>',
        '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= 0.5 + 0.5 * smoothstep(-0.0098, 0.0, vCell.x); reflectedLight.indirectSpecular *= 0.55;',
      );
  };
  m.customProgramCacheKey = () => `lies ${surface}`;
  return m;
}

/**
 * Wax with that relief. Every cell takes its own cut of the tile, turned its own way, so no two caps are alike.
 *   deep   how strongly the light sees the fibres
 *   tint   how far they lighten and darken the colour
 *   plain  without it: how the same wax looks from across the frame
 */
function waxy({ deep = 0.8, tint = 0.34, scale = 62, glow = 0.12, plain = false, ...o } = {}) {
  const m = new MeshStandardMaterial({ vertexColors: true, roughness: 0.52, ...o }),
    f = (x) => x.toFixed(4);
  m.onBeforeCompile = (s) => {
    if (!plain) s.uniforms.uFelt = { value: felt() };
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        '#include <common>\nvarying vec3 vCell; varying vec3 vUp; varying vec3 vSide; varying vec3 vOut; varying vec3 vCut; varying float vFlat;',
      )
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>
      vCell = position; vFlat = abs(normal.x);
      mat3 turn = mat3(1.0); vec3 home = vec3(0.0);
      #ifdef USE_INSTANCING
        turn = mat3(instanceMatrix); home = instanceMatrix[3].xyz;
      #endif
      vOut = normalize(normalMatrix * (turn * vec3(1.0, 0.0, 0.0))); vUp = normalize(normalMatrix * (turn * vec3(0.0, 1.0, 0.0))); vSide = normalize(normalMatrix * (turn * vec3(0.0, 0.0, 1.0)));
      vCut = fract(sin(vec3(dot(home.yz, vec2(12989.8, 78233.1)), dot(home.yz, vec2(39346.7, 11135.2)), dot(home.yz, vec2(73156.3, 52235.4)))) * 43758.5453);`,
      );
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>\nuniform sampler2D uFelt; varying vec3 vCut; varying float vFlat; vec4 felt = vec4(0.5);${IN_CELL}`,
      )
      .replace(
        '#include <color_fragment>',
        plain
          ? '#include <color_fragment>'
          : `#include <color_fragment>
      {
        float a = vCut.z * 6.2832; mat2 spin = mat2(cos(a), -sin(a), sin(a), cos(a));
        vec2 face = spin * vCell.zy * ${f(scale)} + vCut.xy, wall = vec2(vCell.x, atan(vCell.y, vCell.z) * 0.0031) * ${f(scale)} + vCut.yx;
        vec4 ff = texture2D(uFelt, face), fw = texture2D(uFelt, wall);
        ff.xy = (ff.xy - 0.5) * spin + 0.5;
        felt = mix(fw, ff, smoothstep(0.25, 0.7, vFlat));
        diffuseColor.rgb *= 1.0 + ${f(tint)} * (felt.z - 0.5) * 2.0;
      }`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        plain
          ? '#include <normal_fragment_maps>'
          : `#include <normal_fragment_maps>
      {
        vec2 lean = (felt.xy - 0.5) * 2.0 * ${f(deep)};
        vec3 along = mix(vOut, vSide, smoothstep(0.25, 0.7, vFlat));
        normal = normalize(normal + along * lean.x + vUp * lean.y);
      }`,
      )
      .replace('#include <lights_fragment_begin>', LIT)
      .replace(
        '#include <aomap_fragment>',
        `#include <aomap_fragment>
      float up = smoothstep(-0.0098, 0.0, vCell.x);
      reflectedLight.directSpecular *= vec3(1.0, 0.74, 0.42); reflectedLight.indirectSpecular *= vec3(1.0, 0.74, 0.42) * (0.25 + 0.75 * up * up); reflectedLight.indirectDiffuse *= vec3(1.0, 0.95, 0.87) * (0.34 + 0.66 * up);`,
      ) // wax gives back a warm glint, and little light reaches the floor of a cell
      .replace(
        '#include <roughnessmap_fragment>',
        '#include <roughnessmap_fragment>\n roughnessFactor = clamp(roughnessFactor + 0.22 * (0.5 - felt.z), 0.04, 1.0);',
      )
      .replace(
        '#include <emissivemap_fragment>',
        `#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * diffuseColor.rgb * ${f(glow)};`,
      ); // light seeps through wax
  };
  m.customProgramCacheKey = () => (plain ? `wax ${glow}` : `wax ${deep} ${tint} ${scale} ${glow}`);
  return m;
}

// ---------------------------------------------------------------- shapes
/** A cap: rings from the wall inwards. Each ring is [how wide, how high, colour, how much it follows the hexagon]. */
function cap(rings, [top, topColour], n = 12) {
  const p = [],
    c = [],
    f = [];
  for (const [q, x, col, square] of rings)
    for (let k = 0; k < n; k++) {
      const t = (TAU * k) / n,
        far = ((t + Math.PI / 6) % (Math.PI / 3)) - Math.PI / 6, // from the nearest corner
        edge = (q * Math.cos(Math.PI / 6)) / Math.cos(Math.PI / 6 - Math.abs(far)),
        w = q * (1 - square) + edge * square;
      p.push(x, w * Math.cos(t), w * Math.sin(t));
      c.push(...col);
    }
  p.push(top, 0, 0);
  c.push(...topColour);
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
}
/**
 * An open cell. Two cells share one wall and one rounded ridge; the walls are flat, and the floor is three diamonds that meet in a point,
 * as bees build it. ``rings`` go from the ridge inwards and down: [how wide, how deep, colour].
 */
function well(rings, floor) {
  const p = [],
    c = [],
    f = [],
    corner = (k, q, x) => [x, q * Math.cos((Math.PI / 3) * k), q * Math.sin((Math.PI / 3) * k)],
    add = (at, col) => {
      p.push(...at);
      c.push(...col);
      return p.length / 3 - 1;
    },
    last = rings.length - 1;
  for (let k = 0; k < 6; k++) {
    const side = rings.map(([q, x, col], i) =>
      [k, k + 1].map((j) => add(corner(j, q, i === last ? floor.at[j % 2] : x), col)),
    );
    for (let i = 0; i < last; i++)
      f.push(side[i][0], side[i][1], side[i + 1][0], side[i][1], side[i + 1][1], side[i + 1][0]);
  }
  for (const k of [1, 3, 5]) {
    const q = rings[last][0],
      tip = add([floor.tip, 0, 0], floor.dark),
      [l, m, r] = [k, k + 1, k + 2].map((j) => add(corner(j, q, floor.at[j % 2]), floor.colour));
    f.push(tip, l, m, tip, m, r);
  }
  const g = new BufferGeometry()
    .setAttribute('position', new Float32BufferAttribute(p, 3))
    .setAttribute('color', new Float32BufferAttribute(c, 3));
  g.setIndex(f);
  g.computeVertexNormals();
  return g;
}
const FLOOR = -0.0097; // the lowest point of a cell, where an egg is glued
/** An egg: a millimetre and a half long, a little bent, thinner at the end that is glued down. */
function eggShape(along, round) {
  const line = new CatmullRomCurve3([
      new Vector3(0, 0, 0),
      new Vector3(0.00007, 0.0005, 0),
      new Vector3(0.00007, 0.00105, 0),
      new Vector3(-0.00002, 0.00155, 0),
    ]),
    p = [],
    f = [];
  for (let i = 0; i <= along; i++) {
    const t = i / along,
      q = line.getPoint(t),
      w = 0.000225 * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 4)) * (0.8 + 0.24 * t);
    for (let k = 0; k < round; k++) {
      const a = (TAU * k) / round;
      p.push(q.x + w * Math.cos(a), q.y, w * Math.sin(a));
    }
  }
  for (let i = 0; i < along; i++)
    for (let k = 0; k < round; k++) {
      const j = (k + 1) % round,
        b = i * round,
        d = b + round;
      f.push(b + k, d + k, b + j, b + j, d + k, d + j);
    }
  const g = new BufferGeometry().setAttribute('position', new Float32BufferAttribute(p, 3));
  g.setIndex(f);
  g.computeVertexNormals();
  return g;
}
/** A hole bitten or fallen into a cap: ragged, its edge torn inwards. */
function tear(seed) {
  const r = seeded(seed),
    n = 18,
    p = [0, 0, 0],
    c = [0.006, 0.003, 0.002],
    f = [];
  for (const [q, x, col] of [
    [0.00066, 0, [0.008, 0.004, 0.002]],
    [0.00092, 0.00012, [0.16, 0.075, 0.026]],
  ]) {
    const w = seeded(seed + 1);
    for (let k = 0; k < n; k++) {
      const a = (TAU * k) / n,
        d = q * (0.74 + 0.4 * w() + 0.16 * Math.sin(2 * a + seed));
      p.push(x + 0.00004 * r(), d * Math.sin(a), d * Math.cos(a));
      c.push(...col);
    }
  }
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    f.push(0, 1 + j, 1 + k, 1 + k, 1 + j, 1 + n + k, 1 + j, 1 + n + j, 1 + n + k);
  }
  const g = new BufferGeometry()
    .setAttribute('position', new Float32BufferAttribute(p, 3))
    .setAttribute('color', new Float32BufferAttribute(c, 3));
  g.setIndex(f);
  g.computeVertexNormals();
  return g;
}
/** A larva: thirteen soft rings curled into a C, head and tail nearly touching. ``folds`` 0: the slack skin of a dead one. */
function grub(along, round, folds = 13, thick = 0.00076) {
  const p = [],
    c = [],
    f = [];
  for (let i = 0; i <= along; i++) {
    const t = lerp(i / along, 0.5 - 0.5 * Math.cos((Math.PI * i) / along), 0.55), // closer rings towards the two ends
      a = -2.62 + 5.05 * t,
      fold = folds ? Math.abs(Math.cos(Math.PI * folds * t)) ** 0.7 : 0.6 + 0.4 * Math.sin(t * 17),
      w =
        thick *
        Math.max(0.02, Math.sin(Math.PI * (0.004 + 0.992 * t))) ** 0.5 *
        (0.9 + 0.13 * fold) *
        (1.04 - 0.16 * t),
      shade = 0.74 + 0.26 * fold;
    for (let k = 0; k < round; k++) {
      const q = (TAU * k) / round,
        far = 0.00122 + w * Math.cos(q),
        gut = 0.5 * Math.max(0, Math.sin(q)) ** 5 * Math.sin(Math.PI * t);
      p.push(w * Math.sin(q) * 0.96, far * Math.cos(a), far * Math.sin(a));
      c.push(0.93 * shade, (0.885 - 0.05 * gut) * shade, (0.775 - 0.2 * gut) * shade);
    }
  }
  for (let i = 0; i < along; i++)
    for (let k = 0; k < round; k++) {
      const j = (k + 1) % round,
        b = i * round,
        d = b + round;
      f.push(b + k, b + j, d + k, b + j, d + j, d + k);
    }
  const g = new BufferGeometry()
    .setAttribute('position', new Float32BufferAttribute(p, 3))
    .setAttribute('color', new Float32BufferAttribute(c, 3));
  g.setIndex(f);
  g.computeVertexNormals();
  return g;
}

let looks = null;
function cellLooks(kit, light) {
  if (looks) return looks;
  const fill = kit.parts.cell_fill[0].geometry,
    n = light ? 12 : 18,
    lying = (o) => lies(new MeshStandardMaterial(o), kit.size.combT / 2),
    pale = [0.86, 0.62, 0.29],
    wax = [0.74, 0.48, 0.18],
    // half of the ridge that two cells share: highest on the line between them
    ridge = [
      [R * 1.004, 0.00017, pale, 1],
      [R * 0.95, 0.00012, pale, 1],
      [R * 0.905, -0.00006, wax, 1],
    ],
    far = [ridge[0], ridge[2]],
    floor = { tip: FLOOR, at: [-0.0077, -0.0087], colour: [0.2, 0.088, 0.021], dark: [0.135, 0.056, 0.013] },
    deepest = [R * 0.935, -0.0082, [0.17, 0.072, 0.017]],
    tops = {
      brood: [
        [
          [R * 0.85, -0.0001, [0.27, 0.13, 0.045], 0.9],
          [R * 0.7, 0.0002, [0.4, 0.21, 0.077], 0.45],
          [R * 0.44, 0.00044, [0.455, 0.247, 0.094], 0.1],
        ],
        [0.00052, [0.47, 0.258, 0.1]],
      ],
      honey: [
        [
          [R * 0.84, 0.00003, [0.78, 0.6, 0.33], 0.85],
          [R * 0.55, 0.0003, [0.87, 0.71, 0.45], 0.3],
        ],
        [0.00028, [0.88, 0.73, 0.47]],
      ],
      bullet: [
        [
          [R * 0.88, 0.0005, [0.27, 0.13, 0.045], 0.8],
          [R * 0.8, 0.0018, [0.37, 0.19, 0.07], 0.35],
          [R * 0.63, 0.003, [0.44, 0.24, 0.092], 0.08],
          [R * 0.36, 0.0038, [0.47, 0.258, 0.1], 0],
        ],
        [0.0041, [0.48, 0.265, 0.104]],
      ],
      sunk: [
        [
          [R * 0.8, -0.00042, [0.2, 0.095, 0.034], 0.6],
          [R * 0.55, -0.00098, [0.13, 0.058, 0.022], 0.15],
          [R * 0.28, -0.0014, [0.09, 0.04, 0.016], 0],
        ],
        [-0.00152, [0.075, 0.032, 0.013]],
      ],
    },
    top = (k) => [cap([...ridge, ...tops[k][0]], tops[k][1], n), cap([...far, tops[k][0][0]], tops[k][1], 6)],
    sunk = top('sunk'),
    greasy = waxy({ roughness: 0.34, deep: 0.8, tint: 0.4 }),
    dull = waxy({ roughness: 0.34, plain: true }),
    jelly = (a, b) => new SphereGeometry(0.00142, a, b, 0, TAU, 0, Math.PI / 2).scale(1, 0.16, 1).rotateZ(-Math.PI / 2),
    white = lying({ vertexColors: true, roughness: 0.24, emissive: '#463b28', emissiveIntensity: 0.55 }),
    milk = lying({ color: '#f3ead0', roughness: 0.04, transparent: true, opacity: 0.55, depthWrite: false }),
    honeyed = lying({ color: '#8a4306', roughness: 0.17, emissive: '#3a1500', emissiveIntensity: 0.5 }),
    pearl = lying({ color: '#fffdf4', roughness: 0.22, emissive: '#8d8676', emissiveIntensity: 0.5 }),
    slack = lying({ roughness: 0.2 }),
    torn = new MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
  // name: how deep, the cell round it, and its shape and stuff twice: seen close, and seen with the whole frame
  looks = {
    open: {
      deep: 0,
      near: [
        well(
          [
            ...ridge,
            [R * 0.9, -0.0005, [0.66, 0.4, 0.13]],
            [R * 0.925, -0.0021, [0.5, 0.265, 0.07]],
            [R * 0.935, -0.0055, [0.27, 0.125, 0.03]],
            deepest,
          ],
          floor,
        ),
        waxy({ roughness: 0.5, deep: 0.34, tint: 0.24 }),
      ],
      far: [
        well([...far, [R * 0.925, -0.0028, [0.45, 0.235, 0.06]], deepest], floor),
        waxy({ roughness: 0.5, plain: true }),
      ],
    },
    brood: {
      deep: 0,
      near: [top('brood')[0], waxy({ roughness: 0.72, deep: 1, tint: 0.5, scale: 74 })],
      far: [top('brood')[1], waxy({ roughness: 0.72, plain: true })],
    },
    bullet: {
      deep: 0,
      near: [top('bullet')[0], waxy({ roughness: 0.72, deep: 1, tint: 0.5, scale: 74 })],
      far: [top('bullet')[1], waxy({ roughness: 0.72, plain: true })],
    },
    honey: {
      deep: 0,
      near: [top('honey')[0], waxy({ roughness: 0.46, deep: 0.75, tint: 0.2, scale: 58, glow: 0.16 })],
      far: [top('honey')[1], waxy({ roughness: 0.46, glow: 0.16, plain: true })],
    },
    larva: {
      deep: -0.0083,
      round: 'open',
      near: [grub(light ? 27 : 44, light ? 7 : 11), white],
      far: [grub(12, 6, 0), white],
    },
    jelly: { deep: -0.0088, near: [jelly(light ? 14 : 22, 8), milk], far: [jelly(8, 2), milk] },
    nectar: { deep: -0.003, round: 'open', near: [fill, honeyed], far: [fill, honeyed] },
    pollen: {
      deep: -0.0024,
      round: 'open',
      near: [fill, waxy({ roughness: 0.95, deep: 1.7, tint: 0.75, scale: 128, glow: 0, vertexColors: false })],
      far: [fill, waxy({ roughness: 0.95, glow: 0, plain: true, vertexColors: false })],
    },
    egg: {
      deep: FLOOR + 0.0002,
      round: 'open',
      near: [eggShape(light ? 7 : 11, light ? 7 : 10), pearl],
      far: [eggShape(3, 5), pearl],
    },
    rotten: {
      deep: -0.0079,
      round: 'open',
      near: [grub(light ? 20 : 30, light ? 7 : 10, 0, 0.00082), slack],
      far: [grub(12, 6, 0, 0.00082), slack],
    },
    sunken: { deep: 0, near: [sunk[0], greasy], far: [sunk[1], dull] },
    holed: { deep: 0, near: [sunk[0], greasy], far: [sunk[1], dull] },
    hole: { deep: -0.00142, near: [tear(3), torn], far: [tear(3), torn] },
  };
  return looks;
}

/**
 * Every cell of the middle comb, on both faces: two groups. ``light`` spares a phone some of the roundness.
 * A group's ``userData.focus(u, v, r)`` draws the cells within ``r`` of that place in full, and the rest, which are smaller than a fingernail then, plainly.
 */
export function combCells(kit, look = 'ok', light = false) {
  const L = cellLooks(kit, light),
    dust = ['#c98a2a', '#b0591a', '#8a4a1c', '#d3a03c'],
    ill = ['#d8c06a', '#c79a45', '#9a6a2c', '#5d3818'],
    tone = new Color(),
    dice = seeded(23),
    lists = {};
  for (const [k, c] of contents(kit, look)) {
    if (k === 'eggs') {
      (lists.open ??= []).push(c);
      for (const at of clutch(dice)) (lists.egg ??= []).push([...c, at]);
      continue;
    }
    (lists[k] ??= []).push(c);
    if (L[k].round) (lists[L[k].round] ??= []).push(c);
    if (k === 'larva' && c[4] < 0.72) (lists.jelly ??= []).push(c);
    if (k === 'holed') (lists.hole ??= []).push(c);
  }
  return [0, Math.PI].map((side) => {
    const g = new Group(),
      kinds = Object.entries(lists).map(([name, list]) => {
        const { deep, near, far } = L[name],
          at = new Float32Array(list.length * 16),
          tint = new Float32Array(list.length * 3),
          [close, afar] = [near, far].map(([geometry, material]) => {
            const m = new InstancedMesh(geometry, material, list.length);
            m.setColorAt(0, tone);
            m.receiveShadow = true;
            m.frustumCulled = false;
            g.add(m);
            return m;
          });
        list.forEach(([x, y, u, r, age, own], i) => {
          const r2 = (r * 7.3) % 1,
            r3 = (r * 11.7) % 1;
          M.makeRotationY(side).multiply(
            own ? N.makeTranslation(x + own[0], y + own[1], u + own[2]) : N.makeTranslation(x + deep, y, u),
          );
          if (name === 'larva')
            M.multiply(N.makeTranslation(0.0013 * (age - 0.3), 0, 0))
              .multiply(E.makeRotationX(r * TAU))
              .multiply(N.makeScale(age, age, age)); // from a comma of one day to a grub that fills the cell
          if (name === 'rotten')
            M.multiply(N.makeRotationX(r * TAU))
              .multiply(N.makeRotationZ(0.35 * (r2 - 0.5)))
              .multiply(N.makeScale(0.42 + 0.3 * r3, 1.12, 0.8 + 0.25 * r2)); // slumped against the wall
          if (name === 'jelly') M.multiply(N.makeScale(0.8, 0.5 + 0.55 * age, 0.5 + 0.55 * age));
          if (name === 'brood') M.multiply(N.makeScale(0.55 + 0.9 * r2, 1, 1)); // no two bees close a cell to the same height
          if (name === 'bullet') M.multiply(N.makeScale(0.8 + 0.4 * r2, 1, 1));
          if (own) M.multiply(N.makeRotationX(own[3])).multiply(E.makeRotationZ(-Math.PI / 2 + own[4]));
          else if (name === 'egg')
            M.multiply(N.makeRotationX(r * TAU)).multiply(E.makeRotationZ(-Math.PI / 2 + 0.5 + 0.95 * r2)); // one egg a cell, glued to the floor by its end, leaning more each day
          if (name === 'hole')
            M.multiply(N.makeTranslation(0, 0.0005 * (r - 0.5), 0.0007 * (r2 - 0.5)))
              .multiply(E.makeRotationX(r3 * TAU))
              .multiply(N.makeScale(1, 0.72 + 0.5 * r, 0.8 + 0.3 * r2));
          M.toArray(at, i * 16);
          (name === 'pollen'
            ? tone.set(dust[Math.floor(r * 3.99)])
            : name === 'rotten'
              ? tone.set(ill[Math.floor(r3 * 3.99)])
              : name === 'brood' || name === 'bullet'
                ? tone
                    .setRGB(1, 0.965 + 0.05 * r3, 0.9 + 0.14 * r2)
                    .multiplyScalar(0.7 + 0.42 * r + 0.16 * Math.sin(u * 41 + 1) * Math.sin(y * 57))
                : ['egg', 'hole', 'larva', 'jelly'].includes(name)
                  ? tone.setScalar(1)
                  : tone.setScalar(0.84 + 0.28 * r)
          ).toArray(tint, i * 3);
        });
        return { list, at, tint, close, afar };
      });
    let seen = '';
    g.userData.focus = (u, v, r) => {
      const now = `${u.toFixed(4)} ${v.toFixed(4)} ${r.toFixed(4)}`;
      if (now === seen) return;
      seen = now;
      const [au, av] = [side ? -u : u, v + kit.size.combZ];
      for (const { list, at, tint, close, afar } of kinds) {
        close.count = afar.count = 0;
        list.forEach(([, y, w], i) => {
          const m = Math.hypot(w - au, y - av) < r ? close : afar;
          m.instanceMatrix.array.set(at.subarray(i * 16, i * 16 + 16), m.count * 16);
          m.instanceColor.array.set(tint.subarray(i * 3, i * 3 + 3), m.count * 3);
          m.count++;
        });
        for (const m of [close, afar]) {
          m.visible = m.count > 0;
          m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true;
        }
      }
    };
    g.userData.focus(0, 0, 0);
    if (look === 'lost' && !side) for (const q of ROYAL) g.add(queenCell(kit, ...q));
    if (look === 'empty' && !side) g.add(silk(kit));
    return g;
  });
}

/** A queen cell: wax the size and shape of a peanut. It grows out of the face of the comb, bends and hangs down. */
let royal = null;
function queenCell(kit, u, v, size) {
  if (!royal) {
    const line = new CatmullRomCurve3(
        [
          [-0.0016, 0.0006],
          [0.0024, 0.0004],
          [0.0056, -0.0022],
          [0.0068, -0.0076],
          [0.0067, -0.0145],
          [0.0062, -0.0212],
          [0.0058, -0.0262],
        ].map(([x, y]) => new Vector3(x, y, 0)),
      ),
      wide = [
        [0, 0.0088],
        [0.1, 0.0074],
        [0.24, 0.0063],
        [0.42, 0.0061],
        [0.62, 0.0055],
        [0.78, 0.0046],
        [0.9, 0.0033],
        [0.965, 0.0019],
        [1, 0.0001],
      ],
      along = 120,
      round = 88,
      p = [],
      c = [],
      f = [],
      side = new Vector3(0, 0, 1),
      out = new Vector3(),
      at = new Vector3(),
      way = new Vector3();
    for (let i = 0; i <= along; i++) {
      const t = i / along,
        w = wide.findIndex(([q]) => q >= t) || 1,
        [t0, r0] = wide[w - 1],
        [t1, r1] = wide[w],
        k0 = (t - t0) / (t1 - t0),
        r = lerp(r0, r1, w === wide.length - 1 ? 1 - Math.sqrt(1 - k0 * k0) : k0);
      line.getPointAt(t, at);
      line.getTangentAt(t, way);
      out.crossVectors(side, way).negate(); // away from the comb
      for (let k = 0; k < round; k++) {
        // sculpted like the shell of a peanut: hollows with a sharp ridge between them, each row a half step on, none quite like the next
        const a = (TAU * k) / round,
          row = (t * 0.0325) / 0.0024 + 0.14 * Math.sin(a * 3 + 1),
          odd = Math.floor(row) % 2,
          across = Math.abs((((k / round) * 11 + odd * 0.5) % 1) - 0.5) * 2,
          down = Math.abs((row % 1) - 0.5) * 2,
          wild = Math.sin(a * 5 + Math.floor(row) * 2.1) * 0.5 + 0.5,
          pit =
            Math.max(0, 1 - Math.hypot(across, down) ** 2.1) *
            (0.6 + 0.4 * wild) *
            Math.min(1, t / 0.12) *
            Math.min(1, (1 - t) / 0.06),
          q = r * (1 - 0.15 * pit) * (1 + 0.03 * Math.sin(a * 2 + t * 13));
        p.push(at.x + q * Math.cos(a) * out.x, at.y + q * Math.cos(a) * out.y, q * Math.sin(a));
        const b = (0.84 + 0.3 * (1 - pit) - 0.12 * t) * (0.86 + 0.14 * Math.min(1, t / 0.2));
        c.push(0.56 * b, 0.335 * b, 0.125 * b);
      }
    }
    for (let i = 0; i < along; i++)
      for (let k = 0; k < round; k++) {
        const j = (k + 1) % round,
          b = i * round,
          d = b + round;
        f.push(b + k, d + k, b + j, b + j, d + k, d + j);
      }
    const g = new BufferGeometry()
      .setAttribute('position', new Float32BufferAttribute(p, 3))
      .setAttribute('color', new Float32BufferAttribute(c, 3));
    g.setIndex(f);
    g.computeVertexNormals();
    royal = [g, waxy({ roughness: 0.66, deep: 0.9, tint: 0.42, scale: 66, glow: 0.08 })];
  }
  const m = new Mesh(...royal);
  m.castShadow = m.receiveShadow = true;
  m.scale.setScalar(size);
  m.position.set(kit.size.combT / 2, kit.size.combZ + v, u);
  return m;
}
