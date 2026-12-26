// What both scenes are made of: the parts of the hive, their materials, the bees and the light.
// The parts come from hive.glb and bees.glb, built at real size by web/scene/*.py. No photograph is used,
// and nothing here is a measurement: a lamp or a bee shows only what the page tells it to show.
import {
  AddEquation,
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  Color,
  CustomBlending,
  DoubleSide,
  DynamicDrawUsage,
  Group,
  InstancedBufferAttribute,
  InstancedMesh,
  LinearFilter,
  LinearMipmapLinearFilter,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  NoColorSpace,
  OneFactor,
  PMREMGenerator,
  PlaneGeometry,
  RepeatWrapping,
  SRGBColorSpace,
  Scene,
  SrcAlphaFactor,
  TextureLoader,
  Vector3,
  ZeroFactor,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const LAMP = { ok: '#2fd98b', watch: '#ffb020', alarm: '#ff3d1f', none: '#7d7d7d', off: '#000000' };
export const TAU = Math.PI * 2;
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
export const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
// light added to what lies behind the canvas: the colour adds up, the canvas stays as clear as it was
export const GLOW = {
  transparent: true,
  depthWrite: false,
  blending: CustomBlending,
  blendEquation: AddEquation,
  blendSrc: SrcAlphaFactor,
  blendDst: OneFactor,
  blendSrcAlpha: ZeroFactor,
  blendDstAlpha: OneFactor,
};
export function seeded(s) {
  // the same bees stand in the same places on every visit
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------- loading, once for the whole page
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
let kit = null,
  bees = null;
export const loadKit = (base, tag = '') =>
  (kit ??= openKit(base, tag).catch((e) => {
    kit = null;
    throw e;
  })); // ``tag`` is the version all the files share
export const loadBees = (base, tag = '') =>
  (bees ??= openParts(`${base}bees.glb${tag}`).catch((e) => {
    bees = null;
    throw e;
  })); // the two bees with every hair: only for a close look

async function openKit(base, tag) {
  const picture = async (name, colour, repeat) => {
    const t = await new TextureLoader().loadAsync(`${base}${name}.webp${tag}`);
    t.colorSpace = colour ? SRGBColorSpace : NoColorSpace;
    t.flipY = false;
    t.anisotropy = 8;
    t.minFilter = LinearMipmapLinearFilter;
    t.magFilter = LinearFilter;
    if (repeat) t.wrapS = t.wrapT = RepeatWrapping;
    return t;
  };
  const [parts, plan, wood, woodN, end, comb, combN, wing, light] = await Promise.all([
    openParts(`${base}hive.glb${tag}`),
    fetch(`${base}hive.json${tag}`).then((r) => r.json()),
    picture('wood', 1, 1),
    picture('wood_n', 0, 1),
    picture('end', 1, 1),
    picture('comb', 1),
    picture('comb_n', 0),
    picture('wing', 1),
    picture('light', 0),
  ]);
  light.channel = 1;
  light.minFilter = LinearFilter;
  light.generateMipmaps = false;
  return { parts, plan, wood, woodN, end, comb, combN, wing, light, size: plan.size };
}
async function openParts(url) {
  const { scene } = await loader.loadAsync(url),
    parts = {};
  scene.updateMatrixWorld(true);
  scene.traverse((o) => {
    if (o.isMesh) {
      let n = o;
      while (n.parent !== scene) n = n.parent;
      (parts[n.name] ??= []).push({ material: o.material.name, geometry: plain(o) });
    }
  });
  return parts;
}
function plain(o) {
  // packed numbers back to ordinary ones, with the part's own scale worked in
  const g = new BufferGeometry(),
    v = new Vector3();
  for (const [name, a] of Object.entries(o.geometry.attributes)) {
    const size = name === 'color' ? 3 : a.itemSize,
      out = new Float32Array(a.count * size);
    for (let i = 0; i < a.count; i++) for (let k = 0; k < size; k++) out[i * size + k] = a.getComponent(i, k);
    if (name === 'position') for (let i = 0; i < out.length; i += 3) v.fromArray(out, i).applyMatrix4(o.matrixWorld).toArray(out, i);
    if (name === 'normal') for (let i = 0; i < out.length; i += 3) v.fromArray(out, i).transformDirection(o.matrixWorld).toArray(out, i);
    g.setAttribute(name, new BufferAttribute(out, size));
  }
  if (o.geometry.index) g.setIndex(o.geometry.index);
  g.computeBoundingSphere();
  return g;
}

// ---------------------------------------------------------------- wood, tin, plastic, wax
// Inside the box the sky does not reach: what light there is comes down between the bars. ``hole`` is where that box is.
export const newHole = () => ({ uTop: { value: 1e3 }, uHalf: { value: new Vector3() } });
function sunk(m, hole) {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, hole);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
      vec4 atW = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
        atW = instanceMatrix * atW;
      #endif
      vAt = (modelMatrix * atW).xyz;`,
    );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vAt; uniform float uTop; uniform vec3 uHalf;')
      .replace(
        '#include <aomap_fragment>',
        `#include <aomap_fragment>
      vec3 isIn = step(abs(vAt - vec3(0.0, uTop - uHalf.y, 0.0)), uHalf);
      float dim = mix(1.0, exp(-(uTop - vAt.y) * 15.0) * 0.72 + 0.03, isIn.x * isIn.y * isIn.z);
      reflectedLight.indirectDiffuse *= dim; reflectedLight.indirectSpecular *= dim * dim; reflectedLight.directSpecular *= mix(1.0, dim, 0.7);
      #ifdef USE_AOMAP
        reflectedLight.directDiffuse *= mix(0.6, 1.0, ambientOcclusion);
      #endif`,
      );
  };
  m.customProgramCacheKey = () => 'sunk';
  return m;
}
let speckle = null;
function spangle() {
  // the patches on zinc sheet
  if (speckle) return speckle;
  const c = document.createElement('canvas'),
    n = 256,
    r = seeded(4);
  c.width = c.height = n;
  const g = c.getContext('2d');
  g.fillStyle = '#b8b8b8';
  g.fillRect(0, 0, n, n);
  for (let i = 0; i < 700; i++) {
    const x = r() * n,
      y = r() * n,
      w = 6 + r() * 40,
      v = 120 + r() * 120,
      q = g.createRadialGradient(x, y, 0, x, y, w);
    q.addColorStop(0, `rgba(${v},${v},${v},.22)`);
    q.addColorStop(1, `rgba(${v},${v},${v},0)`);
    g.fillStyle = q;
    g.fillRect(x - w, y - w, w * 2, w * 2);
  }
  speckle = new CanvasTexture(c);
  speckle.wrapS = speckle.wrapT = RepeatWrapping;
  speckle.repeat.set(3, 3);
  return speckle;
}
export function hiveMaterials(k, hole = newHole()) {
  const ao = { aoMap: k.light, aoMapIntensity: 1 };
  const wood = (color, roughness, n) => {
    const m = sunk(new MeshPhysicalMaterial({ map: k.wood, normalMap: k.woodN, color, roughness, specularIntensity: 0.55, ...ao }), hole);
    m.normalScale.set(n, n);
    return m;
  };
  return {
    wood: wood('#ffeeda', 0.68, 0.9),
    ply: wood('#fff6e6', 0.62, 0.45),
    end: sunk(new MeshPhysicalMaterial({ map: k.end, color: '#ffeedb', roughness: 0.8, specularIntensity: 0.4, ...ao }), hole),
    comb_brood: sunk(new MeshStandardMaterial({ map: k.comb, normalMap: k.combN, roughness: 0.58, vertexColors: true }), hole),
    tin: new MeshStandardMaterial({ color: '#b9bec1', metalness: 1, roughness: 0.44, roughnessMap: spangle(), side: DoubleSide, ...ao }),
    steel: new MeshStandardMaterial({ color: '#cfcfcf', metalness: 1, roughness: 0.28, ...ao }),
    case: sunk(new MeshPhysicalMaterial({ color: '#f3f1ea', roughness: 0.38, specularIntensity: 0.8, ...ao }), hole),
    hole: new MeshStandardMaterial({ color: '#0a0a0a', roughness: 0.7 }),
    lamp: newLamp(),
  };
}
export const newLamp = () => new MeshStandardMaterial({ color: '#101010', roughness: 0.25, emissive: LAMP.ok, emissiveIntensity: 2.6 });

export function beeMaterials(k) {
  // Six legs, three at a time. Which leg a point is on, and how far down it, is written in its picture coordinates.
  const walk = (m) => {
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aGait;').replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>
        float leg = floor(uv.x * 8.0 + 0.5);
        if (leg > 0.5 && leg < 6.5) {
          float side = leg > 3.5 ? 1.0 : -1.0, pair = mod(leg - 1.0, 3.0), beat = aGait.x + (mod(leg, 2.0) > 0.5 ? 3.14159 : 0.0), down = 1.0 - uv.y;
          vec2 hip = vec2(side * 0.95, -(1.15 - 1.15 * pair)); float a = sin(beat) * 0.30 * aGait.y * side * smoothstep(0.0, 0.35, down);
          transformed.xz = hip + mat2(cos(a), -sin(a), sin(a), cos(a)) * (transformed.xz - hip); transformed.y += max(0.0, cos(beat)) * 0.85 * aGait.y * down;
        }`,
      );
    };
    m.customProgramCacheKey = () => 'walk';
    return m;
  };
  return {
    bee_skin: walk(new MeshPhysicalMaterial({ vertexColors: true, roughness: 0.36, clearcoat: 0.35, clearcoatRoughness: 0.25 })),
    bee_eye: new MeshStandardMaterial({ color: '#0b0807', roughness: 0.16 }),
    bee_fur: new MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: DoubleSide, emissive: '#3a2410', emissiveIntensity: 0.22 }),
    bee_mark: new MeshStandardMaterial({ color: '#ffd21a', roughness: 0.35, emissive: '#6b4a00', emissiveIntensity: 0.6 }),
    bee_pollen: walk(new MeshStandardMaterial({ vertexColors: true, roughness: 0.95 })),
    bee_wing: new MeshPhysicalMaterial({
      map: k.wing,
      transparent: true,
      depthWrite: false,
      side: DoubleSide,
      roughness: 0.18,
      iridescence: 0.5,
      iridescenceIOR: 1.3,
      envMapIntensity: 1.5,
    }),
  };
}

// one part of the hive, ready to stand somewhere
export function piece(k, mats, name, shadow = true) {
  const g = new Group();
  g.name = name;
  for (const p of k.parts[name]) {
    const m = new Mesh(p.geometry, mats[p.material]);
    m.castShadow = shadow;
    m.receiveShadow = true;
    g.add(m);
  }
  return g;
}

// ---------------------------------------------------------------- many copies of one bee
export class Swarm {
  constructor(parts, mats, count, shadow = true) {
    this.size = count;
    this.n = 0;
    this.gait = new InstancedBufferAttribute(new Float32Array(count * 2), 2).setUsage(DynamicDrawUsage);
    this.meshes = parts.map(({ material, geometry }) => {
      const g = geometry.clone(),
        wing = material === 'bee_wing';
      g.setAttribute('aGait', this.gait);
      const m = new InstancedMesh(g, mats[material], count);
      m.castShadow = shadow && !wing && material !== 'bee_eye';
      m.receiveShadow = !wing;
      m.frustumCulled = false;
      if (wing) m.renderOrder = 3;
      return m;
    });
    this.at = this.meshes[0].instanceMatrix.setUsage(DynamicDrawUsage);
    for (const m of this.meshes) m.instanceMatrix = this.at; // all the materials of one bee share its place
  }
  addTo(o) {
    o.add(...this.meshes);
    return this;
  }
  begin() {
    this.n = 0;
  }
  put(matrix, phase = 0, stride = 0) {
    if (this.n >= this.size) return false;
    matrix.toArray(this.at.array, this.n * 16);
    this.gait.array[this.n * 2] = phase;
    this.gait.array[this.n * 2 + 1] = stride;
    this.n++;
    return true;
  }
  end() {
    for (const m of this.meshes) {
      m.count = this.n;
      m.visible = this.n > 0;
    }
    this.at.needsUpdate = this.gait.needsUpdate = true;
  }
}

// ---------------------------------------------------------------- a small studio: soft boxes round a dark room; or an open sky over grass
export function studio(renderer, sky = false) {
  const s = new Scene(),
    panel = (w, h, x, y, z, colour, power) => {
      const m = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: new Color(colour).multiplyScalar(power), side: DoubleSide }));
      m.position.set(x, y, z);
      m.lookAt(0, 0, 0);
      s.add(m);
    };
  if (sky) {
    s.background = new Color('#8fa9bd');
    panel(9, 9, 0, 7, 0, '#cfe2f2', 1.5);
    panel(3.2, 3.2, 4, 5, 3.6, '#fff3dc', 7);
    panel(14, 5, 0, 1.6, -7, '#dfe8ea', 1.3);
    panel(14, 14, 0, -3, 0, '#5f7038', 0.8);
    const p = new PMREMGenerator(renderer),
      t = p.fromScene(s, 0.03).texture;
    p.dispose();
    return t;
  }
  s.background = new Color('#1a1a1c');
  panel(3.2, 2.4, 4, 4.5, 3.6, '#ffe6c4', 11);
  panel(2.6, 3.4, -4.6, 2.2, -3.4, '#dbe6ff', 5.5);
  panel(4, 1.4, -3, 1.2, 5, '#fff0e0', 2.0);
  panel(5, 5, 0, 6.5, -0.6, '#fff4e6', 1.6);
  panel(12, 12, 0, -3, 0, '#2a221b', 1);
  const p = new PMREMGenerator(renderer),
    t = p.fromScene(s, 0.02).texture;
  p.dispose();
  return t;
}
