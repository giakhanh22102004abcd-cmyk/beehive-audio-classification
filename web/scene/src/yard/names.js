// Names over the hives and over the zones. They keep their size on the screen, however far the camera stands, and no two lie over each other.
import { Vector3 } from 'three';
import { boardSize } from './boards.js';
import { lerp } from '../kit.js';

const P = new Vector3();
export const NAME = 0.84, // how high over the ground a name points
  POINTER = 8; // and how far above that its letters begin, in px

/** ``tags``: one label a hive; ``signs``: one label a zone, over its board, or to the left of it where the picture is narrow. ``yard``: layout.js. */
export function nameplates({ host, yard, tags, signs, fov }) {
  /** The names that ``seen`` finds a place for, with the room each takes; the others are put away. */
  const plates = (seen) =>
    (tags || []).flatMap((t, i) => {
      const b = t.firstElementChild,
        at = b && i < yard.list.length && seen(i);
      t.toggleAttribute('data-out', !at);
      return at ? [{ t, i, x: at[0], y: at[1], w: b.offsetWidth, h: b.offsetHeight, up: 0 }] : [];
    });
  /** No two names lie over each other: from the front of the yard to the back, each is lifted above those already placed. */
  function stack(names) {
    names.sort((a, b) => b.y - a.y);
    names.forEach((n, k) => {
      n.up = 0;
      for (let more = true, tries = 0; more && tries < 8; tries++) {
        more = false;
        for (const q of names.slice(0, k)) {
          const beside = Math.abs(q.x - n.x) >= (q.w + n.w) / 2 + 4,
            above = q.y - q.up - q.h - 5; // the lowest place over that name
          if (beside || n.y - n.up <= above || n.y - n.up - n.h >= q.y - q.up + 5) continue;
          n.up = n.y - above;
          more = true;
        }
      }
      if (n.up > 3 * n.h) n.up = 0; // in a very full yard names may touch rather than float away from their hives
    });
  }
  /** A zone's name stands over its painted board; in a narrow picture beside its middle, where there is room. */
  const slim = () => host.clientWidth < 440,
    signAt = (k) => {
      const [x0, z0, , z1] = yard.plots[k];
      return slim() ? P.set(x0 - 0.1, 0.02, (z0 + z1) / 2) : P.set(x0 - 0.1, 0.72 * boardSize(yard.reach), z1 + 0.06);
    };
  const lifted = []; // how far each name stands above its usual place
  /** Puts every name where its hive now is on the screen. */
  function place(stage) {
    const { spots, plots, reach } = yard;
    const names = plates((i) => {
      const at = stage.where(P.set(spots[i].x, NAME, spots[i].z));
      return at[2] && at;
    });
    stack(names);
    for (const { t, i, x, y, up } of names) {
      const high = (lifted[i] = stage.still ? up : lerp(lifted[i] ?? up, up, 0.15));
      t.style.transform = `translate(${x.toFixed(1)}px, ${(y - high).toFixed(1)}px)`;
      t.style.setProperty('--up', `${high.toFixed(1)}px`); // a line ties a lifted name to its hive
      t.style.zIndex = high > 1 ? 0 : 1; // and passes behind the names in front
    }
    // a few hives seen from near: there the painted boards can be read, and a name over them would only be in the way
    const legible = (at) =>
        (0.62 * boardSize(reach) * host.clientHeight) / (2 * at[3] * Math.tan((fov * Math.PI) / 360)) > 66,
      boards = (signs || []).map((t, k) => (t.firstElementChild && plots[k] ? [...stage.where(signAt(k))] : null)),
      spare = !slim() && boards.every((at) => !at || legible(at));
    signs?.forEach((t, k) => {
      const b = t.firstElementChild,
        at = boards[k];
      t.toggleAttribute('data-out', spare || !at?.[2]);
      if (spare || !at?.[2]) return;
      const w = b.offsetWidth,
        h = b.offsetHeight;
      let x = at[0] - (slim() ? w / 2 + 4 : 0);
      for (const q of names)
        if (
          Math.abs(q.x - x) < (q.w + w) / 2 + 4 &&
          Math.abs(q.y - q.up - POINTER - q.h / 2 - at[1]) < (q.h + h) / 2 + 3
        )
          x = q.x - (q.w + w) / 2 - 6; // a hive that calls comes first: the zone's name steps aside
      t.style.transform = `translate(${Math.max(w / 2 + 6, x).toFixed(1)}px, ${at[1].toFixed(1)}px)`;
    });
  }
  return { plates, stack, place };
}
