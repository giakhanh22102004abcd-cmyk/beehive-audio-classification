// What is written on things: the name painted on a hive, and the one burnt into the microphone's frame.
import {
  CanvasTexture,
  LinearFilter,
  LinearMipmapLinearFilter,
  Mesh,
  MeshStandardMaterial,
  PlaneGeometry,
  SRGBColorSpace,
} from 'three';
import { seeded } from '../kit.js';

const FONT = '"Be Vietnam Pro", system-ui, sans-serif';

/** A picture that lies on a surface: drawn once, see-through where nothing is drawn. ``w`` and ``h`` in metres. */
function decal(w, h, n, draw, o = {}) {
  const c = document.createElement('canvas');
  c.width = n;
  c.height = Math.round((n * h) / w);
  const g = c.getContext('2d'),
    t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 16;
  t.minFilter = LinearMipmapLinearFilter;
  t.magFilter = LinearFilter;
  const m = new Mesh(
    new PlaneGeometry(w, h),
    new MeshStandardMaterial({
      map: t,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      ...o,
    }),
  );
  m.receiveShadow = true;
  m.userData.draw = (...a) => {
    g.clearRect(0, 0, c.width, c.height);
    g.save();
    draw(g, c.width, c.height, ...a);
    g.restore();
    t.needsUpdate = true;
  };
  return m;
}

/** The hive's name, in white paint on its side and over its door: the hive on show is the hive in the list. */
export function nameplate(W, L) {
  const paint = (g, w, h, text) => {
      if (!text) return;
      let size = h * 0.92;
      do g.font = `700 ${(size *= 0.94)}px ${FONT}`;
      while (g.measureText(text).width > w * 0.94);
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillStyle = '#fffaf0';
      g.fillText(text, w / 2, h / 2);
      g.globalCompositeOperation = 'destination-out'; // a brush, wood underneath, and some years outdoors
      const r = seeded(17);
      for (let i = 0; i < 900; i++) {
        g.fillStyle = `rgba(0,0,0,${(0.06 + 0.3 * r()).toFixed(2)})`;
        g.fillRect(r() * w, r() * h, 8 + 70 * r() * r(), 0.8 + 1.8 * r());
      }
    },
    side = decal(0.19, 0.075, 768, paint, { roughness: 0.75 }),
    front = decal(0.19, 0.075, 768, paint, { roughness: 0.75 });
  side.rotation.y = Math.PI / 2;
  side.position.set(W / 2 + 0.0004, 0.275, 0.13);
  front.position.set(0, 0.29, L / 2 + 0.0004);
  return {
    parts: [side, front],
    write(text) {
      const t = String(text ?? '').slice(0, 18);
      side.userData.draw(t);
      front.userData.draw(t);
    },
  };
}

/** The name burnt into the upper slat of the microphone's frame, one for each side of the comb. */
export function brand([half, , high], z) {
  const w = 0.034,
    h = 0.0072;
  return [0, Math.PI].map((turn) => {
    const m = decal(
      w,
      h,
      1088,
      (g, W, H) => {
        g.font = `700 ${H * 0.62}px ${FONT}`;
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.shadowColor = 'rgba(70,34,10,.55)'; // the wood is browned a little beside every stroke
        g.shadowBlur = H * 0.09;
        g.fillStyle = 'rgba(52,26,10,.88)';
        g.fillText('NGHE TỔ', W / 2, H * 0.55);
      },
      { roughness: 0.85 },
    );
    m.userData.draw();
    m.rotation.y = Math.PI / 2 + turn;
    m.position.set((turn ? -1 : 1) * (half - 0.0003), z + high - 0.0043, 0);
    return m;
  });
}
