// A small engine beside one hive, the kind that drives a pump or a generator: first too near, then three times as far away. Only the still
// picture of the page's noise check is made of this, so it stays out of the file that the page loads (see stills.py).
import {
  CatmullRomCurve3,
  CylinderGeometry,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  PlaneGeometry,
  RingGeometry,
  TorusGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { LAMP } from './kit.js';
import { chevrons } from './yard/walk.js';
import { mountYard } from './yard/yard.js';

export * from './index.js';
export { mountBench } from './bench.js';
export { mountFind } from './finds.js';
export { mountDoing } from './doing.js';

/** 62 cm long, 44 cm wide, 47 cm high, standing on the grass with its panel to the front. ``pale``: only where it stood before. */
function engine(pale = false) {
  const g = new Group(),
    of = (color, roughness, metalness = 0) =>
      new MeshStandardMaterial({ color, roughness, metalness, transparent: pale, opacity: pale ? 0.42 : 1 }),
    paint = of('#b5261b', 0.3, 0.05),
    frame = of('#2b2d30', 0.42, 0.35),
    plastic = of('#1b1c1e', 0.62),
    cast = of('#a4a9ad', 0.42, 0.75),
    steel = of('#c9cdd0', 0.28, 0.9),
    white = of('#e9e7df', 0.5),
    put = (geometry, material, x, y, z, turn = [0, 0, 0]) => {
      const m = new Mesh(geometry, material);
      m.position.set(x, y, z);
      m.rotation.set(...turn);
      m.castShadow = !pale;
      m.receiveShadow = true;
      g.add(m);
      return m;
    },
    box = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 4, r),
    rod = (r, long) => new CylinderGeometry(r, r, long, 20),
    lying = [0, 0, Math.PI / 2],
    facing = [Math.PI / 2, 0, 0];
  // the cradle of bent tube
  const loop = [];
  for (const [cz, cy, a0] of [
    [0.15, 0.39, 0],
    [-0.15, 0.39, 1],
    [-0.15, 0.09, 2],
    [0.15, 0.09, 3],
  ])
    for (let k = 0; k <= 5; k++) {
      const a = ((a0 + k / 5) * Math.PI) / 2;
      loop.push(new Vector3(0, cy + 0.07 * Math.sin(a), cz + 0.07 * Math.cos(a)));
    }
  const bent = new TubeGeometry(new CatmullRomCurve3(loop, true, 'catmullrom', 0.2), 140, 0.0135, 12, true);
  for (const x of [-0.29, 0.29]) put(bent, frame, x, 0, 0);
  for (const z of [-0.15, 0.15]) {
    put(rod(0.0135, 0.58), frame, 0, 0.022, z, lying);
    put(rod(0.0135, 0.58), frame, 0, 0.46, z, lying);
    for (const x of [-0.24, 0.24]) put(rod(0.024, 0.022), plastic, x, 0.011, z);
  }
  // the tank, with its cap and its white band
  put(box(0.53, 0.115, 0.3, 0.045), paint, 0, 0.385, 0);
  put(box(0.532, 0.022, 0.302, 0.01), white, 0, 0.352, 0);
  put(rod(0.034, 0.026), plastic, -0.12, 0.452, 0);
  // the engine: crankcase, a cylinder with its fins, the starter with its cord, the filter, the exhaust
  put(box(0.22, 0.2, 0.22, 0.03), cast, -0.12, 0.15, -0.01);
  for (let k = 0; k < 7; k++) put(box(0.15, 0.007, 0.17, 0.003), cast, -0.1, 0.232 + k * 0.0125, -0.05);
  put(rod(0.088, 0.05), plastic, -0.13, 0.17, 0.125, facing);
  put(new TorusGeometry(0.066, 0.006, 10, 40), steel, -0.13, 0.17, 0.151);
  put(new TorusGeometry(0.04, 0.005, 10, 32), steel, -0.13, 0.17, 0.151);
  put(rod(0.018, 0.012), paint, -0.13, 0.17, 0.153, facing);
  put(box(0.055, 0.02, 0.024, 0.008), paint, -0.215, 0.255, 0.14);
  put(box(0.075, 0.12, 0.11, 0.02), plastic, -0.262, 0.24, 0.02);
  put(box(0.1, 0.09, 0.09, 0.022), steel, -0.2, 0.26, -0.14);
  put(rod(0.012, 0.09), steel, -0.262, 0.262, -0.15, lying);
  // the alternator and its panel: a meter, two sockets, a switch
  put(rod(0.105, 0.2), cast, 0.12, 0.165, -0.01, lying);
  for (const x of [0.05, 0.09, 0.13, 0.17])
    put(new TorusGeometry(0.105, 0.005, 8, 40), cast, x, 0.165, -0.01, [0, Math.PI / 2, 0]);
  put(rod(0.08, 0.02), plastic, 0.23, 0.165, -0.01, lying);
  put(box(0.24, 0.17, 0.05, 0.014), plastic, 0.145, 0.205, 0.145);
  put(rod(0.027, 0.012), white, 0.075, 0.245, 0.172, facing);
  for (const x of [0.145, 0.215]) {
    put(rod(0.027, 0.01), of('#3f454a', 0.5), x, 0.185, 0.172, facing);
    put(rod(0.017, 0.012), plastic, x, 0.185, 0.173, facing);
  }
  put(box(0.03, 0.02, 0.014, 0.004), paint, 0.18, 0.25, 0.173);
  return g;
}

const light = (color, opacity) =>
  new MeshBasicMaterial({ color, opacity, transparent: true, depthWrite: false, toneMapped: false, side: DoubleSide });
/** A ring on the grass round it, in the colour that says whether it may stand there. */
function ring(color) {
  const m = new Mesh(new RingGeometry(0.44, 0.475, 72).rotateX(-Math.PI / 2), light(color, 0.95));
  m.position.y = 0.05;
  m.renderOrder = 3;
  return m;
}

/** One hive, and the same engine twice: where it is too near (pale) and where it has been moved to. */
export function mountPlace(host, { near = 0.95, ...options } = {}) {
  const was = engine(true),
    is = engine(),
    far = 3 * near;
  for (const o of [was, is]) for (const m of o.children) m.rotation.order = 'YXZ';
  const first = new Group().add(was, ring(LAMP.alarm)),
    then = new Group().add(is, ring(LAMP.ok)),
    long = far - near - 1.02,
    way = new Mesh(
      new PlaneGeometry(long, 0.27).rotateX(-Math.PI / 2),
      new MeshBasicMaterial({ map: chevrons(), transparent: true, depthWrite: false, toneMapped: false }),
    );
  way.material.map.repeat.set(Math.round(long / 0.3), 1);
  way.position.y = 0.055;
  way.renderOrder = 4;
  return mountYard(host, {
    hives: [{ state: 'ok' }],
    across: 1,
    things: [
      { object: first, x: near, z: 0.02, r: 0.5 },
      { object: then, x: far, z: 0.02, r: 0.52 },
      { object: new Group().add(way), x: (near + far) / 2, z: 0.02, r: 0.2 },
    ],
    ...options,
  });
}
