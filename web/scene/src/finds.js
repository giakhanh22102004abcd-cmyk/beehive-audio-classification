// What a keeper may find, close enough to be known by: the small pictures beside the words of web/static/acts.js. Only still pictures are made of
// this (stills.py), so it stays out of the file that the page loads.
import { Vector3 } from 'three';
import { mountHive } from './hive/hive.js';

/** view and comb: those of the live scene, whose hands and light are used; w: how wide the picture is, in metres; right, up: how far it is moved. */
const FINDS = {
  queen: { view: 'queen', comb: 'ok', w: 0.028, up: 0.0015 },
  eggs: { view: 'eggs', comb: 'ok', w: 0.017 },
  none: { view: 'eggs', comb: 'lost', w: 0.023 },
  cells: { view: 'cells', comb: 'lost', w: 0.07, up: 0.008 },
  laying: { view: 'eggs', comb: 'laying', w: 0.023 },
  brood: { view: 'caps', comb: 'sick', w: 0.03, right: 0.001, up: -0.002 },
  mite: { view: 'queen', comb: 'mite', w: 0.026, right: -0.018, up: 0.018 },
  dead: { view: 'porch', comb: 'dead', w: 0.052, right: -0.019, up: -0.085 },
  empty: { view: 'open', comb: 'empty', w: 0.6 },
};

export function mountFind(host, { find, high = 0.625, ...options }) {
  const { view, comb, w, right = 0, up = 0, turn = 0, el = 0, ...rest } = { ...FINDS[find], ...options };
  return mountHive(host, {
    near: true,
    view,
    comb,
    queen: comb === 'ok' || comb === 'mite',
    state: 'off',
    closer(views) {
      const page = views[view]; // as the page shows it; from there the camera goes in
      views[view] = () => {
        const v = page(),
          az = v.az + turn;
        return {
          ...v,
          ...rest,
          az,
          el: v.el + el,
          w,
          h: w * high,
          at: v.at.clone().add(new Vector3(Math.cos(az) * right, up, -Math.sin(az) * right)),
        };
      };
    },
  });
}
