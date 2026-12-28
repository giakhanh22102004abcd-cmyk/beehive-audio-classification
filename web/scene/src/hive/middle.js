// The middle frame, the one that comes out of the box: its comb, the microphone in it, and how it is held.
import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Quaternion, Vector3 } from 'three';
import { combCells } from './comb.js';
import { ease, piece, smooth } from '../kit.js';
import { TILT, turning } from './opening.js';
import { brand } from './print.js';
import { coarse } from '../stage.js';

const A = new Vector3(),
  B = new Vector3(),
  C = new Vector3(),
  UP = new Vector3(0, 1, 0),
  Q1 = new Quaternion(),
  Q2 = new Quaternion(),
  QUARTER = Math.PI / 2;
export const OUT = { turn: -0.98, side: 0.03, up: 0.285, back: 0.035, high: 0.165 }; // how the middle frame hangs above the open box, and how much higher it is turned round

/** ``slotX``: where it hangs in the box; ``comb``: one of COMBS, comb.js; ``closeUp``: it is looked at from near all the time. */
export function middleFrame({ kit, mat, slotX, comb, closeUp }) {
  const z = kit.size,
    mid = new Group(),
    part = (n) => piece(kit, mat, n),
    cage = new Group().add(part('recorder'), part('recorder_cloth'), ...brand(z.rec, z.recZ)); // the microphone in its wire cage
  mid.add(part('frame'), cage);
  // from afar the middle comb is a picture with a window cut for the recorder; close by it is some three thousand cells a side
  const flat = new MeshStandardMaterial({ map: kit.comb, normalMap: kit.combN, roughness: 0.58, vertexColors: true }),
    cut = [z.rec[1] + 0.0022, z.recZ - z.rec[2] - 0.0022].map((x) => x.toFixed(5));
  flat.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOwn;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOwn = position;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOwn;')
      .replace(
        '#include <map_fragment>',
        `if (abs(vOwn.z) < ${cut[0]} && vOwn.y > ${cut[1]}) discard;\n#include <map_fragment>`,
      );
  };
  const sheet = new Mesh(kit.parts.comb[0].geometry, flat);
  // the wax foundation in the middle of the comb: no daylight along the frame or round the microphone, but through its two cloths one sees
  const core = new Group(),
    wax = new MeshStandardMaterial({ color: '#4a2f16', roughness: 0.85 }),
    [reach, foot] = [z.combL / 2 + 0.003, z.combZ - z.combH / 2 - 0.0015],
    [side, under] = [z.rec[1] - 0.002, z.recZ - z.rec[2] + 0.002];
  for (const [u0, u1, v0, v1] of [
    [-reach, reach, foot, under],
    [-reach, -side, under, foot + z.combH + 0.003],
    [side, reach, under, foot + z.combH + 0.003],
  ]) {
    const m = new Mesh(new BoxGeometry(0.001, v1 - v0, u1 - u0), wax);
    m.position.set(0, (v0 + v1) / 2, (u0 + u1) / 2);
    m.receiveShadow = true;
    core.add(m);
  }
  sheet.receiveShadow = true;
  mid.add(sheet, core);
  const combs = {};
  let combNow = null,
    cells = []; // the cells of the comb as it looks now, one group a side
  function wear(kind) {
    if (combNow === kind) return;
    const cut_ = (look) => combCells(kit, look, coarse());
    combs[kind] ??= kind === 'mite' || kind === 'dead' ? (combs.ok ??= cut_('ok')) : cut_(kind);
    for (const c of combs[kind]) if (!c.parent) mid.add(c);
    for (const list of Object.values(combs)) for (const c of list) c.visible = list === combs[kind];
    combNow = kind;
    cells = combs[kind];
  }
  wear(comb);

  // whoever holds it stands where its face looks, with the top bar between two hands that go along when it leans or is raised at one end
  const grip = { face: new Vector3(1, 0, 0), up: new Vector3(0, 1, 0) };
  function hold({ up, show, tilt = 0, flip = 0 }) {
    // it leans back towards the sun about its own middle; and to see its other side the top bar is set upright, the frame turned round it like a page and laid
    // level again: so it ends with the top bar below, and both hands are where they were
    const [a, b, c] = turning(flip),
      own = -z.combZ, // from the middle of the comb up to the top bar
      lean = (a - c) * QUARTER;
    Q1.setFromAxisAngle(UP, OUT.turn * show);
    A.set(1, 0, 0).applyQuaternion(Q1); // where the face looks
    B.crossVectors(A, UP);
    grip.face.copy(A);
    grip.up.copy(UP);
    if (flip) {
      Q1.premultiply(Q2.setFromAxisAngle(A, a * QUARTER));
      Q1.premultiply(Q2.setFromAxisAngle(UP, b * Math.PI));
      Q1.premultiply(Q2.setFromAxisAngle(A, -c * QUARTER));
      grip.up.applyAxisAngle(A, lean);
    }
    mid.position.set(
      slotX + OUT.side * show,
      z.hang + z.combZ + OUT.up * up + own * (1 - a - c) + OUT.high * (a - c),
      OUT.back * show,
    );
    if (tilt) {
      Q2.setFromAxisAngle(B, TILT * tilt);
      Q1.premultiply(Q2);
      grip.face.applyQuaternion(Q2);
      grip.up.applyQuaternion(Q2);
      mid.position.y -= own;
      mid.position.add(C.set(0, own, 0).applyQuaternion(Q2));
    }
    mid.quaternion.copy(Q1);
    mid.updateMatrixWorld(true);
  }
  const out = (open) => {
    const b = ease(smooth(0.18, 1, open));
    hold({ up: b, show: b });
    return b;
  };
  /** A place on the middle frame, as it is held at that view, and which way its face looks there. */
  const inHand = (pose, x, y, u) => {
      hold(pose);
      return mid.localToWorld(new Vector3(x, y, u));
    },
    facing = (pose) => {
      hold(pose);
      const n = new Vector3(1, 0, 0).applyQuaternion(mid.quaternion);
      return [Math.atan2(n.x, n.z), Math.asin(n.y)];
    };
  /** ``at``: what the camera looks at on the comb, and how wide; ``size``: of the picture. */
  function sharpen(at, moving, [W, H]) {
    const [u, v, w] = at || [0, 0, 0];
    if (!w && moving) return; // until the camera has left, what is near stays drawn in full
    const wide = Math.max(w, (w * 0.68 * W) / Math.max(H, 1)),
      r = w ? 0.62 * Math.hypot(wide, (wide * H) / Math.max(W, 1)) + 0.006 : 0;
    for (const g of cells) g.userData.focus(u, v, Math.round(r * 500) / 500);
  }

  let close = null;
  /** ``eye``: where the camera is, as the frame sees it; ``pitch``: how wide one cell is on the picture. Near by the cells are drawn, from afar the picture will do. */
  function near(eye, pitch) {
    const was = close;
    close = closeUp || (close ? pitch > 5.2 : pitch > 6);
    if (close !== was) {
      sheet.visible = !close;
      for (const g of cells) g.visible = close;
    }
    if (close) {
      cells[0].visible = eye.x > -0.01;
      cells[1].visible = eye.x < 0.01;
    }
  }
  return {
    mid,
    cage,
    hold,
    grip,
    out,
    inHand,
    facing,
    wear,
    sharpen,
    near,
    /** What the comb looks like now. */
    get look() {
      return combNow;
    },
  };
}
