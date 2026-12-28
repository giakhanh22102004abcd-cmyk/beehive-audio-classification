// Where the camera stands before one hive: at its comb, its door, its microphone, and at each of the eight movements of opening it.
import { Vector3 } from 'three';
import { CAPS, NEST, ROYAL } from './comb.js';
import { OUT } from './middle.js';
import { poseOf } from './opening.js';

const B = new Vector3();

/** ``middle``: middle.js; ``face``: how far the comb's surface is from the middle of the frame; ``REST``: where the queen sits. */
export function hiveViews({ z, middle, slotX, closeUp, face, REST }) {
  const { inHand, facing } = middle,
    yaw = Math.PI / 2 + OUT.turn, // the middle comb looks along it once it is out
    atComb = (x, y, u) => inHand({ up: 1, show: 1 }, x, y, u);
  const spot = (u, v, w, h, turn = 0, el = 0.12, pose = { up: 1, show: 1 }) => {
    const [az, high] = facing(pose);
    return {
      at: inHand(pose, face, z.combZ + v, u),
      az: az + turn,
      el: high + el,
      fov: 24,
      w,
      h,
      light: Math.max(0.075, w * 0.75),
      open: 1,
    };
  };
  const views = {
    comb: () => spot(0, 0.012, 0.47, 0.262, 0.1, 0.1),
    eggs: () =>
      closeUp
        ? spot(NEST.u + 0.004, NEST.v, 0.054, 0.036, 0.03, 0.02, poseOf('eggs'))
        : spot(NEST.u, NEST.v, 0.062, 0.041, 0.1, 0.16),
    cells: () => spot(ROYAL[0][0] - 0.004, ROYAL[0][1] - 0.02, 0.098, 0.066, -0.42, 0.1),
    caps: () => spot(CAPS.u, CAPS.v + 0.004, 0.078, 0.052, 0.22, 0.2),
    closed: () => ({
      at: B.set(0, z.boxZ + 0.052, 0.015).clone(),
      az: 0.7,
      el: 0.27,
      fov: 24,
      w: 0.88,
      h: 0.8,
      light: 0.62,
      open: 0,
    }),
    open: () => ({
      at: B.set(-0.005, 0.432, 0).clone(),
      az: 0.665,
      el: 0.27,
      fov: 27,
      w: 0.84,
      h: 1.15,
      light: 0.7,
      open: 1,
    }),
    recorder: () => ({
      at: atComb(face, z.recZ - 0.012, -0.004),
      az: yaw + 0.3,
      el: 0.16,
      fov: 24,
      w: 0.215,
      h: 0.15,
      light: 0.15,
      open: 1,
    }),
    queen: () => ({
      at: atComb(face, REST.v, REST.u),
      az: yaw - 0.12,
      el: 0.24,
      fov: 24,
      w: 0.088,
      h: 0.06,
      light: 0.075,
      open: 1,
    }),
    door: () => ({
      at: B.set(0.01, z.boxZ + 0.012, z.L / 2).clone(),
      az: 0.46,
      el: 0.2,
      fov: 25,
      w: 0.5,
      h: 0.3,
      light: 0.36,
      open: 0,
    }),
    // ---- the eight movements of opening.js
    ready: () => ({ at: B.set(0.25, 0.2, 0.04).clone(), az: 0.72, el: 0.3, fov: 24, w: 1.34, h: 0.8, light: 0.95 }),
    smoke: () => ({ at: B.set(0.12, 0.23, 0.36).clone(), az: 0.4, el: 0.24, fov: 24, w: 0.86, h: 0.56, light: 0.62 }),
    lid: () => ({ at: B.set(0.02, 0.33, -0.27).clone(), az: 1.05, el: 0.4, fov: 26, w: 1.36, h: 0.94, light: 1.05 }),
    first: () => ({ at: B.set(0.11, 0.42, 0.02).clone(), az: 0.98, el: 0.4, fov: 25, w: 0.9, h: 0.96, light: 0.75 }),
    lift: () => ({ at: B.set(0.02, 0.56, 0).clone(), az: 0.95, el: 0.27, fov: 25, w: 0.8, h: 0.66, light: 0.62 }),
    sun: () => ({
      at: inHand(poseOf('sun'), 0, z.combZ, 0.02),
      az: yaw + 0.62,
      el: 0.34,
      fov: 24,
      w: 0.62,
      h: 0.46,
      light: 0.42,
    }),
    flip: () => ({
      at: B.set(slotX + 0.03, z.hang + OUT.up + 0.005, 0.03).clone(),
      az: yaw + 0.16,
      el: 0.27,
      fov: 24,
      w: 0.68,
      h: 0.84,
      light: 0.5,
    }),
    back: () => ({ at: B.set(0.03, 0.42, -0.04).clone(), az: 0.9, el: 0.38, fov: 26, w: 1.0, h: 0.95, light: 0.9 }),
    // ---- and three of the day the microphone is put in
    put: () => ({ at: B.set(0.02, 0.56, 0).clone(), az: 0.95, el: 0.27, fov: 25, w: 0.8, h: 0.66, light: 0.62 }),
    notch: () => ({
      at: B.set(z.W / 2 - 0.03, z.topZ - 0.012, -0.1).clone(),
      az: 0.98,
      el: 0.52,
      fov: 24,
      w: 0.34,
      h: 0.25,
      light: 0.4,
    }),
    box: () => ({
      at: B.set(z.W / 2, 0.345, -0.085).clone(),
      az: 1.08,
      el: 0.16,
      fov: 24,
      w: 0.44,
      h: 0.32,
      light: 0.5,
    }),
    porch: () => ({ at: B.set(0.03, 0.09, 0.4).clone(), az: 0.5, el: 0.5, fov: 24, w: 0.5, h: 0.34, light: 0.36 }),
  };

  // where a close view looks on the comb, and how wide: there the cells are drawn in full
  const LOOK = {
    eggs: [NEST.u, NEST.v, 0.054],
    cells: [ROYAL[0][0], ROYAL[0][1] - 0.02, 0.098],
    caps: [CAPS.u, CAPS.v, 0.078],
    recorder: [-0.004, z.recZ - 0.012 - z.combZ, 0.215],
    queen: [REST.u, REST.v - z.combZ, 0.088],
  };
  return { views, LOOK };
}
