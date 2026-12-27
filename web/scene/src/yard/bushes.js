// Bushes round the yard, as coffee and lantana stand round hives in the uplands. A bush is a dark lump with sprays of leaves on small cards set
// all over it: the light takes the lump's own roundness, and the cards deep inside are dark. They stand behind the yard and beside it, never
// between the eye and a hive. Cards that cover each other are dear to draw, so the lump hides those behind it, the near ones are drawn first, and
// the material has no shine to work out.
import {
  CanvasTexture,
  Color,
  DoubleSide,
  IcosahedronGeometry,
  InstancedBufferAttribute,
  InstancedMesh,
  Matrix4,
  MeshLambertMaterial,
  PlaneGeometry,
  Quaternion,
  RepeatWrapping,
  SRGBColorSpace,
  Vector3,
} from 'three';
import { TAU, lerp, seeded, smooth } from '../kit.js';

const sheet = (w, h) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c.getContext('2d');
};
const picture = (g) => {
  const t = new CanvasTexture(g.canvas);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
};

/** One leaf on the sheet ``g``: where its foot is, which way it points, how long and how light it is. ``r``: the dice. */
function leaf(g, r, x, y, turn, long, light) {
  g.save();
  g.translate(x, y);
  g.rotate(turn);
  const w = long * (0.2 + 0.05 * r()),
    fill = g.createLinearGradient(-w, 0, w, 0);
  fill.addColorStop(0, `hsl(${92 + 12 * r()} 42% ${light - 5}%)`);
  fill.addColorStop(0.5, `hsl(${88 + 10 * r()} 44% ${light + 3}%)`);
  fill.addColorStop(1, `hsl(${84 + 10 * r()} 46% ${light + 8}%)`);
  g.fillStyle = fill;
  g.beginPath();
  g.moveTo(0, 0);
  g.bezierCurveTo(-w * 1.25, -long * 0.32, -w * 0.9, -long * 0.72, 0, -long);
  g.bezierCurveTo(w * 0.9, -long * 0.72, w * 1.25, -long * 0.32, 0, 0);
  g.fill();
  g.strokeStyle = `hsl(82 40% ${light * 1.5 + 8}% / 70%)`;
  g.lineWidth = 1.3;
  g.beginPath();
  g.moveTo(0, -2);
  g.lineTo(0, -long * 0.9);
  g.stroke();
  g.restore();
}

/** What is seen between the sprays: leaves upon leaves in the shade, with no gap, and no seam where the sheet meets itself. */
function thicket(n = 256) {
  const g = sheet(n, n),
    r = seeded(8);
  g.fillStyle = '#0f170a';
  g.fillRect(0, 0, n, n);
  for (let i = 0; i < 300; i++) {
    const at = [r() * n, r() * n, r() * TAU, n * (0.13 + 0.06 * r()), 6 + (9 * i) / 300],
      dice = 1 + i;
    for (const dx of [-n, 0, n])
      for (const dy of [-n, 0, n]) leaf(g, seeded(dice), at[0] + dx, at[1] + dy, ...at.slice(2));
  }
  const t = picture(g);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.repeat.set(4, 2);
  return t;
}

/** Two sprays side by side: leaves on a twig, and the same with small white flowers. Drawn once, nothing is fetched. */
function sprays(n = 384) {
  const g = sheet(2 * n, n),
    r = seeded(31);
  for (let t = 0; t < 2; t++) {
    g.save();
    g.beginPath();
    g.rect(t * n, 0, n, n);
    g.clip();
    g.translate((t + 0.5) * n, 0);
    g.strokeStyle = '#4a3a22';
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(0, n);
    g.quadraticCurveTo(6, n * 0.55, -4, n * 0.2);
    g.stroke();
    // three twigs, each with its leaves; what is drawn last lies on top, nearer the tip and in the light
    for (const [x0, lean, tall] of [
      [-0.16, -0.5, 0.62],
      [0.17, 0.46, 0.66],
      [0, 0.02, 0.86],
    ])
      for (let i = 0; i < 15; i++) {
        const up = i / 15,
          side = i % 2 ? 1 : -1;
        leaf(
          g,
          r,
          n * (x0 * 0.5 + lean * 0.42 * up),
          n * (0.97 - tall * 0.86 * up),
          lean * 0.7 + side * lerp(1.3, 0.3, up) + 0.35 * (r() - 0.5),
          n * (0.235 - 0.06 * up) * (0.8 + 0.35 * r()),
          17 + 17 * up * r() + 6 * up,
        );
      }
    if (t)
      for (let i = 0; i < 12; i++) {
        const x = (r() - 0.5) * n * 0.7,
          y = n * (0.16 + 0.56 * r());
        for (let k = 0; k < 5; k++) {
          const a = (k / 5) * TAU + r();
          g.fillStyle = `hsl(48 60% ${90 + 6 * r()}%)`;
          g.beginPath();
          g.ellipse(x + 9 * Math.cos(a), y + 9 * Math.sin(a), 9.4, 5, a, 0, TAU);
          g.fill();
        }
        g.fillStyle = '#e8b93c';
        g.beginPath();
        g.arc(x, y, 3.6, 0, TAU);
        g.fill();
      }
    g.restore();
  }
  return picture(g);
}

/** ``room``: bushes at most; ``cards``: sprays on each. */
function hedge({ room = 40, cards = 130 } = {}) {
  const card = new PlaneGeometry(1, 1, 1, 2).translate(0, 0.42, 0),
    at = card.attributes.position;
  for (let i = 0; i < at.count; i++) at.setZ(i, 0.2 * (at.getY(i) - 0.42) ** 2 - 0.02); // a spray is never flat
  const out = new InstancedBufferAttribute(new Float32Array(room * cards * 4), 4), // which way is out of the bush, and how deep inside the card sits
    look = new InstancedBufferAttribute(new Float32Array(room * cards * 2), 2); // with flowers or without; its own time to sway
  card.setAttribute('aOut', out);
  card.setAttribute('aLook', look);
  const time = { uTime: { value: 0 } },
    leaves = new MeshLambertMaterial({ map: sprays(), alphaTest: 0.45, side: DoubleSide });
  leaves.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, time);
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        '#include <common>\nattribute vec4 aOut; attribute vec2 aLook; uniform float uTime; varying float vDeep; varying float vRise; varying vec3 vOut;',
      )
      .replace('#include <uv_vertex>', '#include <uv_vertex>\n vMapUv.x = (vMapUv.x + aLook.x) * 0.5;')
      .replace(
        '#include <begin_vertex>',
        '#include <begin_vertex>\n vDeep = aOut.w; vRise = aOut.y; vOut = normalize((viewMatrix * vec4(aOut.xyz, 0.0)).xyz); transformed.x += 0.05 * position.y * sin(uTime * 1.25 + aLook.y);',
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vDeep; varying float vRise; varying vec3 vOut;')
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= mix(0.2, 1.0, vDeep);')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vOut); vec3 nonPerturbedNormal = normal;')
      .replace(
        '#include <lights_fragment_maps>', // the light of the sky and of the grass; and the sun comes through a leaf from behind
        'irradiance += mix(vec3(0.8, 0.8, 0.55), vec3(1.6, 1.68, 1.75), 0.5 + 0.5 * vRise); totalEmissiveRadiance += diffuseColor.rgb * vec3(0.16, 0.18, 0.05) * vDeep;',
      );
  };
  const mesh = new InstancedMesh(card, leaves, room * cards),
    lump = new InstancedMesh(new IcosahedronGeometry(1, 2), new MeshLambertMaterial({ map: thicket() }), room);
  mesh.receiveShadow = lump.castShadow = true;
  mesh.frustumCulled = lump.frustumCulled = false;
  mesh.count = lump.count = 0;
  lump.renderOrder = -2;
  const M = new Matrix4(),
    Q = new Quaternion(),
    Q2 = new Quaternion(),
    P = new Vector3(),
    S = new Vector3(),
    V = new Vector3(),
    UP = new Vector3(0, 1, 0),
    EYE = new Vector3(0.1, 0.55, 0.83), // where the yard is mostly looked at from
    tone = new Color();
  return {
    parts: [lump, mesh],
    /** ``list``: { x, z, r, h } of every bush: where it stands, how wide and how high it is. */
    grow(list) {
      const r = seeded(17);
      let k = 0;
      lump.count = Math.min(room, list.length);
      for (const [n, b] of list
        .slice(0, room)
        .sort((p, q) => q.z - p.z)
        .entries()) {
        const flowers = r() < 0.34 ? 0.42 : 0,
          hue = 0.27 + 0.05 * r(),
          pale = r(),
          set = [];
        lump.setMatrixAt(
          n,
          M.compose(P.set(b.x, 0.08 * b.h, b.z), Q.identity(), S.set(b.r * 0.62, b.h * 0.6, b.r * 0.62)),
        );
        for (let i = 0; i < cards; i++) {
          const a = r() * TAU,
            y = r() ** 1.05, // the height on the dome
            flat = Math.sqrt(1 - y * y),
            deep = lerp(0.6, 1, r() ** 0.6),
            bump = 1 + 0.17 * Math.sin(3 * a + 9 * pale) * flat + 0.12 * Math.sin(5 * a + 4 * y),
            way = new Vector3(Math.cos(a) * flat, y * 0.9 + 0.12, Math.sin(a) * flat).normalize();
          set.push({
            way,
            y,
            deep,
            far: deep * bump,
            spin: r() * TAU,
            size: b.r * (0.44 + 0.24 * r()),
            bloom: r(),
            beat: r() * TAU,
            c: [r(), r(), r()],
          });
        }
        set.sort((p, q) => q.far * q.way.dot(EYE) - p.far * p.way.dot(EYE));
        for (const { way, y, deep, far, spin, size, bloom, beat, c } of set) {
          P.set(b.x + way.x * b.r * far, Math.max(0.02, way.y * b.h * far - 0.12 * b.h), b.z + way.z * b.r * far);
          V.copy(way).lerp(UP, 0.35).normalize();
          Q.setFromUnitVectors(UP, V).multiply(Q2.setFromAxisAngle(UP, spin));
          mesh.setMatrixAt(k, M.compose(P, Q, S.set(size, size, size)));
          out.setXYZW(k, way.x, way.y, way.z, smooth(0.5, 1, deep) * lerp(0.62, 1, y));
          look.setXY(k, deep > 0.78 && bloom < flowers ? 1 : 0, beat);
          mesh.setColorAt(
            k,
            tone.setHSL(
              hue - 0.05 * c[0] - 0.04 * pale,
              0.12 + 0.22 * c[1],
              0.76 + 0.2 * c[2] + 0.04 * pale,
              SRGBColorSpace,
            ),
          );
          k++;
        }
      }
      mesh.count = k;
      for (const a of [mesh.instanceMatrix, mesh.instanceColor, lump.instanceMatrix, out, look])
        if (a) a.needsUpdate = true;
    },
    sway(seconds) {
      time.uTime.value = seconds;
    },
  };
}

/** Bushes behind the yard and on both sides of it: they frame it, and leave the paths and the painted boards free. ``shade``: the dark on the ground under
 *  them; ``touchy``: a phone, which gets fewer leaves. */
export function border(shade, touchy) {
  const green = hedge({ cards: touchy ? 70 : 130 }),
    foot = new InstancedMesh(new PlaneGeometry(1, 1).rotateX(-Math.PI / 2), shade, 40),
    M = new Matrix4(),
    P = new Vector3(),
    Q = new Quaternion(),
    S = new Vector3();
  foot.renderOrder = -1;
  /** ``yard``: layout.js. */
  function round({ area, list }) {
    const r = seeded(29),
      bushes = [],
      put = (x, z) => {
        const wide = 0.5 + 0.32 * r();
        if (r() < 0.22) return; // a gap to go through
        bushes.push({ x: x + 0.3 * (r() - 0.5), z: z + 0.3 * (r() - 0.5), r: wide, h: wide * (1.25 + 0.35 * r()) });
      },
      [x0, x1, z0, z1] = [area.x0 - 1.5, area.x1 + 1.35, area.z0 - 1.75, area.z1 + (list.length > 8 ? 0.4 : -0.6)]; // a small yard is looked at from close by
    for (let x = x0; x <= x1; x += 1.05) put(x, z0);
    for (let z = z0 + 1.1; z <= z1; z += 1.15) {
      put(x0, z);
      put(x1, z);
    }
    green.grow(bushes);
    bushes
      .slice(0, 40)
      .forEach((b, i) =>
        foot.setMatrixAt(i, M.compose(P.set(b.x, 0.004, b.z), Q.identity(), S.set(b.r * 3.1, 1, b.r * 3.1))),
      );
    foot.count = Math.min(40, bushes.length);
    foot.instanceMatrix.needsUpdate = true;
  }
  return { parts: [foot, ...green.parts], round, sway: green.sway };
}
