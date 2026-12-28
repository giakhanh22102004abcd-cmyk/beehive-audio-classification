// A canvas with a camera that flies between views, turns under a finger, and rests when nobody looks.
import {
  AgXToneMapping,
  AmbientLight,
  DirectionalLight,
  Mesh,
  PCFShadowMap,
  PerspectiveCamera,
  PlaneGeometry,
  SRGBColorSpace,
  Scene,
  ShaderChunk,
  ShaderMaterial,
  ShadowMaterial,
  Vector3,
  WebGLRenderer,
} from 'three';
import { clamp, ease, lerp, studio } from './kit.js';

// film-like colours with a little more bite than the stock curve
ShaderChunk.tonemapping_pars_fragment = ShaderChunk.tonemapping_pars_fragment.replace(
  'color = agxDefaultContrastApprox( color );',
  `color = agxDefaultContrastApprox( color );
  color = pow( color, vec3( 1.20 ) ); color = mix( vec3( dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ) ), color, 1.16 );`,
);

export const coarse = () => matchMedia('(pointer: coarse)').matches;
export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
export function canDraw() {
  // is there a graphics chip that will do?
  try {
    const c = document.createElement('canvas'),
      g = c.getContext('webgl2');
    if (!g) return false;
    g.getExtension('WEBGL_lose_context')?.loseContext();
    return true;
  } catch {
    return false;
  }
}

// the ground is the page itself: only a pool of light is drawn on it
export function pool(radius, tint, power) {
  const m = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { uTint: { value: new Vector3(...tint) }, uPower: { value: power } },
    vertexShader:
      'varying vec2 vP; void main() { vP = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader:
      'varying vec2 vP; uniform vec3 uTint; uniform float uPower; void main() { gl_FragColor = vec4(uTint, pow(max(0.0, 1.0 - length(vP)), 1.9) * uPower); }',
  });
  const g = new Mesh(new PlaneGeometry(radius * 2, radius * 2), m);
  g.rotation.x = -Math.PI / 2;
  g.renderOrder = -2;
  const s = new Mesh(
    new PlaneGeometry(radius * 2, radius * 2),
    new ShadowMaterial({ opacity: 0.55, depthWrite: false }),
  );
  s.position.z = 0.0005;
  s.receiveShadow = true;
  s.renderOrder = -1;
  g.add(s);
  return g;
}

/*
  views   { name: () => ({ at, az, el, fov, w, h, light, ... }) }   where to look, from which side, how much must fit
  safe    () => [left, top, right, bottom]                          the free part of the canvas, in px, where the subject belongs
  lasts   (view) => seconds                                         the least time the camera may take to get there
  update  (dt, now, cam) => void                                    moves the scene; called before every frame
*/
export function openStage(
  host,
  {
    views,
    view,
    safe,
    update,
    sway = 0.045,
    tiltRange = [-0.35, 0.6],
    turnRange = Infinity,
    shadow = 2048,
    exposure = 1.22,
    pointer = host,
    sky = false,
    lasts,
  },
) {
  const touch = coarse(),
    still = calm(),
    renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' }),
    scene = new Scene(),
    camera = new PerspectiveCamera(30, 1, 0.01, 60);
  Object.assign(renderer, {
    outputColorSpace: SRGBColorSpace,
    toneMapping: AgXToneMapping,
    toneMappingExposure: exposure,
  });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false; // draw() says when
  renderer.setClearColor(0, 0);
  const canvas = renderer.domElement;
  canvas.className = 'h3-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  host.prepend(canvas);
  scene.environment = studio(renderer, sky);
  scene.environmentIntensity = 0.62;
  const key = new DirectionalLight('#ffe4c4', 3.1),
    rim = new DirectionalLight('#dfe8ff', 1.0),
    toKey = new Vector3(1.55, 2.35, 1.75),
    toRim = new Vector3(-2.2, 1.9, -2.0);
  key.castShadow = true;
  key.shadow.mapSize.setScalar(touch ? shadow / 2 : shadow);
  key.shadow.radius = 2.6;
  scene.add(key, key.target, rim, rim.target, new AmbientLight('#fff1e0', 0.1));

  // ---- where the camera is, where it came from, where it is going
  const keys = ['az', 'el', 'fov', 'w', 'h', 'light', 'open'],
    take = (to, v) => {
      to.at = (to.at || new Vector3()).copy(v.at);
      for (const k of keys) to[k] = v[k] ?? 0;
      return to;
    };
  const cam = take({}, views[view]()),
    from = take({}, cam),
    goal = take({}, cam);
  let name = view,
    move = 1,
    time = 1,
    turn = 0,
    tilt = 0,
    spin = 0,
    held = false;
  let running = !still,
    seen = true,
    dead = false,
    last = 0,
    due = 3,
    raf = 0,
    slow = 0,
    dpr = Math.min(devicePixelRatio || 1, 2), // dots drawn for one of the page's
    kept = dpr, // the last count that ran smoothly
    beat = 0,
    beatAt = 0,
    good = 0,
    tested = false,
    W = 0,
    H = 0,
    lit = 0,
    lean = touch ? 1 : 0,
    shade = 0; // lean: what a slow chip is spared, first shadow passes, then hairy bees
  const on = { view: [], frame: [], ready: [] },
    dir = new Vector3(),
    pt = new Vector3();
  function go(next, quick = false) {
    if (!views[next]) return;
    name = next;
    take(from, cam);
    take(goal, views[next]());
    from.az += turn;
    from.el += tilt;
    cam.az = from.az;
    cam.el = from.el;
    turn = tilt = spin = 0;
    from.az = goal.az + Math.atan2(Math.sin(from.az - goal.az), Math.cos(from.az - goal.az));
    move = quick || still ? 1 : 0;
    time = clamp(
      0.9 +
        from.at.distanceTo(goal.at) * 0.7 +
        Math.abs(Math.log(from.h / goal.h)) * 0.35 +
        Math.abs(from.open - goal.open) * 0.7,
      1.1,
      2.7,
    );
    time = Math.max(time, lasts?.(next) || 0); // the camera arrives together with what it goes to see
    if (move === 1) take(cam, goal);
    due = 3;
    for (const f of on.view) f(name, move === 1);
    wake();
  }
  function aim(now) {
    const box = safe?.() || [0, 0, W, H],
      bw = Math.max(40, box[2] - box[0]),
      bh = Math.max(40, box[3] - box[1]),
      t = 2 * Math.tan((cam.fov * Math.PI) / 360),
      dist = Math.max((cam.h * H) / (bh * t), (cam.w * H) / (bw * t));
    const rock = still ? 0 : sway * Math.sin(now / 5200) * Math.min(1, cam.h / 0.5 + 0.25),
      az = cam.az + turn + rock,
      el = clamp(cam.el + tilt, 0.02, 1.35);
    dir.set(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az));
    camera.position.copy(cam.at).addScaledVector(dir, dist);
    camera.lookAt(cam.at);
    camera.fov = cam.fov;
    camera.near = clamp(dist * 0.03, 0.01, 1.5); // two sheets a millimetre apart stay apart, near and far
    camera.far = Math.max(60, dist * 6);
    camera.aspect = W / H;
    camera.setViewOffset(W, H, W / 2 - (box[0] + box[2]) / 2, H / 2 - (box[1] + box[3]) / 2, W, H);
    camera.updateMatrixWorld(); // the subject sits in the middle of the free part, without leaning
    // the light stands far enough back for everything in its square of side 2r to throw a shadow
    const r = cam.light || 0.7,
      away = Math.max(3.3, 2.6 * r + 0.6),
      c = key.shadow.camera;
    if (Math.abs(r - lit) > 1e-4) {
      lit = r;
      Object.assign(c, {
        left: -r,
        right: r,
        top: r,
        bottom: -r,
        near: Math.max(0.05, away - 2.4 * r),
        far: away + 2.4 * r + 0.6,
      });
      c.updateProjectionMatrix();
      const wide = Math.max(0, r - 1.6); // a whole yard in one shadow picture: its dots are coarse, so shadows start a little further from their object
      key.shadow.bias = -(0.0006 + 0.0016 * r + 0.004 * wide) / (c.far - c.near);
      key.shadow.normalBias = 0.0002 + 0.0032 * r + 0.0035 * wide;
    }
    key.position.copy(toKey).setLength(away).add(cam.at);
    key.target.position.copy(cam.at);
    rim.position.copy(toRim).add(cam.at);
    rim.target.position.copy(cam.at);
  }
  /** The most dots worth drawing: twice what an ordinary screen shows, so that thin edges, eggs and hairs come out clean. */
  const finest = () => {
    const own = devicePixelRatio || 1;
    return Math.max(
      1,
      Math.min(touch ? Math.min(own, 2.5) : clamp(own * 1.5, 2, 2.5), Math.sqrt(6e6 / Math.max(1, W * H))),
    ); // six million at most, or the picture takes too much memory
  };
  /** More dots as long as the browser keeps its pace; the first time it does not, back to the last count that ran smoothly, for good. */
  function sharpen(now) {
    const gap = now - beatAt;
    beatAt = now;
    if (gap > 250 || move < 1) return void (good = 0);
    beat = lerp(beat || gap, gap, 0.08);
    if (tested) return;
    good = beat < 21 ? good + 1 : 0;
    if (dpr > kept && beat > 25) {
      dpr = kept;
      tested = true;
      resize();
    } else if (good > 45) {
      kept = dpr;
      good = 0;
      const next = Math.min(finest(), dpr + 0.5);
      if (next > dpr + 0.1) {
        dpr = next;
        resize();
      } else tested = true;
    }
  }
  function resize() {
    W = host.clientWidth;
    H = host.clientHeight;
    if (!W || !H) return;
    renderer.setPixelRatio(dpr);
    renderer.setSize(W, H, false);
    take(goal, views[name]());
    if (move >= 1) take(cam, goal);
    due = 3;
    draw(performance.now(), 0.001);
  }
  function draw(now, dt) {
    if (!W || !H) return;
    if (move < 1) {
      move = Math.min(1, move + dt / time);
      const e = ease(move);
      cam.at.lerpVectors(from.at, goal.at, e);
      for (const k of keys)
        cam[k] =
          k === 'w' || k === 'h' || k === 'light' ? from[k] * (goal[k] / from[k]) ** e : lerp(from[k], goal[k], e);
    }
    if (!held) {
      turn += spin * dt;
      spin *= Math.exp(-dt * 3);
      if (cam.h < 0.4) {
        turn *= Math.exp(-dt * 0.35);
        tilt *= Math.exp(-dt * 0.35);
      }
    }
    turn = clamp(turn, -turnRange, turnRange);
    aim(now);
    update(dt, now, cam);
    renderer.shadowMap.needsUpdate = still || shade++ % (lean + 1) === 0;
    renderer.render(scene, camera);
    for (const f of on.frame) f(now);
  }
  function tick(now) {
    if (dead) return;
    const live = running && seen && !document.hidden;
    if (live || due > 0 || move < 1 || held) raf = requestAnimationFrame(tick);
    else raf = 0;
    if (live) sharpen(now);
    const gap = now - last,
      quiet = move >= 1 && !held && Math.abs(spin) < 0.01;
    if (quiet && gap < (touch ? 30 : 15)) return;
    last = now;
    draw(now, clamp(gap / 1000, 0.001, 0.05));
    due--;
    if (live) {
      slow = lerp(slow, Math.min(gap, 200), 0.06);
      if (slow > 42) {
        slow = 20;
        tested = true;
        if (dpr > 1) {
          dpr = kept = Math.max(1, dpr - 0.25);
          resize();
        } else lean = Math.min(3, lean + 1);
      }
    } // a slow chip gets fewer pixels, then fewer shadows and hairs, not fewer frames
  }
  function wake() {
    if (dead) return;
    due = Math.max(due, 2);
    if (!raf) {
      last = performance.now() - 16;
      raf = requestAnimationFrame(tick);
    }
  }

  // ---- a mouse, a finger (sideways only: up and down still scrolls the page) or the arrow keys turn it
  let px = 0,
    py = 0;
  pointer.style.touchAction = 'pan-y';
  const down = (e) => {
    if (e.button || e.target.closest('button, a, input, label, summary')) return;
    held = true;
    px = e.clientX;
    py = e.clientY;
    spin = 0;
    pointer.setPointerCapture?.(e.pointerId);
    pointer.dataset.held = '';
    wake();
  };
  const drag = (e) => {
    if (!held) return;
    const dx = e.clientX - px,
      dy = e.clientY - py;
    px = e.clientX;
    py = e.clientY;
    turn -= dx * 0.0062;
    spin = clamp(-dx * 0.1, -2.4, 2.4);
    if (e.pointerType === 'mouse') tilt = clamp(tilt + dy * 0.004, ...tiltRange);
    wake();
  };
  const drop = () => {
    held = false;
    delete pointer.dataset.held;
  };
  const arrow = (e) => {
    const k = { ArrowLeft: 0.18, ArrowRight: -0.18 }[e.key];
    if (k && e.target === pointer) {
      turn += k;
      e.preventDefault();
      wake();
    }
  };
  pointer.addEventListener('pointerdown', down);
  pointer.addEventListener('pointermove', drag);
  pointer.addEventListener('pointerup', drop);
  pointer.addEventListener('pointercancel', drop);
  pointer.addEventListener('keydown', arrow);
  const io = new IntersectionObserver(
      (e) => {
        seen = e.at(-1).isIntersecting;
        if (seen) wake();
      },
      { rootMargin: '60px' },
    ),
    ro = new ResizeObserver(resize),
    shown = () => {
      if (!document.hidden) wake();
    };
  io.observe(host);
  ro.observe(host);
  if (still)
    on.ready.push(() => {
      const t = performance.now(),
        g = renderer.getContext();
      draw(t, 0.001);
      g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4)); // waits for the picture
      if (performance.now() - t > 90) return;
      dpr = finest();
      resize();
    });
  document.addEventListener('visibilitychange', shown);
  canvas.addEventListener('webglcontextlost', (e) => {
    if (dead) return; // given back on purpose
    e.preventDefault();
    for (const f of on.lost || []) f();
  });

  return {
    renderer,
    scene,
    camera,
    key,
    go,
    wake,
    resize,
    still,
    touch,
    get cam() {
      return cam;
    },
    get view() {
      return name;
    },
    get playing() {
      return running;
    },
    get lean() {
      return lean;
    },
    sun: toKey, // from which side the light comes
    /** Everything has been loaded. */
    loaded() {
      for (const f of on.ready.splice(0)) f();
    },
    get moving() {
      return move < 0.98;
    }, // the camera is still on its way to a view
    get size() {
      return [W, H];
    },
    on(what, f) {
      (on[what] ??= []).push(f);
      return this;
    },
    pause(p) {
      running = !p;
      wake();
    },
    nudge(a) {
      turn += a;
      wake();
    },
    where(p) {
      pt.copy(p);
      const far = pt.distanceTo(camera.position);
      pt.project(camera);
      return [(pt.x * 0.5 + 0.5) * W, (0.5 - pt.y * 0.5) * H, pt.z < 1, far];
    }, // a point of the scene -> px on the canvas
    still_frame: (now = 0) => {
      due = 0;
      cancelAnimationFrame(raf);
      raf = 0;
      draw(now, 0.001);
    },
    hit(x, y, z) {
      return pt.set(x, y, z);
    },
    close() {
      dead = true;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener('visibilitychange', shown);
      const g = renderer.getContext();
      renderer.dispose();
      canvas.remove();
      g.getExtension('WEBGL_lose_context')?.loseContext(); // now, not some time later: a phone has room for a few, and for one too many it drops the oldest
    },
  };
}
