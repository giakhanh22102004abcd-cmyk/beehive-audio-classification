// The keeper's two hands in leather gloves. One hand comes from hands.glb (model/hands.py); the other is the same one in the mirror.
// In its own space a right hand points its fingers along -y, its back looks along +x and its thumb is on the side of -z. What they hold, and where: holds.js.
import {
  Bone,
  Group,
  Matrix4,
  MeshStandardMaterial,
  Object3D,
  Quaternion,
  Skeleton,
  SkinnedMesh,
  Vector3,
  Vector4,
} from 'three';
import { ease, lerp, smooth } from '../kit.js';

const FINGERS = ['index-finger', 'middle-finger', 'ring-finger', 'pinky-finger'],
  JOINTS = ['metacarpal', 'phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal', 'tip'],
  THUMB = ['thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal'];

/**
 * How a hand is closed, as a row of 24 numbers: how far each finger is bent at its three joints, from the index finger to the little one (12); how the three
 * joints of the thumb turn about the hand's own axes (9); and the place in the hand where the thing is that it holds (3). Radians and metres.
 */
const grip = (...parts) => parts.flat();
const CLIP = [-0.52, 0.91, 0.6, 0.8, 0.07, -0.3, 0.09, 0.1, 0.11], // the thumb set against the fingers
  BESIDE = [0.12, -0.82, -0.04, -0.15, -0.04, -0.23, -0.25, -0.02, -0.23], // laid along the side of the hand
  TIPS = [-0.16, 1.14, 0.13, 0.09, 0.09, 0.3, 0.31, 0.13, -0.07], // its tip against that of the index finger
  ASIDE = [0.12, 0.11, -0.27, -0.93, -0.02, 0.52, 0.22, 0.2, -0.35], // out of the way, beside a finger that points
  OVER = [-0.04, 0.21, 0.34, 0.23, 0.12, -0.66, -0.48, 0.25, -0.35]; // over the edge of a board
export const GRIPS = {
  open: grip(
    [0.18, 0.3, 0.2, 0.16, 0.3, 0.2, 0.18, 0.32, 0.2, 0.22, 0.34, 0.2],
    [0, 0, 0, 0.1, 0, 0, 0, 0, 0],
    [0.01, -0.045, -0.02],
  ),
  // the end of a frame that hangs in the box, from above: the palm down, the thumb on the near side of the bar and the fingers on the far one
  pluck: grip([0.75, 0.6, 0.3, 0.72, 0.62, 0.3, 0.6, 0.75, 0.35, 0.55, 0.8, 0.4], CLIP, [-0.0378, -0.047, 0.003]),
  // the same end in the air: the hand beside it, the thumb still in front and the fingers behind
  lug: grip([0.6, 0.75, 0.35, 0.55, 0.75, 0.4, 0.32, 0.85, 0.5, 0.18, 0.3, 0.25], CLIP, [0.005, -0.047, -0.019]),
  // the side of the lid between two flat hands, so that it can turn over between them
  flat: grip([0.06, 0.1, 0.08, 0.06, 0.1, 0.08, 0.06, 0.1, 0.08, 0.06, 0.1, 0.08], BESIDE, [0.0145, -0.045, 0.002]),
  // the edge of a board: the fingers under it, the thumb on top
  board: grip([0.45, 0.5, 0.3, 0.45, 0.5, 0.3, 0.45, 0.55, 0.3, 0.45, 0.6, 0.3], OVER, [0.012, -0.045, -0.0315]),
  // the handle of the hive tool, in the fist
  tool: grip([1.15, 1.45, 0.75, 1.2, 1.5, 0.75, 1.2, 1.5, 0.75, 1.25, 1.45, 0.75], CLIP, [0.004, -0.028, 0.012]),
  // a thin lead, between the tips of thumb and index finger
  pinch: grip([0.75, 0.75, 0.45, 0.85, 0.85, 0.45, 0.95, 0.95, 0.5, 1, 1, 0.5], TIPS, [-0.044, -0.049, -0.013]),
  // one finger that presses
  press: grip([0.35, 0.25, 0.15, 1.05, 1.35, 0.7, 1.15, 1.45, 0.7, 1.2, 1.4, 0.7], ASIDE, [-0.024, -0.109, -0.008]),
  // the bellows of the smoker, from behind: the palm on the loose board, the fingers over its upper edge
  bellows: grip([0.1, 1.35, 0.8, 0.1, 1.35, 0.8, 0.1, 1.35, 0.8, 0.12, 1.3, 0.8], BESIDE, [0.014, -0.01, 0]),
};

const P = new Vector3(),
  X = new Vector3(),
  Y = new Vector3(),
  Z = new Vector3(),
  Q = new Quaternion(),
  Q2 = new Quaternion(),
  Q3 = new Quaternion(),
  M = new Matrix4(),
  BENDS = 1.15, // how far a wrist bends, in radians
  AXES = [new Vector3(1, 0, 0), new Vector3(0, 1, 0), new Vector3(0, 0, 1)];
/** Turned about the hand's own three axes, one after the other. */
const about = (v, i, q) => {
  q.identity();
  for (let n = 0; n < 3; n++) if (v[i + n]) q.multiply(Q2.setFromAxisAngle(AXES[n], v[i + n]));
  return q;
};
/** How a hand is turned: ``fingers`` the way they point, ``thumb`` the side it is on. The same for the left hand, which is a mirror. */
export const aim = (fingers, thumb, q = new Quaternion()) => {
  Y.copy(fingers).negate().normalize();
  X.crossVectors(fingers, thumb).normalize();
  Z.crossVectors(X, Y);
  return q.setFromRotationMatrix(M.makeBasis(X, Y, Z));
};

/** Leather that has seen a season, canvas on the arm. The shader draws all of it, no picture: the grain, the seam with its thread, the creases where a finger bends, wax and glue. */
function glove(skin) {
  // the file keeps its places as whole numbers; what makes metres of them is hidden in the joints
  const bone = skin.skeleton.bones[0],
    [scale, , , , , , , , , , , , ...from] = M.compose(bone.position, bone.quaternion, bone.scale).multiply(
      skin.skeleton.boneInverses[0],
    ).elements,
    real = new Vector4(from[0], from[1], from[2], scale),
    m = new MeshStandardMaterial({ vertexColors: true, roughness: 0.7, transparent: true });
  m.onBeforeCompile = (s) => {
    s.uniforms.uReal = { value: real };
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nuniform vec4 uReal;\nvarying vec3 vRest;\nvarying vec2 vSewn;')
      .replace(
        '#include <begin_vertex>',
        '#include <begin_vertex>\nvRest = position * uReal.w + uReal.xyz;\nvSewn = uv;',
      );
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
        varying vec3 vRest;
        varying vec2 vSewn; // above or below the seam, away from a bend: model/hands.py
        float h1(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
        float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
          return mix(mix(mix(h1(i), h1(i + vec3(1,0,0)), f.x), mix(h1(i + vec3(0,1,0)), h1(i + vec3(1,1,0)), f.x), f.y),
                     mix(mix(h1(i + vec3(0,0,1)), h1(i + vec3(1,0,1)), f.x), mix(h1(i + vec3(0,1,1)), h1(i + vec3(1,1,1)), f.x), f.y), f.z); }`,
      )
      .replace(
        '#include <color_fragment>',
        `#include <color_fragment>
        float cloth = smoothstep(0.041, 0.045, vRest.y), px = max(length(dFdx(vRest)), length(dFdy(vRest))), // of the glove, under one dot of the picture
          above = (vSewn.x - 0.5) * 0.04, bend = vSewn.y * 0.01, wild = n3(vRest * 1000.0), broad = n3(vRest * 120.0),
          near = (1.0 - cloth) * smoothstep(0.0004, 0.00015, px),
          groove = near * exp(-pow(above / 0.0004, 2.0));
        vec3 run = abs(dFdx(above) * dFdy(vRest) - dFdy(above) * dFdx(vRest)); // which way the seam goes here: along a finger, or around its end
        float thread = near * exp(-pow((abs(above) - 0.0014) / 0.0003, 2.0)) * smoothstep(0.14, 0.2, abs(fract((run.y > run.z ? vRest.y : vRest.z) * 400.0) - 0.5)),
          crease = (1.0 - cloth) * smoothstep(0.0006, 0.0002, px) * exp(-pow(bend / 0.0046, 2.0)) * smoothstep(0.35, 0.95, 0.5 + 0.5 * sin(bend * 2600.0 + 5.0 * wild));
        // the canvas gathers in rings behind the elastic and hangs in long slanting folds further up; dust stays in between
        vec3 arm = vRest - vec3(0.036, 0.0, 0.012);
        float ring = n3(vec3(arm.x * 38.0, arm.y * 150.0 + 2.2 * n3(arm * 45.0), arm.z * 38.0)), hang = n3(vec3(arm.x * 95.0 + arm.y * 40.0, arm.y * 20.0, arm.z * 95.0 - arm.y * 40.0)),
          fold = 1.0 - abs(2.0 * mix(ring, hang, smoothstep(0.075, 0.125, arm.y)) - 1.0);
        fold *= fold * smoothstep(0.052, 0.06, arm.y);
        diffuseColor.rgb *= mix(0.84 + 0.32 * broad, 0.8 + 0.2 * fold + 0.1 * n3(vRest * 60.0), cloth) * (1.0 - 0.5 * groove) * (1.0 - 0.34 * crease);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.17, 0.075, 0.02), (1.0 - cloth) * 0.45 * smoothstep(0.6, 0.85, n3(vRest * 330.0 + 9.0)) * smoothstep(0.45, 0.75, broad)); // glue of the bees
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.62, 0.52, 0.36), 0.85 * thread);
        diffuseColor.a = opacity * smoothstep(0.12, 0.95, vColor.a); // the sleeve is gone before it ends`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
        { float weave = 0.5 * (sin(vRest.y * 9000.0) + sin(atan(vRest.x - 0.036, vRest.z - 0.012) * 250.0));
          float grain = mix(n3(vRest * 2600.0) * 0.4 * smoothstep(0.00022, 0.0001, px) + wild * 0.6 * smoothstep(0.0006, 0.00025, px),
            weave * smoothstep(0.0003, 0.00014, px), cloth) - 2.6 * groove + 1.1 * thread - 1.7 * crease + 15.0 * cloth * fold;
          vec3 a = dFdx(vViewPosition), b = dFdy(vViewPosition), r1 = cross(b, normal), r2 = cross(normal, a); float det = dot(a, r1);
          vec3 g = sign(det) * (dFdx(grain) * r1 + dFdy(grain) * r2) * mix(0.00016, 0.00007 * smoothstep(0.05, 0.5, dot(normal, normalize(vViewPosition))), cloth); // no fold turns away from the eye at the rim
          normal = normalize(abs(det) * normal + g); }`,
      );
  };
  return m;
}

/** One hand from the file, on joints of its own. */
function build(model, side) {
  let skin = null;
  model.scene.traverse((o) => (skin ??= o.isSkinnedMesh ? o : null));
  const own = new Group(),
    palm = new Object3D(),
    joint = {},
    bones = skin.skeleton.bones.map((b) => {
      const c = new Bone();
      c.name = b.name;
      c.position.copy(b.position);
      c.quaternion.copy(b.quaternion);
      return (joint[b.name] = c);
    }),
    mesh = new SkinnedMesh(skin.geometry, glove(skin));
  palm.add(...bones);
  palm.updateMatrixWorld(true);
  // in the file every joint stands by itself; here each one carries those that come after it
  const chain = (names) => names.slice(1).forEach((n, i) => joint[names[i]].attach(joint[n]));
  for (const f of FINGERS) chain(JOINTS.map((j) => `${f}-${j}`));
  chain([...THUMB, 'thumb-tip']);
  for (const b of bones)
    b.userData = { rest: b.quaternion.clone(), carried: b.parent.getWorldQuaternion(new Quaternion()) }; // as the hand is held open
  mesh.add(palm);
  mesh.bind(new Skeleton(bones, skin.skeleton.boneInverses), skin.bindMatrix);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  own.add(mesh);
  own.scale.x = side === 'left' ? -1 : 1;
  own.visible = false;

  const turn = (b, v, i) => {
      const { rest, carried } = b.userData;
      b.quaternion
        .copy(carried)
        .invert()
        .multiply(about(v, i, Q))
        .multiply(carried)
        .multiply(rest);
    },
    bent = FINGERS.flatMap((f) => JOINTS.slice(1, 4).map((j) => joint[`${f}-${j}`]));
  /** ``g``: one of GRIPS, or something between two of them. */
  function close(g) {
    bent.forEach((b, i) => b.quaternion.copy(b.userData.rest).multiply(Q.setFromAxisAngle(AXES[0], -g[i])));
    THUMB.forEach((n, i) => turn(joint[n], g, 12 + 3 * i));
  }
  /** Turns the arm so that it comes from ``way``, as the hand sees it; a wrist gives only so far. */
  function arm(way) {
    Q.setFromUnitVectors(AXES[1], way);
    const far = 2 * Math.acos(Math.min(1, Q.w));
    if (far > BENDS) Q.slerpQuaternions(Q2.identity(), Q3.copy(Q), BENDS / far);
    const { rest, carried } = joint.wrist.userData;
    joint.wrist.quaternion.copy(carried).invert().multiply(Q).multiply(carried).multiply(rest);
  }
  return { own, mesh, close, arm };
}

const COMES = 0.34; // seconds for a hand to come and take hold, or to let go and leave

/** Both hands. */
export function mountHands(model) {
  const group = new Group(),
    now = new Array(24),
    hands = ['right', 'left'].map((side) => ({
      side,
      ...build(model, side),
      k: 0, // 0 away, 1 closed round what it holds
      what: null,
      o: { at: new Vector3(), q: new Quaternion(), arm: new Vector3(), from: null, to: null, mix: 0, k: 1 },
    }));
  group.add(...hands.map((h) => h.own));
  return {
    group,
    /** ``want``: { right, left }, each one of the functions of holds.js, or nothing. True once both hold what they should. */
    run(dt, want, still) {
      let there = true;
      for (const h of hands) {
        const next = want[h.side] || null;
        if (still) Object.assign(h, { what: next, k: next ? 1 : 0 });
        else if (h.what !== next) {
          h.k = Math.max(0, h.k - dt / COMES);
          if (h.k <= 0) h.what = next;
          there = false;
        } else if (next) {
          h.k = Math.min(1, h.k + dt / COMES);
          if (h.k < 1) there = false;
        }
        const { o } = h;
        o.k = 1;
        h.what?.(o);
        const k = h.what ? h.k * o.k : 0,
          e = ease(k);
        h.own.visible = k > 0.01;
        if (!h.own.visible) continue;
        const [a, b] = [GRIPS[o.from], GRIPS[o.to || o.from]];
        for (let i = 0; i < 24; i++) {
          const g = lerp(a[i], b[i], o.mix);
          now[i] = i < 21 ? lerp(GRIPS.open[i], g, e) : g;
        }
        const left = h.side === 'left';
        h.close(now);
        P.copy(o.arm).normalize().applyQuaternion(Q.copy(o.q).invert());
        if (left) P.x *= -1;
        h.arm(P);
        h.own.quaternion.copy(o.q);
        P.set(left ? -now[21] : now[21], now[22], now[23]);
        // it comes from the keeper's side, and goes back there
        h.own.position.copy(o.at).sub(P.applyQuaternion(o.q));
        h.own.position.add(P.set(0, 0.075 * (1 - e), 0).applyQuaternion(o.q));
        h.mesh.material.opacity = smooth(0, 0.7, k);
      }
      return there;
    },
  };
}
