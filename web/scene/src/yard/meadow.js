// The ground of the yard: grass with the paths trodden into it, the line round every zone, the shade of fruit trees, and blades that stand up.
import {
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  Color,
  DoubleSide,
  InstancedBufferAttribute,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  PlaneGeometry,
  Quaternion,
  RepeatWrapping,
  SRGBColorSpace,
  Vector3,
  Vector4,
} from 'three';
import { TAU, clamp, lerp, seeded, smooth } from '../kit.js';

export const MANY = 12; // zones the ground can hold
const CROWNS = 6, // trees round the yard
  P = new Vector3(),
  Q = new Quaternion(),
  S = new Vector3(),
  UP = new Vector3(0, 1, 0);

/** Grass seen from above, four metres that repeat: dark roots first, then blade over blade up to the light tips; drawn once. */
function turf(n = 1024) {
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

/** ``touchy``: a phone, which gets a smaller picture and fewer blades. */
export function meadow(touchy) {
  const ground = new Mesh(
      new PlaneGeometry(2, 2).rotateX(-Math.PI / 2),
      new MeshStandardMaterial({
        map: turf(touchy ? 512 : 1024),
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
  const crowns = land.uCrown.value;
  /** Fruit trees stand just outside the picture: only the shade of their leaves falls on the yard, never on a zone. */
  function plant(reach) {
    [
      [-0.96, -0.62, 0.7],
      [0.98, -0.86, 0.66],
      [-1.06, 0.72, 0.62],
      [1.12, 0.56, 0.6],
      [0.1, -1.24, 0.6],
      [0.3, 1.16, 0.55],
    ].forEach(([x, y, w], i) => crowns[i].set(x * reach, y * reach, w * reach));
  }
  /** How much sun reaches a blade of grass at (x, y): 1 all of it, 0 none. */
  const sunAt = (x, y) =>
    1 -
    leaves(x, y) *
      Math.max(...crowns.map((c) => 1 - smooth(0.55, 1, Math.hypot(x - c.x, y - c.y) / Math.max(c.z, 0.01))));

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
  /** ``yard``: layout.js; ``things``: what else stands in the grass. */
  function sow({ list, spots, plots, reach }, things) {
    // tall outside the zones, mown inside them, thin on the paths, and none through the wood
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
  /** The paths, the lines and the fog of light go where the zones now are. */
  function mark({ plots, reach }) {
    ground.scale.setScalar(reach * 6.2);
    land.uReach.value = reach;
    land.uN.value = plots.length;
    plots.forEach((p, k) => land.uPlot.value[k].set(...p));
  }
  return {
    ground,
    blades,
    sow,
    plant,
    mark,
    /** The line round zone ``k``: its colour, and how strongly it glows. */
    edge(k, colour, hot) {
      land.uEdge.value[k].set(colour);
      land.uHot.value[k] = hot;
    },
    sway(seconds) {
      blades.userData.time.uTime.value = seconds;
    },
  };
}
