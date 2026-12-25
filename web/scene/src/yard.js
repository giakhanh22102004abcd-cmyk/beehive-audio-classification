// A yard of hives, each with its own recorder and lamp. The page says how many there are and what every lamp shows.
import {
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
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
  SRGBColorSpace,
  SphereGeometry,
  Vector3,
} from 'three';
import { GLOW, LAMP, Swarm, TAU, beeMaterials, clamp, hiveMaterials, lerp, loadKit, seeded, smooth } from './kit.js';
import { openStage } from './stage.js';
import { glowPicture } from './hive.js';

const M = new Matrix4(),
  Q = new Quaternion(),
  P = new Vector3(),
  S = new Vector3(),
  A = new Vector3(),
  B = new Vector3(),
  C = new Vector3(),
  UP = new Vector3(0, 1, 0);

function soil() {
  // earth, dry stalks and moss, drawn once
  const n = 1024,
    c = document.createElement('canvas'),
    r = seeded(8);
  c.width = c.height = n;
  const g = c.getContext('2d');
  g.fillStyle = '#262a1b';
  g.fillRect(0, 0, n, n);
  const spot = (x, y, w, col, a) => {
    for (const ox of [-n, 0, n])
      for (const oy of [-n, 0, n]) {
        if (x + ox + w < 0 || x + ox - w > n || y + oy + w < 0 || y + oy - w > n) continue;
        const q = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, w);
        q.addColorStop(0, `rgba(${col},${a})`);
        q.addColorStop(1, `rgba(${col},0)`);
        g.fillStyle = q;
        g.fillRect(x + ox - w, y + oy - w, 2 * w, 2 * w);
      }
  };
  for (let i = 0; i < 150; i++) spot(r() * n, r() * n, 30 + r() * 120, ['62,76,34', '26,28,18', '70,66,40', '46,64,28'][i % 4], 0.46);
  for (let i = 0; i < 9000; i++) {
    const x = r() * n,
      y = r() * n,
      a = r() * TAU,
      l = 3 + r() * 15,
      v = 40 + r() * 80;
    g.strokeStyle = `rgba(${v + 26},${v + 18},${v * 0.72},${0.1 + r() * 0.3})`;
    g.lineWidth = 0.6 + r() * 1.3;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
    g.stroke();
  }
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

export async function mountYard(
  host,
  {
    base = 'hive/',
    tag = '',
    hives = [],
    safe,
    pointer,
    onPick,
    max = 80,
    el = 0.44,
    az = 0.42,
    fov = 26,
    spread = [1.05, 1.5],
    bees = 5,
    tags = null,
    paper = '#111111',
  } = {},
) {
  const kit = await loadKit(base, tag),
    mat = hiveMaterials(kit),
    rnd = seeded(21),
    z = kit.size,
    bee = beeMaterials(kit),
    group = new Group(),
    lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone();
  lampAt.x += 0.006;
  // ---- where they stand: rows, a little uneven, the way hives stand on real ground
  const lean = spread[0] / 2 - spread[1] * Math.tan(az),
    middle = lean / 2; // the back hives stand in the gaps of the front ones, as the camera sees them
  let list = [],
    cols = 1,
    rows = 1,
    reach = 1;
  const spots = [];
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
  function layout(n) {
    const wide = host.clientWidth && host.clientHeight ? host.clientWidth / host.clientHeight : 1.4;
    cols = clamp(Math.round(Math.sqrt(n * wide * 1.15)), 1, n);
    rows = Math.ceil(n / cols);
    spots.forEach((s, i) => {
      const row = Math.floor(i / cols),
        inRow = Math.min(cols, n - row * cols),
        k = i % cols;
      s.x = (k - (inRow - 1) / 2) * spread[0] + s.dx + (row % 2) * lean;
      s.z = (rows - 1) * spread[1] * 0.5 - row * spread[1] + s.dz;
    });
    reach = Math.max(1.2, Math.hypot(cols * spread[0], rows * spread[1]) / 2);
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
  const lens = add(new InstancedMesh(kit.parts.side_lamp[0].geometry, new MeshBasicMaterial({ toneMapped: false }), max));
  lens.instanceMatrix = at;
  spots.forEach((s, i) => lens.setColorAt(i, s.lamp));
  // each lamp glows, and lights the grass beside it
  const glow = glowPicture(),
    dots = new BufferGeometry()
      .setAttribute('position', new BufferAttribute(new Float32Array(max * 3), 3).setUsage(DynamicDrawUsage))
      .setAttribute('color', new BufferAttribute(new Float32Array(max * 3), 3).setUsage(DynamicDrawUsage));
  const halo = add(
    new Points(dots, new PointsMaterial({ map: glow, size: 0.55, vertexColors: true, sizeAttenuation: true, toneMapped: false, ...GLOW })),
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

  // ---- the ground fades into the page
  const ground = new Mesh(
      new PlaneGeometry(2, 2).rotateX(-Math.PI / 2),
      new MeshStandardMaterial({ map: soil(), roughness: 1, transparent: true, depthWrite: false }),
    ),
    fade = { uReach: { value: 3 } };
  ground.receiveShadow = true;
  ground.renderOrder = -2;
  ground.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, fade);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vG;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvG = (modelMatrix * vec4(position, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vG; uniform float uReach;')
      .replace(
        '#include <map_fragment>',
        '#ifdef USE_MAP\n diffuseColor.rgb *= texture2D(map, vG.xz * 0.42).rgb; diffuseColor.rgb *= 0.75 + 0.5 * texture2D(map, vG.zx * 0.07).g * 3.0;\n#endif\n diffuseColor.a = 1.0 - smoothstep(uReach * 0.55, uReach * 1.55, length(vG.xz * vec2(0.86, 1.0)));',
      );
  };
  const blades = grass();
  group.add(ground);

  const swarm = new Swarm(kit.parts.worker_far, bee, Math.min(max, 12) * bees, false).addTo(group),
    fly = [];
  for (let i = 0; i < Math.min(max, 12) * bees; i++)
    fly.push({ t: rnd(), speed: 0.1 + rnd() * 0.08, side: (rnd() - 0.5) * 1.1, high: 0.08 + rnd() * 0.45, far: 0.5 + rnd() * 0.6, w: rnd() * TAU });
  const box = () => {
    // how far back the camera must stand for the whole yard to fit, and where its middle then is
    const hx = ((cols - 1 + (rows > 1 ? 0.5 : 0)) * spread[0]) / 2 + 0.34,
      hz = ((rows - 1) * spread[1]) / 2 + 0.34,
      tall = tags ? 0.98 : 0.8,
      corner = [];
    for (const x of [-hx, hx])
      for (const d of [-hz, hz]) for (const y of [0, d > 0 && rows > 1 ? 0.5 : tall]) corner.push(new Vector3(x + (rows > 1 ? middle : 0), y, d));
    const [bx0, by0, bx1, by1] = safe?.() || [0, 0, host.clientWidth || 1, host.clientHeight || 1],
      shape = (bx1 - bx0) / (by1 - by0),
      back = new Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)),
      right = new Vector3(Math.cos(az), 0, -Math.sin(az)),
      up = new Vector3().crossVectors(back, right),
      mid = new Vector3(0, 0.3, 0),
      t = 2 * Math.tan((fov * Math.PI) / 360);
    let far = 4 * reach,
      w = 1,
      h = 1;
    for (let k = 0; k < 14; k++) {
      let x0 = 9,
        x1 = -9,
        y0 = 9,
        y1 = -9;
      for (const c of corner) {
        A.copy(c).sub(mid);
        const deep = far - A.dot(back),
          px = A.dot(right) / deep,
          py = A.dot(up) / deep;
        x0 = Math.min(x0, px);
        x1 = Math.max(x1, px);
        y0 = Math.min(y0, py);
        y1 = Math.max(y1, py);
      }
      mid.addScaledVector(right, ((x0 + x1) / 2) * far * 0.9).addScaledVector(up, ((y0 + y1) / 2) * far * 0.9);
      const need = Math.max((x1 - x0) / (t * shape), (y1 - y0) / t) * 1.08;
      far = lerp(far, far * need, 0.75);
      w = h = 0;
      if (k > 11) {
        h = far * t;
        w = h * shape;
      }
    }
    return { at: mid, az, el, fov, w, h, light: Math.max(0.9, reach * 1.12), open: 0 };
  };
  const stage = openStage(host, {
    views: { all: box },
    view: 'all',
    safe,
    pointer,
    update,
    sway: 0.03,
    tiltRange: [-0.2, 0.45],
    turnRange: 1.1,
    exposure: 1.18,
  });
  stage.scene.add(group);
  stage.scene.fog = new Fog(paper, 5, 40);
  if (blades) group.add(blades);

  function grass() {
    const n = matchMedia('(pointer: coarse)').matches ? 3600 : 11000,
      g = new BufferGeometry()
        .setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.12, 1, 0]), 3))
        .setAttribute('normal', new BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0]), 3));
    const seat = new InstancedBufferAttribute(new Float32Array(n * 4), 4),
      m = new MeshStandardMaterial({ color: '#8fa24a', roughness: 0.95, side: DoubleSide }),
      mesh = new InstancedMesh(g, m, n);
    g.setAttribute('aSeat', seat);
    mesh.frustumCulled = false;
    mesh.receiveShadow = true;
    const time = { uTime: { value: 0 } };
    mesh.userData.time = time;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, time);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 aSeat; uniform float uTime; varying float vUp;')
        .replace(
          '#include <begin_vertex>',
          'vUp = position.y;\n vec3 transformed = position; transformed.x += position.y * position.y * (aSeat.z + 0.35 * sin(uTime * 1.3 + aSeat.w * 6.3 + aSeat.x));',
        );
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vUp;')
        .replace('#include <map_fragment>', 'diffuseColor.rgb *= 0.35 + 0.95 * vUp;')
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
    };
    mesh.userData.seat = seat;
    return mesh;
  }
  function sow() {
    // grass grows between the hives, not through them
    if (!blades) return;
    const r = seeded(5),
      n = blades.count,
      tone = new Color(),
      R = reach * 1.35,
      m4 = new Matrix4();
    for (let i = 0; i < n; i++) {
      let x = 0,
        y = 0;
      for (let k = 0; k < 6; k++) {
        const q = Math.sqrt(r()) * R,
          a = r() * TAU;
        x = q * Math.cos(a) * 1.12;
        y = q * Math.sin(a);
        if (!list.some((_, j) => Math.abs(x - spots[j].x) < 0.25 && Math.abs(y - spots[j].z) < 0.3)) break;
      }
      const tall = (0.025 + 0.075 * r() ** 2) * (1 - 0.6 * smooth(0.6, 1.25, Math.hypot(x, y) / reach));
      m4.compose(P.set(x, 0, y), Q.setFromAxisAngle(UP, r() * TAU), S.set(0.0045 + 0.005 * r(), tall, 1));
      blades.setMatrixAt(i, m4);
      blades.setColorAt(i, tone.setHSL(0.13 + 0.1 * r(), 0.35 + 0.25 * r(), 0.42 + 0.3 * r()));
      blades.userData.seat.setXYZW(i, x, y, (r() - 0.5) * 4, r());
    }
    blades.instanceMatrix.needsUpdate = blades.instanceColor.needsUpdate = blades.userData.seat.needsUpdate = true;
  }
  function set(next) {
    const many = next.length !== list.length;
    list = next.slice(0, max);
    if (many) {
      layout(list.length);
      sow();
      ground.scale.setScalar(reach * 1.7);
      fade.uReach.value = reach;
      stage.scene.fog.near = reach * 3.2;
      stage.scene.fog.far = reach * 13;
    }
    spots.forEach((s, i) => {
      s.want = i < list.length ? 1 : 0;
      const k = list[i]?.state || 'none';
      s.goal.set(LAMP[k]);
      s.dim = k === 'none' ? 0.18 : k === 'ok' ? 0.55 : 1;
    });
    if (stage.still)
      for (const s of spots) {
        s.size = s.want;
        s.lamp.copy(s.goal);
        s.bright = s.dim;
        s.call = s.dim > 0.9 ? s.want : 0;
      }
    if (many) stage.go('all');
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
      P.toArray(air.attributes.position.array, i * 3);
      C2.copy(s.lamp)
        .multiplyScalar(0.55 * s.call * s.size * pulse)
        .toArray(air.attributes.color.array, i * 3);
    });
    for (const m of [...solid, lens, spill, ball]) m.count = n;
    dots.setDrawRange(0, n);
    air.setDrawRange(0, n);
    ball.instanceMatrix.needsUpdate = ball.instanceColor.needsUpdate = air.attributes.position.needsUpdate = air.attributes.color.needsUpdate = true;
    at.needsUpdate =
      pos.needsUpdate =
      col.needsUpdate =
      lens.instanceColor.needsUpdate =
      spill.instanceMatrix.needsUpdate =
      spill.instanceColor.needsUpdate =
        true;
    if (blades) blades.userData.time.uTime.value = stage?.still ? 0 : now / 1000;
    swarm.begin();
    const few = Math.min(list.length, 12);
    for (let i = 0; i < few * bees; i++) {
      const b = fly[i],
        s = spots[i % few];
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
  const C2 = new Color();
  // ---- names over the hives, and a click that finds the nearest one
  const over = (i) => stage.where(P.set(spots[i].x, 0.84, spots[i].z));
  stage.on('frame', () => {
    if (!tags) return;
    tags.forEach((t, i) => {
      if (i >= list.length) {
        t.setAttribute('data-out', '');
        return;
      }
      const [x, y, front] = over(i);
      t.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      t.toggleAttribute('data-out', !front);
    });
  });
  const area = pointer || host;
  let start = null;
  area.addEventListener('pointerdown', (e) => {
    start = [e.clientX, e.clientY];
  });
  area.addEventListener('pointerup', (e) => {
    if (!start || !onPick || e.target.closest('button, a, input, label') || Math.hypot(e.clientX - start[0], e.clientY - start[1]) > 6) return;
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
  layout(hives.length);
  set([]);
  set(hives);
  for (const s of spots) {
    s.size = s.want;
    s.lamp.copy(s.goal);
    s.bright = s.dim;
    s.call = s.dim > 0.9 ? s.want : 0;
  }
  stage.resize();
  stage.go('all', true);
  return Object.assign(stage, {
    set,
    setTags(t) {
      tags = t;
    },
  });
}
