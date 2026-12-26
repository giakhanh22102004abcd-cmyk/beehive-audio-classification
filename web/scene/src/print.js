// What is written on things: the name painted on a hive, and the small print and screws on the face of the recorder.
import {
  CanvasTexture,
  LinearFilter,
  LinearMipmapLinearFilter,
  Mesh,
  MeshStandardMaterial,
  PlaneGeometry,
  SRGBColorSpace,
} from 'three';
import { TAU, seeded } from './kit.js';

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

/** The face of the recorder: the seam of its lid, four screws, its name. One for each side of the comb. */
export function recorderFace([half, wide, high], z) {
  const w = 2 * wide,
    h = 2 * high,
    mm = 16; // dots a millimetre
  return [0, Math.PI].map((turn) => {
    const m = decal(
      w,
      h,
      Math.round(w * 1000 * mm),
      (g, W, H) => {
        g.lineWidth = 5;
        for (const [d, c] of [
          [0, 'rgba(60,54,44,.55)'],
          [5, 'rgba(255,255,255,.7)'],
        ]) {
          g.strokeStyle = c;
          g.beginPath();
          g.roundRect(3.1 * mm + d, 3.1 * mm + d, W - 6.2 * mm - 2 * d, H - 6.2 * mm - 2 * d, 5.5 * mm);
          g.stroke();
        }
        for (const [x, y, a] of [
          [6.6, 6.6, 0.3],
          [W / mm - 6.6, 6.6, 1.1],
          [6.6, H / mm - 6.6, 0.8],
          [W / mm - 6.6, H / mm - 6.6, 0.1],
        ]) {
          g.save();
          g.translate(x * mm, y * mm);
          g.fillStyle = 'rgba(50,44,36,.5)';
          g.beginPath();
          g.arc(0, 0, 2 * mm, 0, TAU);
          g.fill();
          const q = g.createLinearGradient(-mm, -mm, mm, mm);
          q.addColorStop(0, '#f2f2ef');
          q.addColorStop(1, '#8b8d8c');
          g.fillStyle = q;
          g.beginPath();
          g.arc(0, 0, 1.6 * mm, 0, TAU);
          g.fill();
          g.rotate(a);
          g.fillStyle = '#2f2f2e';
          g.fillRect(-1.05 * mm, -0.22 * mm, 2.1 * mm, 0.44 * mm);
          g.fillRect(-0.22 * mm, -1.05 * mm, 0.44 * mm, 2.1 * mm);
          g.restore();
        }
        g.fillStyle = 'rgba(52,47,40,.86)';
        g.font = `600 ${3.6 * mm}px ${FONT}`;
        g.textAlign = 'center';
        g.fillText('Nghe Tổ', W / 2, H - 5.4 * mm);
      },
      { roughness: 0.42 },
    );
    m.userData.draw();
    m.rotation.y = Math.PI / 2 + turn;
    m.position.set((turn ? -1 : 1) * (half + 0.0002), z, 0);
    return m;
  });
}
