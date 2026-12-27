// Painted boards at the corner of the zones, each on its leg.
import { BoxGeometry, CanvasTexture, CylinderGeometry, Group, Mesh, MeshStandardMaterial, SRGBColorSpace } from 'three';
import { clamp } from '../kit.js';

/** How large a board is in a yard of that reach, so that it can be read there. */
export const boardSize = (reach) => clamp(0.62 + reach * 0.045, 0.7, 1.15);

function painted(text) {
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

/** ``pine``: the wood of the hives; ``az``: from where the camera looks, so that the boards face it. */
export function boards(pine, az) {
  const posts = new Group(),
    wood = pine.clone();
  wood.color.set('#d8c4a4');
  function raise({ plots, names, reach }) {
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
        size = boardSize(reach),
        leg = new Mesh(new CylinderGeometry(0.018, 0.022, 0.86 * size, 10), wood),
        face = new Mesh(new BoxGeometry(0.62 * size, 0.31 * size, 0.018), [
          wood,
          wood,
          wood,
          wood,
          new MeshStandardMaterial({ map: painted(names[k]), roughness: 0.7 }),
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
  return { posts, raise };
}
