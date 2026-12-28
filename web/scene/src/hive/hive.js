// One hive, close: a ten-frame Langstroth deep that opens, with the microphone in its middle comb, the queen and her court.
import {
  Color,
  Group,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  PlaneGeometry,
  PointLight,
  Sprite,
  SpriteMaterial,
  Vector3,
} from 'three';
import { colony, crowdOn, fallenBefore } from './colony.js';
import { CAPS, COMBS, NEST, QUEENLESS, ROYAL } from './comb.js';
import { hiveViews } from './views.js';
import {
  GLOW,
  LAMP,
  beeMaterials,
  clamp,
  ease,
  glowPicture,
  hiveMaterials,
  loadBees,
  loadHands,
  loadKit,
  newHole,
  piece,
  seeded,
  smooth,
} from '../kit.js';
import { mountHands } from './hands.js';
import { lead, rings } from './lead.js';
import { middleFrame } from './middle.js';
import { MOVES, mountOpening } from './opening.js';
import { porch } from './porch.js';
import { nameplate } from './print.js';
import { openStage, pool } from '../stage.js';

const M = new Matrix4(),
  A = new Vector3();
export { COMBS, MOVES };

export async function mountHive(
  host,
  {
    base = 'hive/',
    tag = '',
    view = 'open',
    state = 'ok',
    name = '',
    queen: hasQueen = true,
    comb = 'ok',
    near: closeUp = false,
    safe,
    marks = {},
    pointer,
    closer, // for the still pictures: changes a view before the scene is put up (finds.js)
  } = {},
) {
  const kit = await loadKit(base, tag),
    z = kit.size,
    rnd = seeded(11),
    hole = newHole(),
    mat = hiveMaterials(kit, hole),
    bee = beeMaterials(kit),
    part = (n, s) => piece(kit, mat, n, s);
  hole.uTop.value = z.topZ;
  hole.uHalf.value.set(z.W / 2 - 0.018, z.H / 2 + 0.0005, z.L / 2 - 0.018);
  const board = z.boxZ - 0.019 + 0.0002,
    slotX = 0.5 * z.gap,
    face = z.combT / 2 + 0.0004, // the surface of a comb, from its middle
    REST = { u: 0.058, v: z.combZ - 0.018 }; // where the queen likes to be

  // ---- the parts: what stands still, what lifts off, nine frames in the box and the one that comes out
  const hive = new Group(),
    cover = new Group(),
    inner = part('inner_cover'),
    inBox = new Group(),
    middle = middleFrame({ kit, mat, slotX, comb, closeUp }),
    { mid } = middle;
  cover.add(part('lid'), part('tin'));
  hive.add(
    part('stand'),
    part('floor'),
    part('box'),
    part('side_box'),
    part('side_lamp', false),
    cover,
    inner,
    inBox,
    mid,
  );
  const plate = nameplate(z.W, z.L);
  plate.write(name);
  hive.add(...plate.parts);
  // in the inspection the second frame from the keeper's side leaves the box first, so it stands apart from the others
  const FIRST = 8,
    slots = [0, 1, 2, 3, 4, 6, 7, 8, 9].filter((i) => !closeUp || i !== FIRST),
    rows = [];
  for (const name of ['frame', 'comb'])
    for (const p of kit.parts[name]) {
      const m = new InstancedMesh(p.geometry, mat[p.material], slots.length);
      m.castShadow = name === 'frame';
      m.receiveShadow = true;
      inBox.add(m);
      rows.push(m);
      slots.forEach((i, k) => m.setColorAt(k, new Color().setScalar(0.92 + 0.06 * (i % 3))));
    }
  const slide = (i, b) => (i === 7 ? 0.03 * b : i === 6 ? 0.018 * b : 0); // the neighbours move over, so that nothing is rubbed when the middle frame comes up
  let slid = -1;
  function push(b) {
    if (Math.abs(b - slid) < 1e-4) return;
    slid = b;
    for (const m of rows) {
      slots.forEach((i, k) =>
        m.setMatrixAt(k, M.makeRotationY(i % 2 ? Math.PI : 0).setPosition((i - 4.5) * z.gap + slide(i, b), z.hang, 0)),
      );
      m.instanceMatrix.needsUpdate = true;
    }
  }
  push(0);
  const first = new Group();
  if (closeUp) {
    first.add(part('frame'), part('comb'));
    hive.add(first);
  }
  // ---- behind the entrance it is dark, as in every hive: the light of this scene knows nothing of the walls round the frames
  const dark = new Mesh(
    new PlaneGeometry(0.1504, 0.0098),
    new MeshBasicMaterial({ color: '#0b0603', toneMapped: false }),
  );
  dark.position.set(0, board + 0.0049, z.L / 2 - 0.0215);
  hive.add(dark);

  // ---- the lamp on the outside wall glows; in the comb there is none, it is dark in there
  const halo = new SpriteMaterial({ map: glowPicture(), color: LAMP[state], opacity: 0.95, ...GLOW }),
    far = new Sprite(halo),
    shine = new PointLight(LAMP[state], 0.02, 0.6, 2);
  const lampAt = kit.parts.side_lamp[0].geometry.boundingSphere.center.clone();
  far.scale.setScalar(0.075);
  far.position.copy(lampAt).x += 0.008;
  shine.position.copy(lampAt).x += 0.05;
  hive.add(far, shine);

  const { views, LOOK } = hiveViews({ z, middle, slotX, closeUp, face, REST });
  closer?.(views);
  let opening = null, // the movements, once the scene is up
    handsHere = null, // and the hands that do them
    fallen = [], // dead bees before the door
    beesOnFirst = []; // and those on the frame that is taken out first
  const stage = openStage(host, { views, view, safe, pointer, update, lasts: (v) => opening?.lasts(v) || 0 }),
    { touch, still, camera } = stage,
    eye = new Vector3(); // where the camera is, as the middle frame sees it
  stage.scene.add(hive, pool(1.9, [1, 0.91, 0.8], 0.16));
  middle.hold({ up: 0, show: 0 });
  const bees = colony({ kit, bee, middle, hasQueen, closeUp, touch, face, REST, rnd }),
    outside = porch({ kit, bee, hive, slots, aside: (i) => slide(i, slid), board, touch, rnd }),
    cord = lead({ hive, mid, z, lampAt, inHands: closeUp }),
    sound = rings(mid, face + 0.0085, z.recZ),
    /** So many steps of a twentieth of a second at once. */
    live = (steps) => {
      for (let i = 0; i < steps; i++) bees.step(0.05);
    };

  const lampNow = new Color(LAMP[state]),
    lampGoal = lampNow.clone(),
    anchors = {
      recorder: [mid, new Vector3(z.rec[0], z.recZ - 0.006, 0)], // the head of the microphone, behind the cloth
      queen: [mid, null],
      lamp: [hive, new Vector3(lampAt.x - 0.006, lampAt.y + 0.031, lampAt.z - 0.04)],
      door: [hive, new Vector3(0.05, z.boxZ - 0.012, z.L / 2 + 0.004)],
      frame: [mid, new Vector3(face, z.combZ - 0.075, 0.17)],
      eggs: [mid, new Vector3(face, z.combZ + NEST.v, NEST.u)],
      cells: [mid, new Vector3(face + 0.008, z.combZ + ROYAL[0][1] - 0.012, ROYAL[0][0])],
      caps: [mid, new Vector3(face, z.combZ + CAPS.v, CAPS.u)],
      lid: [cover, new Vector3(0.12, z.topZ + 0.03, z.L / 2 + 0.02)],
      // ---- where the hands and the tools go while a hive is opened
      entrance: [hive, new Vector3(0.03, z.boxZ + 0.004, z.L / 2 + 0.03)],
      corner: [hive, new Vector3(z.W / 2 - 0.004, z.topZ + 0.012, z.L / 2 - 0.05)],
      cover: [cover, new Vector3(0.16, z.topZ - 0.03, 0.2)],
      second: [first, new Vector3(0, 0.002, 0.232)],
      left: [mid, new Vector3(0, -0.004, 0.234)],
      right: [mid, new Vector3(0, -0.004, -0.234)],
      nest: [mid, new Vector3(face, z.combZ + NEST.v, NEST.u)],
      topbar: [mid, new Vector3(0, 0.004, -0.09)],
      bars: [hive, new Vector3(0.0, z.hang + 0.004, 0.05)],
      smoker: [hive, new Vector3(0.5, 0.29, 0.34)],
      bar: [hive, new Vector3(0.3, 0.01, 0.52)],
      brush: [hive, new Vector3(0.64, 0.03, 0.19)],
      hat: [hive, new Vector3(0.64, 0.31, -0.06)],
    };
  function update(dt, now, cam) {
    let open = cam.open; // on the front page the lid, the inner cover and one frame hang above the box, to show what is inside
    if (opening) {
      opening.run(dt, now, still);
      open = opening.cur.inner;
      cord(ease(opening.cur.up));
    } else {
      const a = ease(smooth(0, 0.62, open));
      cover.position.set(-0.06 * a, 0.415 * a, -0.14 * a);
      cover.rotation.set(-0.3 * a, 0, 0.05 * a);
      inner.position.set(0, 0.335 * a, -0.05 * a);
      inner.rotation.x = -0.1 * a;
      middle.out(open);
      cord(open);
    }
    inBox.visible = open > 0.01;
    for (const g of [cover, inner])
      for (const m of g.isGroup ? g.children.flatMap((c) => (c.isGroup ? c.children : [c])) : [g])
        m.castShadow = cam.h > 0.35;
    const runs = stage?.playing !== false && !still;
    if (runs) bees.step(dt);
    outside.draw(runs ? dt : 0, open, stage.cam.h < 0.4, middle.look === 'empty');
    middle.sharpen(LOOK[stage.view], stage.moving, stage.size);
    // px: how long a bee is on the canvas at that distance
    const px = (d) => (0.0125 * stage.size[1]) / (2 * d * Math.tan((camera.fov * Math.PI) / 360));
    mid.worldToLocal(eye.copy(camera.position));
    bees.draw(eye, px, stage.lean);
    middle.near(eye, px(Math.max(0.02, eye.length())) * 0.43);
    sound.run(dt);
    lampNow.lerp(lampGoal, still ? 1 : 1 - Math.exp(-dt * 5));
    mat.lamp.emissive.copy(lampNow);
    halo.color.copy(lampNow);
    shine.color.copy(lampNow);
    const p = still ? 1 : 1 + 0.16 * Math.sin(now / 420);
    mat.lamp.emissiveIntensity = p;
    halo.opacity = 0.72 * p;
    shine.intensity = 0.007 * p;
  }
  stage.on('frame', () => {
    for (const [k, el] of Object.entries(marks)) {
      const [own, p] = anchors[k],
        q = own.localToWorld(p ? A.copy(p) : A.set(face, bees.queen.v, bees.queen.u)),
        [x, y, front] = stage.where(q);
      el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      const room = (el.lastElementChild?.offsetWidth || 90) + 50,
        want = el.dataset.want, // the page may ask for a side, so that no label covers another
        left = want === 'left' || k === 'recorder' ? x > room - 18 : x + room > stage.size[0] && x > stage.size[0] / 2,
        side =
          want === 'under' || want === 'top'
            ? want
            : k === 'queen' && !closeUp && y > 130
              ? 'top'
              : left
                ? 'left'
                : 'right';
      if (el.dataset.side !== side) el.dataset.side = side;
      el.toggleAttribute(
        'data-out',
        stage.moving || !front || x < 0 || y < 0 || x > stage.size[0] || y > stage.size[1],
      );
    }
  });
  live(90);
  if (closeUp) {
    const r = seeded(5);
    beesOnFirst = crowdOn({ kit, bee, frame: first, touch, face, r });
    fallen = fallenBefore({ kit, bee, hive, board, r });
    for (const m of fallen) m.visible = middle.look === 'dead';
    for (const m of beesOnFirst) m.visible = middle.look !== 'empty';
    opening = mountOpening({
      kit,
      slotX,
      firstX: (FIRST - 4.5) * z.gap,
      sunFrom: stage.sun,
      nest: NEST,
      parts: { cover, inner, first, slide: push },
      middle,
      cord,
      neighbour: () => A.set((7 - 4.5) * z.gap + slide(7, slid), z.hang, 0),
    });
    hive.add(...opening.things);
    handsHere = loadHands(base, tag)
      .then((model) => {
        const two = mountHands(model);
        hive.add(two.group);
        opening.bring(two);
        stage.wake();
      })
      .catch(() => {}); // without them the parts move by themselves, as they did before
    stage.on('view', (v, quick) => opening.go(v, quick, still));
    opening.go(view, true, still);
  }
  loadBees(base, tag).then((p) => {
    bees.bring(p);
    outside.bring(p);
    stage.wake();
    stage.loaded();
  });
  stage.resize();
  stage.wake();
  return Object.assign(stage, {
    lamp(k) {
      lampGoal.set(LAMP[k] || LAMP.none);
      stage.wake();
    },
    mood(x) {
      bees.mood(clamp(x, 0, 1), still);
      if (still) live(60);
      stage.wake();
    },
    queen(here) {
      bees.queen.want = here;
      if (still) {
        bees.queen.here = here ? 1 : 0;
        live(120);
      }
      stage.wake();
    },
    /** One of COMBS: what the opened comb looks like. */
    comb(k) {
      middle.wear(k);
      for (const m of fallen) m.visible = k === 'dead';
      for (const m of beesOnFirst) m.visible = k !== 'empty';
      bees.clearOut();
      bees.queen.want = !QUEENLESS.includes(k);
      if (k === 'empty') bees.queen.here = 0;
      bees.mood(k === 'lost' ? 1 : k === 'laying' ? 0.6 : 0.15, still);
      if (still) {
        bees.queen.here = bees.queen.want ? 1 : 0;
        live(60);
      }
      stage.wake();
    },
    /** What is painted on the hive. */
    name(text) {
      plate.write(text);
      stage.wake();
    },
    /** The movement on show, once more from its start. */
    again() {
      opening?.again();
      stage.wake();
    },
    /** What is moving now: a part, a tool at work, or nothing. */
    doing: () => opening?.doing || '',
    /** Whose hand is at it: 'left', 'right', both or none. */
    hands: () => opening?.hands || [],
    /** The sound the page is playing now: how loud (0 to 1), and whether it is the marked place. */
    hear(level, hot = false, lamp = 'ok') {
      sound.hear(level, hot, lamp);
      stage.wake();
    },
    ready: Promise.all([loadBees(base, tag), handsHere]),
  });
}
