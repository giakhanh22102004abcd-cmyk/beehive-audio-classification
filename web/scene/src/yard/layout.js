// Where everything in the yard stands: the hives in rows, a little uneven, the way hives stand on real ground, zone behind zone.
import { Color } from 'three';
import { LAMP, clamp } from '../kit.js';

/** The yard as the other files see it. ``list``: the hives; ``names``: the zones; ``spots``: where each hive stands and how its lamp is; ``plots``: the ground
 *  of each zone; ``area``: the ground of all; ``reach``: half its length. ``arrange()`` works them out anew. */
export function layout({ host, max, zones, spread, across, az, el, signs, things, rnd }) {
  const lean = zones.length ? 0 : spread[0] / 2 - spread[1] * Math.tan(az); // the back hives stand in the gaps of the front ones, as the camera sees them
  const spots = [],
    plots = []; // a zone on the ground: [x0, z0, x1, z1]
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
  const area = { x0: 0, x1: 0, z0: 0, z1: 0 };
  const yard = { list: [], names: zones, rows: 1, reach: 1, spots, plots, area, arrange };
  function arrange() {
    const { list, names } = yard,
      n = list.length,
      wide = host.clientWidth && host.clientHeight ? host.clientWidth / host.clientHeight : 1.4,
      own = names.length
        ? names.map((_, k) => list.flatMap((h, i) => ((h.zone ?? 0) === k ? [i] : [])))
        : [list.map((_, i) => i)],
      most = Math.max(1, ...own.map((q) => q.length)),
      gap = names.length ? 1.5 : 0,
      misfit = (c) => {
        // how far a yard of ``c`` hives in a row is from the shape of the panel, as the camera sees it
        const deep = own.reduce((t, q) => t + Math.max(1, Math.ceil(q.length / c)) * spread[1] + gap, -gap);
        return Math.abs(Math.log((c * spread[0] + 0.6) / (deep * Math.sin(el) + 0.8 * Math.cos(el)) / wide));
      };
    let cols = across || clamp(Math.round(Math.sqrt(n * wide * 1.15)), 1, Math.max(n, 1));
    if (names.length) for (let c = (cols = Math.min(2, most)); c <= most; c++) if (misfit(c) < misfit(cols)) cols = c;
    plots.length = 0;
    let z0 = 0;
    yard.rows = 0;
    // the first zone stands at the back, as it is read first
    for (const q of own) {
      const deep = Math.max(1, Math.ceil(q.length / cols));
      q.forEach((i, j) => {
        const s = spots[i],
          row = Math.floor(j / cols),
          inRow = Math.min(cols, q.length - row * cols);
        if (!s) return;
        s.x =
          (names.length ? (j % cols) - (cols - 1) / 2 : (j % cols) - (inRow - 1) / 2) * spread[0] +
          s.dx +
          (row % 2) * lean;
        s.z = z0 + row * spread[1] + s.dz;
      });
      if (names.length)
        plots.push([
          (-(cols - 1) / 2) * spread[0] - 0.62,
          z0 - 0.66,
          ((cols - 1) / 2) * spread[0] + 0.62,
          z0 + (deep - 1) * spread[1] + 0.86,
        ]);
      z0 += deep * spread[1] + gap;
      yard.rows += deep;
    }
    const used = spots.slice(0, Math.max(n, 1)),
      mid = (Math.min(...used.map((s) => s.z)) + Math.max(...used.map((s) => s.z))) / 2;
    for (const s of used) s.z -= mid;
    for (const p of plots) {
      p[1] -= mid;
      p[3] -= mid;
    }
    area.x0 = Math.min(
      ...used.map((s) => s.x - 0.34),
      ...things.map((o) => o.x - o.r),
      ...plots.map((p) => p[0] - (signs ? 0.8 : 0.4)),
    );
    area.x1 = Math.max(...used.map((s) => s.x + 0.34), ...things.map((o) => o.x + o.r), ...plots.map((p) => p[2]));
    area.z0 = Math.min(...used.map((s) => s.z - 0.34), ...plots.map((p) => p[1]));
    area.z1 = Math.max(...used.map((s) => s.z + 0.34), ...plots.map((p) => p[3]));
    yard.reach = Math.max(1.2, Math.hypot(area.x1 - area.x0, area.z1 - area.z0) / 2);
  }

  return yard;
}
