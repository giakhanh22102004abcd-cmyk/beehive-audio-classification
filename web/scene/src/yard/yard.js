// A yard of hives by day, each with its own recorder and lamp. The page says how many there are, which zone each
// stands in, and what every lamp shows. A hive that wants a visit is ringed on the grass, and so is its zone.
import { Fog, Group, Vector3 } from 'three';
import { border } from './bushes.js';
import { boards } from './boards.js';
import { doorBees } from './doors.js';
import { hiveRows } from './hives.js';
import { LAMP, beeMaterials, hiveMaterials, loadKit, seeded } from '../kit.js';
import { layout } from './layout.js';
import { MANY, meadow } from './meadow.js';
import { nameplates } from './names.js';
import { openStage } from '../stage.js';
import { yardViews } from './views.js';
import { walkway } from './walk.js';

const P = new Vector3();

export async function mountYard(
  host,
  {
    base = 'hive/',
    tag = '',
    hives = [], // { state, zone }: ``zone`` is a place in ``zones``
    zones = [],
    safe,
    pointer,
    onPick,
    max = 80,
    el = 0.44,
    az = 0.42,
    fov = 26,
    spread = [1.05, 1.5],
    across = 0, // hives in a row; 0: as many as suit the shape of the picture
    bees = 5,
    tags = null, // one label a hive
    signs = null, // one label a zone: over its board, or to the left of it where the picture is narrow
    paper = '#8f9f68',
    things = [], // what else stands in the grass: { object, x, z, r }, ``r`` metres round it kept free of grass and in the picture
  } = {},
) {
  const kit = await loadKit(base, tag),
    touchy = matchMedia('(pointer: coarse)').matches,
    mat = hiveMaterials(kit),
    rnd = seeded(21),
    bee = beeMaterials(kit),
    group = new Group();
  for (const k of ['wood', 'ply', 'end']) mat[k].color.multiplyScalar(1.45); // in the open the pine is lighter than in a dark room
  mat.tin.color.set('#dfe5e8');
  mat.tin.roughness = 0.56;
  const yard = layout({ host, max, zones, spread, across, az, el, signs, things, rnd }),
    rows = hiveRows({ kit, mat, yard, max }),
    land = meadow(touchy);
  group.add(rows.group, land.ground);
  for (const o of things) {
    o.object.position.set(o.x, 0, o.z);
    group.add(o.object);
  }
  const painted = boards(mat.wood, az),
    green = border(rows.shade, touchy),
    doors = doorBees({ kit, bee, yard, max, bees, rnd });
  for (const m of green.parts) m.frustumCulled = false;
  group.add(painted.posts, ...green.parts);
  doors.swarm.addTo(group);
  const names = nameplates({ host, yard, tags, signs, fov }),
    go = { one: 0, zone: 0 }, // the hive the camera goes to in the view "one", and the zone in the view "zone"
    walk = walkway(yard, spread, group);
  const stage = openStage(host, {
    views: yardViews({ host, yard, names, go, safe, az, el, fov }),
    view: 'all',
    safe,
    pointer,
    update,
    sway: 0.03,
    tiltRange: [-0.2, 0.45],
    turnRange: 1.1,
    exposure: 1.3,
    sky: true,
    shadow: zones.length ? 4096 : 2048,
  });
  stage.scene.add(group);
  stage.scene.fog = new Fog(paper, 5, 40);
  stage.key.color.set('#fff0d6'); // the sun of a clear morning
  stage.key.intensity = 4.7;
  stage.scene.environmentIntensity = 0.72;
  group.add(land.blades);

  let shape = '',
    wording = ''; // what the names over the hives say
  function set(next, zonesNow = yard.names) {
    const { spots, plots } = yard;
    yard.list = next.slice(0, max);
    yard.names = zonesNow.slice(0, MANY);
    const { list } = yard,
      was = shape,
      said = wording;
    shape = `${list.length}|${yard.names.join('|')}|${list.map((h) => h.zone ?? 0).join('')}`;
    wording = (tags || []).map((t) => t.textContent).join('|');
    const many = shape !== was;
    if (many) {
      yard.arrange();
      land.plant(yard.reach); // the trees first: the grass under them stands in their shade
      land.sow(yard, things);
      painted.raise(yard);
      green.round(yard);
      land.mark(yard);
      stage.scene.fog.near = yard.reach * 5;
      stage.scene.fog.far = yard.reach * 22;
    }
    spots.forEach((s, i) => {
      s.want = i < list.length ? 1 : 0;
      const k = list[i]?.state || 'none';
      s.goal.set(LAMP[k]);
      s.dim = k === 'none' ? 0.18 : k === 'ok' ? 0.55 : 1;
    });
    plots.forEach((_, k) => {
      // a zone wears the colour of its worst lamp
      const here = list.filter((h) => (h.zone ?? 0) === k).map((h) => h.state),
        worst = here.includes('alarm') ? 'alarm' : here.includes('watch') ? 'watch' : null;
      land.edge(k, worst ? LAMP[worst] : '#f3efdf', worst === 'alarm' ? 1 : worst ? 0.5 : 0);
    });
    if (stage.still) rows.settle();
    if (many && walk.on) walk.draw();
    if (many || (wording !== said && stage.view === 'all')) stage.go('all'); // other names need other room
    stage.wake();
  }
  function update(dt, now) {
    const still = !!stage?.still,
      seconds = still ? 0 : now / 1000;
    rows.update(dt, now, still, stage?.view === 'one' ? go.one : -1);
    if (!still) walk.run(dt);
    land.sway(seconds);
    green.sway(seconds);
    doors.update(dt, still);
  }
  stage.on('frame', () => names.place(stage));
  const surface = pointer || host;
  let start = null;
  surface.addEventListener('pointerdown', (e) => {
    start = [e.clientX, e.clientY];
  });
  surface.addEventListener('pointerup', (e) => {
    if (
      !start ||
      !onPick ||
      e.target.closest('button, a, input, label') ||
      Math.hypot(e.clientX - start[0], e.clientY - start[1]) > 6
    )
      return;
    const b = host.getBoundingClientRect();
    let best = null,
      near = 90;
    const { list, spots } = yard;
    for (let i = 0; i < list.length; i++) {
      const [x, y] = stage.where(P.set(spots[i].x, 0.26, spots[i].z)),
        d = Math.hypot(x - e.clientX + b.left, y - e.clientY + b.top);
      if (d < near) {
        near = d;
        best = i;
      }
    }
    if (best != null) onPick(best, list[best]);
  });
  set(hives, zones);
  rows.settle();
  stage.resize();
  stage.go('all', true);
  stage.loaded();
  return Object.assign(stage, {
    set,
    /** The round of the day: the numbers of the hives in the order they are opened; none takes the line away. */
    route(order = []) {
      walk.draw(order);
      stage.wake();
    },
    /** The camera goes to one hive (its number), to one zone ({ zone }), or back to the whole yard. */
    look(to) {
      if (to == null) stage.go('all');
      else if (typeof to === 'number') {
        go.one = to;
        stage.go('one');
      } else {
        go.zone = to.zone;
        stage.go('zone');
      }
    },
  });
}
