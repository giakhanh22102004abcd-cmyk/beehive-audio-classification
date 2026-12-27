// Nghe Tổ, a yard to try things in. Whoever has no recordings yet gets twelve hives: real hours of the four real ones, moved to today, and three openings
// made up, so that every button of a yard of one's own can be pressed. One press clears it away, and so does anything of the keeper's own that comes in.

const DAY = 24 * 3600e3,
  HOUR = 3600e3;
// the sample whose hour is the hive's "now", its zone, and what was found in it before: [finding, days ago, the lamp of that day]
const PLAN = [
  ['s4-rejecting2-1', 'Khu A'],
  ['s4-queenright3-2', 'Khu A'],
  ['s5-queenright3-2', 'Khu A'],
  ['s1-rejecting2-1', 'Khu A', ['cells', 1, 'alarm']],
  ['s5-rejecting2-2', 'Khu B'],
  ['s1-queenright3-1', 'Khu B'],
  ['s4-queenless1-1', 'Khu B'],
  ['s4-queenright3-1', 'Khu B', ['none', 3, 'alarm']],
  ['s3-queenright0-1', 'Khu C'],
  ['s1-queenright3-2', 'Khu C', ['queen', 6, 'ok']],
  ['s3-queenright0-2', 'Khu C'],
  ['s4-queenright0-1', 'Khu C'],
];
const iso = (ms) => new Date(ms).toISOString().slice(0, 16),
  wall = (t) => Date.parse(`${t.slice(0, 16)}Z`), // the clock on the wall, as the notebook writes it
  here = () => Date.now() - new Date().getTimezoneOffset() * 60e3;

/** The twelve hives, their last recording an hour old. ``FINDINGS``: the sheets of what may be found (acts.js), for the day agreed. */
export function yard({ samples, hives }, FINDINGS) {
  return PLAN.map(([id, zone, opened], k) => {
    const s = samples.find((x) => x.id === id),
      real = hives.find((h) => h.id === s.hive),
      end = real.t.indexOf(s.time),
      by = here() - HOUR - wall(s.time),
      entries = real.t.slice(0, end + 1).map((t, i) => ({
        id: `thu:${k + 1}-${i}`,
        t: iso(wall(t) + by),
        mark: !!real.baseline[i],
        file: '',
        score_raw: real.hourly[i],
      })),
      checks = [];
    if (opened) {
      const [found, ago, st] = opened,
        t = here() - ago * DAY,
        again = st === 'alarm' && FINDINGS[found].ways[0].again;
      checks.push({
        t: `${iso(t).slice(0, 10)}T08:20`,
        found,
        st,
        score: null,
        ...(again ? { way: 0, again: iso(t + again.days * DAY).slice(0, 10), ask: again.ask } : {}),
      });
    }
    return { id: `thu:${k + 1}`, name: `Tổ ${k + 1}`, zone, trial: { of: id, by }, entries, checks };
  });
}
/** A yard that was put up yesterday is of today again: all its hours move along. True when something has moved. */
export function renew(hives) {
  let moved = false;
  for (const h of hives.filter((x) => x.trial)) {
    const by = here() - HOUR - wall(h.entries.at(-1)?.t || iso(here() - HOUR));
    if (by < 6 * HOUR) continue;
    for (const e of h.entries) e.t = iso(wall(e.t) + by);
    for (const c of h.checks || []) {
      c.t = iso(wall(c.t) + by);
      if (c.again) c.again = iso(wall(`${c.again}T12:00`) + Math.round(by / DAY) * DAY).slice(0, 10);
    }
    h.trial.by += by;
    moved = true;
  }
  return moved;
}
