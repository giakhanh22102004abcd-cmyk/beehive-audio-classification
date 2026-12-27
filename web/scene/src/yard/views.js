// Where the camera stands: before the whole yard, before one zone, or near one hive.
import { Vector3 } from 'three';
import { lerp } from '../kit.js';
import { NAME, POINTER } from './names.js';

const A = new Vector3(),
  P = new Vector3();

/** ``names``: names.js, whose names need room as well; ``go``: { one, zone }, the hive and the zone to look at; ``safe``: the part of the picture that nothing covers. */
export function yardViews({ host, yard, names, go, safe, az, el, fov }) {
  /** How far back the camera must stand for a piece of the ground to fit, hives and names and all, and where its middle then is. */
  const fit = (area) => {
    const { spots, rows, reach } = yard,
      tall = 0.8,
      corner = [],
      inside = (s) => s.x > area.x0 && s.x < area.x1 && s.z > area.z0 && s.z < area.z1,
      named = names.plates((i) => inside(spots[i]) && [0, 0]);
    for (const x of [area.x0, area.x1])
      for (const d of [area.z0, area.z1])
        for (const y of [0, d > 0 && rows > 1 ? 0.5 : tall]) corner.push(new Vector3(x, y, d));
    const [bx0, by0, bx1, by1] = safe?.() || [0, 0, host.clientWidth || 1, host.clientHeight || 1],
      shape = (bx1 - bx0) / (by1 - by0),
      back = new Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)),
      right = new Vector3(Math.cos(az), 0, -Math.sin(az)),
      up = new Vector3().crossVectors(back, right),
      mid = new Vector3(0, 0.3, 0),
      t = 2 * Math.tan((fov * Math.PI) / 360),
      dots_ = (by1 - by0) / t; // px in one unit of the picture plane
    let far = 4 * reach,
      w = 1,
      h = 1;
    for (let k = 0; k < 14; k++) {
      let x0 = 9,
        x1 = -9,
        y0 = 9,
        y1 = -9;
      const on = (p) => {
        A.copy(p).sub(mid);
        const deep = far - A.dot(back);
        return [A.dot(right) / deep, A.dot(up) / deep];
      };
      for (const c of corner) {
        const [px, py] = on(c);
        x0 = Math.min(x0, px);
        x1 = Math.max(x1, px);
        y0 = Math.min(y0, py);
        y1 = Math.max(y1, py);
      }
      for (const n of named) {
        const [px, py] = on(P.set(spots[n.i].x, NAME, spots[n.i].z));
        n.x = px * dots_;
        n.y = -py * dots_;
      }
      names.stack(named);
      for (const n of named) {
        x0 = Math.min(x0, (n.x - n.w / 2) / dots_);
        x1 = Math.max(x1, (n.x + n.w / 2) / dots_);
        y1 = Math.max(y1, (n.up + n.h + POINTER - n.y) / dots_);
      }
      mid.addScaledVector(right, ((x0 + x1) / 2) * far * 0.9).addScaledVector(up, ((y0 + y1) / 2) * far * 0.9);
      const need = Math.max((x1 - x0) / (t * shape), (y1 - y0) / t) * 1.06;
      far = lerp(far, far * need, 0.75);
      w = h = 0;
      if (k > 11) {
        h = far * t;
        w = h * shape;
      }
    }
    return { at: mid, az, el, fov, w, h, light: Math.max(0.9, reach * 1.12), open: 0 };
  };
  const close = () => {
    const s = yard.spots[go.one] || yard.spots[0];
    return {
      at: new Vector3(s.x, 0.4, s.z),
      az,
      el: 0.6,
      fov,
      w: 2.4,
      h: 1.7,
      light: Math.max(0.9, yard.reach * 1.12),
      open: 0,
    };
  };
  const plot = () => {
    const p = yard.plots[go.zone];
    return p
      ? { ...fit({ x0: p[0], z0: p[1], x1: p[2], z1: p[3] }), light: Math.max(0.9, yard.reach * 1.12) }
      : fit(yard.area);
  };
  return { all: () => fit(yard.area), one: close, zone: plot };
}
