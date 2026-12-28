// The round of the day: chevrons on the grass from hive to hive, in the order they are opened.
import {
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  DoubleSide,
  Mesh,
  MeshBasicMaterial,
  RepeatWrapping,
  SRGBColorSpace,
} from 'three';
import { lerp } from '../kit.js';

/** Arrow heads one after the other, for a way on the grass. */
export function chevrons() {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 64;
  const g = c.getContext('2d');
  g.lineJoin = g.lineCap = 'round';
  for (const [w, colour] of [
    [27, 'rgba(24,28,14,.5)'],
    [15, '#ffffff'],
  ]) {
    g.strokeStyle = colour;
    g.lineWidth = w;
    g.beginPath();
    g.moveTo(42, 15);
    g.lineTo(74, 32);
    g.lineTo(42, 49);
    g.stroke();
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = RepeatWrapping;
  t.anisotropy = 16;
  return t;
}
/** The same way, kept to the right of itself: where the keeper comes back along a row, the arrows of both directions stand side by side. */
export function rightHand(way, off) {
  const sides = way.slice(1).map(([x, z], i) => {
    const dx = x - way[i][0],
      dz = z - way[i][1],
      l = Math.hypot(dx, dz) || 1;
    return [(-dz / l) * off, (dx / l) * off];
  });
  return way.flatMap(([x, z], i) => {
    const a = sides[i - 1] || sides[i],
      b = sides[i] || a;
    if (!a) return [[x, z]];
    const with_ = (a[0] * b[0] + a[1] * b[1]) / (off * off); // 1 straight on, 0 round a corner, -1 back again
    return with_ < -0.5
      ? [
          [x + a[0], z + a[1]],
          [x + b[0], z + b[1]],
        ]
      : [[x + (a[0] + b[0]) / (1 + with_), z + (a[1] + b[1]) / (1 + with_)]];
  });
}
/** ``yard``: layout.js; ``spread``: how far the hives stand from each other; ``group``: where the line is drawn. */
export function walkway(yard, spread, group) {
  let walk = null, // the line on the ground
    round = [], // the hives on it, first to last
    pace = 0;
  /** ``order``: the numbers of the hives in the order they are opened; none takes the line away. */
  function draw(order = round) {
    const { list, spots, plots, reach } = yard;
    round = order.filter((i) => i < list.length);
    if (walk) {
      group.remove(walk);
      walk.geometry.dispose();
      walk.material.map.dispose();
      walk.material.dispose();
      walk = null;
    }
    if (round.length) {
      // the keeper walks behind the rows and stops behind each hive, never in front of its door; from row to row he goes through a gap
      const behind = 0.5,
        gap = spread[0] / 2,
        [first] = round,
        p = plots[list[first].zone ?? 0],
        way = [[(p ? p[0] : spots[first].x - 1) - 0.42, spots[first].z - behind]];
      for (const i of round) {
        const { x, z: d } = spots[i],
          [px, pz] = way.at(-1),
          to = d - behind;
        if (Math.abs(to - pz) > spread[1] / 2) {
          const through = px + (x < px - 0.1 ? -gap : gap);
          way.push([through, pz], [through, to]);
        }
        way.push([x, to]);
      }
      const wide = 0.05 + 0.013 * reach;
      let line = rightHand(
        way.filter((q, i) => !i || Math.hypot(q[0] - way[i - 1][0], q[1] - way[i - 1][1]) > 0.02),
        0.8 * wide,
      );
      for (let k = 0; k < 3; k++)
        line = line.flatMap((q, i) => {
          const n = line[i + 1];
          if (!n) return [q];
          const long = Math.hypot(n[0] - q[0], n[1] - q[1]),
            cut = Math.min(0.25, 0.16 / Math.max(long, 1e-6)); // round corners, straight ways between them
          return [
            i ? [lerp(q[0], n[0], cut), lerp(q[1], n[1], cut)] : q,
            [lerp(q[0], n[0], 1 - cut), lerp(q[1], n[1], 1 - cut)],
            ...(i === line.length - 2 ? [n] : []),
          ];
        });
      const pos = [],
        uv = [],
        face = [];
      let long = 0;
      line.forEach((q, i) => {
        const a = line[Math.max(0, i - 1)],
          b = line[Math.min(line.length - 1, i + 1)],
          dx = b[0] - a[0],
          dz = b[1] - a[1],
          l = Math.hypot(dx, dz) || 1;
        if (i) long += Math.hypot(q[0] - a[0], q[1] - a[1]);
        for (const side of [-1, 1]) {
          pos.push(q[0] - (side * wide * dz) / l, 0.05, q[1] + (side * wide * dx) / l);
          uv.push(long / (wide * 4), side < 0 ? 0 : 1);
        }
        if (i) face.push(2 * i - 2, 2 * i, 2 * i - 1, 2 * i - 1, 2 * i, 2 * i + 1);
      });
      const g = new BufferGeometry()
        .setAttribute('position', new BufferAttribute(new Float32Array(pos), 3))
        .setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
      g.setIndex(face);
      walk = new Mesh(
        g,
        new MeshBasicMaterial({
          map: chevrons(),
          transparent: true,
          depthWrite: false,
          side: DoubleSide,
          toneMapped: false,
        }),
      );
      walk.renderOrder = 3;
      group.add(walk);
    }
  }
  return {
    draw,
    get on() {
      return round.length > 0;
    },
    /** The chevrons run on. */
    run(dt) {
      if (walk) walk.material.map.offset.x = pace = (pace - dt * 0.35) % 1;
    },
  };
}
