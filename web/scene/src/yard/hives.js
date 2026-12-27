// All the hives of the yard in a few drawings: the boxes, the lamp of each and its glow on the grass, and round a hive that wants a visit a ring and a small
// light in the air, so that it is seen across the whole yard.
import {
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  Color,
  DynamicDrawUsage,
  Group,
  InstancedMesh,
  Matrix4,
  MeshBasicMaterial,
  PlaneGeometry,
  Points,
  PointsMaterial,
  Quaternion,
  RingGeometry,
  SphereGeometry,
  Vector3,
} from 'three';
import { GLOW, clamp, glowPicture, lerp, smooth } from '../kit.js';

const M = new Matrix4(),
  M2 = new Matrix4(),
  Q = new Quaternion(),
  P = new Vector3(),
  S = new Vector3(),
  A = new Vector3(),
  UP = new Vector3(0, 1, 0),
  tint = new Color();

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
/** ``kit`` and ``mat``: the parts of a hive and their materials, kit.js; ``yard``: layout.js; ``max``: hives at most. */
export function hiveRows({ kit, mat, yard, max }) {
  const lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone();
  lampAt.x += 0.006;
  const { spots } = yard,
    solid = [],
    group = new Group(),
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

  /** One frame. ``still``: nothing moves; ``chosen``: the hive the camera is near, whose ring is a little wider. */
  function update(dt, now, still, chosen = -1) {
    const pos = dots.attributes.position,
      col = dots.attributes.color,
      pulse = still ? 1 : 1 + 0.12 * Math.sin(now / 420);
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
      under.setMatrixAt(i, M2.compose(P.set(s.x, 0.003, s.z), Q, S.set(0.78 * s.size, 1, 0.86 * s.size)));
      A.copy(lampAt)
        .applyMatrix4(M)
        .toArray(pos.array, i * 3);
      const urgent = s.dim > 0.9 ? pulse : 1;
      lens.setColorAt(i, tint.copy(s.lamp).multiplyScalar(0.55 + 0.9 * s.bright));
      tint
        .copy(s.lamp)
        .multiplyScalar(s.bright * urgent * (s.size > 0.02 ? 1 : 0))
        .toArray(col.array, i * 3);
      const wide = s.dim > 0.9 ? 1.9 : 1.1;
      M.compose(P.set(s.x + 0.12, 0.004, s.z), Q.identity(), S.set(wide * s.size, 1, wide * s.size));
      spill.setMatrixAt(i, M);
      spill.setColorAt(i, tint.copy(s.lamp).multiplyScalar((s.dim > 0.9 ? 0.4 : 0.1) * s.bright * urgent));
      s.call = lerp(s.call, s.dim > 0.9 && s.want ? 1 : 0, 1 - Math.exp(-dt * 5));
      const up = 0.74 + (still ? 0 : 0.022 * Math.sin(now / 640 + i)),
        big = (0.026 + 0.008 * yard.reach) * s.call * s.size + 1e-5;
      M.compose(P.set(s.x, up, s.z), Q.identity(), S.setScalar(big));
      ball.setMatrixAt(i, M);
      ball.setColorAt(i, tint.copy(s.lamp).multiplyScalar(1.25));
      const beat = s.call * s.size * (still ? 1 : 1 + 0.05 * Math.sin(now / 420)) * (i === chosen ? 1.12 : 1) + 1e-5;
      M.compose(P.set(s.x, 0.014, s.z + 0.03), Q.identity(), S.set(beat, 1, beat));
      ring.setMatrixAt(i, M);
      ring.setColorAt(i, tint.copy(s.lamp));
      P.set(s.x, up, s.z).toArray(air.attributes.position.array, i * 3);
      tint
        .copy(s.lamp)
        .multiplyScalar(0.55 * s.call * s.size * pulse)
        .toArray(air.attributes.color.array, i * 3);
    });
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
  }
  /** Every hive as it is to be, at once. */
  function settle() {
    for (const s of spots) {
      s.size = s.want;
      s.lamp.copy(s.goal);
      s.bright = s.dim;
      s.call = s.dim > 0.9 ? s.want : 0;
    }
  }
  return { group, shade: under.material, update, settle };
}
