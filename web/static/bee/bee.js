/*
  A honey bee in 3D that flies in front of a frame. One WebGL context, no library.

  Markup:   <div data-bee data-bee-still="bee/bee-still.webp"> ...the frame's own content... </div>
            <script type="module" src="bee/bee.js"></script>

  The bee is a signed-distance model ray-marched in a fragment shader: head, compound eyes, antennae,
  furry thorax, banded abdomen, six legs with pollen on the hind pair, and wings drawn as the blur of
  one wing beat. Only the small rectangle round each bee is shaded every frame.

  It wanders by itself, turns towards where it flies, and comes to the pointer while the pointer is
  over the frame. It stops when the frame is off screen, when the tab is hidden and when the frame's
  pause button (.loop-pause) is pressed; under prefers-reduced-motion it draws one still.
  When WebGL or the shader is not available the still picture (data-bee-still) is shown instead.
*/

const VERT = 'attribute vec2 aPos; void main(){ gl_Position = vec4(aPos, 0.0, 1.0); }';

export const BEE_FRAG = `
precision highp float;
uniform vec2 uCenter;   // the bee's centre in canvas pixels, y up
uniform float uScale;   // pixels for one unit of the model (the body is about 2.8 units long)
uniform mat3 uRot;      // model -> view
uniform vec4 uAnim;     // x wing-beat phase, y leg sway, z antenna twitch, w breathing
uniform float uMode;    // 0 the bee, 1 its shadow on the frame
uniform vec3 uShadow;   // radius in pixels, strength, squash
uniform float uFade;

const float PI = 3.14159265;

float hash(vec3 p){ p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3)); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x){
  vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float sdEllipsoid(vec3 p, vec3 r){ float k0 = length(p / r); float k1 = length(p / (r * r)); return k0 * (k0 - 1.0) / max(k1, 1e-5); }
float sdCapsule(vec3 p, vec3 a, vec3 b, float r){ vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h) - r; }
float sdCone(vec3 p, vec3 a, vec3 b, float r1, float r2){ vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h) - mix(r1, r2, h); }
float smin(float a, float b, float k){ float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return mix(b, a, h) - k * h * (1.0 - h); }

const vec3 AB_A = vec3(-0.40, -0.05, 0.0);
const vec3 AB_B = vec3(-1.34, -0.30, 0.0);
float abdomenT(vec3 p){ vec3 ba = AB_B - AB_A; return clamp(dot(p - AB_A, ba) / dot(ba, ba), 0.0, 1.0); }

// distance, material: 1 thorax, 2 head, 3 eye, 4 abdomen, 5 legs and antennae, 6 pollen
vec2 map(vec3 p){
  vec3 q = vec3(p.xy, abs(p.z));
  float dT = sdEllipsoid(p - vec3(0.10, 0.02, 0.0), vec3(0.50, 0.47, 0.46));
  float dH = sdEllipsoid(p - vec3(0.74, -0.10, 0.0), vec3(0.27, 0.33, 0.36));
  float t = abdomenT(p);
  float dA = min(sdCone(p, AB_A, AB_B, 0.44, 0.10), sdEllipsoid(p - vec3(-0.74, -0.12, 0.0), vec3(0.52, 0.45, 0.45)));
  dA += (0.014 + 0.004 * uAnim.w) * cos(t * 34.5);
  float near = min(dT, min(dH, dA));
  if (near < 0.14) {
    float fur = 0.72 * noise(p * vec3(24.0, 46.0, 46.0)) + 0.28 * noise(p * 96.0);
    dT -= fur * 0.062;
    dH -= fur * 0.020;
    dA -= fur * 0.016 * (0.35 + 0.65 * smoothstep(0.25, 0.9, cos(t * 34.5 + 0.6)));
  }
  float d = smin(dT, dH, 0.07);
  float m = dT < dH ? 1.0 : 2.0;
  if (dA < d) m = 4.0;
  d = smin(d, dA, 0.09);

  float dE = sdEllipsoid(q - vec3(0.80, -0.03, 0.27), vec3(0.15, 0.24, 0.12));
  if (dE < d) { d = dE; m = 3.0; }

  // antennae
  vec3 a1 = vec3(1.10, 0.34, 0.19);
  vec3 a2 = vec3(1.40, 0.20 + 0.07 * uAnim.z, 0.31 + 0.03 * uAnim.z);
  float dL = min(sdCapsule(q, vec3(0.92, 0.10, 0.11), a1, 0.022), sdCapsule(q, a1, a2, 0.021));
  // tongue
  dL = min(dL, sdCone(p, vec3(0.84, -0.36, 0.0), vec3(0.76, -0.63, 0.0), 0.040, 0.016));
  // legs: front, middle, hind (each mirrored), trailing a little in flight
  float s = uAnim.y;
  vec3 f1 = vec3(0.60, -0.62, 0.36), f2 = vec3(0.50 + 0.03 * s, -0.92, 0.34);
  dL = min(dL, sdCapsule(q, vec3(0.38, -0.33, 0.20), f1, 0.040));
  dL = min(dL, sdCapsule(q, f1, f2, 0.030));
  dL = min(dL, sdCapsule(q, f2, f2 + vec3(0.08, -0.13, -0.01), 0.020));
  vec3 m1 = vec3(0.06, -0.74, 0.50), m2 = vec3(-0.14 - 0.04 * s, -1.02, 0.46);
  dL = min(dL, sdCapsule(q, vec3(0.10, -0.40, 0.26), m1, 0.040));
  dL = min(dL, sdCapsule(q, m1, m2, 0.030));
  dL = min(dL, sdCapsule(q, m2, m2 + vec3(0.03, -0.15, -0.01), 0.020));
  vec3 h1 = vec3(-0.46, -0.66, 0.46), h2 = vec3(-0.86 + 0.05 * s, -1.02, 0.42);
  dL = min(dL, sdCapsule(q, vec3(-0.16, -0.38, 0.24), h1, 0.044));
  dL = min(dL, sdCone(q, h1, h2, 0.040, 0.058));
  dL = min(dL, sdCapsule(q, h2, h2 + vec3(-0.06, -0.19, -0.01), 0.022));
  if (dL < d) { d = dL; m = 5.0; }
  // pollen on the hind legs
  float dP = sdEllipsoid(q - (mix(h1, h2, 0.62) + vec3(0.0, 0.0, 0.07)), vec3(0.13, 0.17, 0.09)) - 0.012 * noise(p * 60.0);
  if (dP < d) { d = dP; m = 6.0; }
  return vec2(d, m);
}

vec3 normalAt(vec3 p){
  const vec2 e = vec2(0.004, -0.004);
  return normalize(e.xyy * map(p + e.xyy).x + e.yyx * map(p + e.yyx).x + e.yxy * map(p + e.yxy).x + e.xxx * map(p + e.xxx).x);
}
float softShadow(vec3 ro, vec3 rd){
  float res = 1.0, t = 0.04;
  for (int i = 0; i < 12; i++) {
    float h = map(ro + rd * t).x;
    res = min(res, 7.0 * h / t);
    t += clamp(h, 0.03, 0.22);
    if (res < 0.02 || t > 2.2) break;
  }
  return clamp(res, 0.0, 1.0);
}
float occlusion(vec3 p, vec3 n){
  float o = 0.0, w = 1.0;
  for (int i = 1; i <= 4; i++) { float h = 0.045 * float(i); o += w * (h - map(p + n * h).x); w *= 0.6; }
  return clamp(1.0 - 2.4 * o, 0.0, 1.0);
}

vec3 shade(vec3 p, vec3 rd, float mat, vec3 L, vec3 up){
  vec3 n = normalAt(p);
  vec3 v = -rd;
  float ndl = dot(n, L);
  float wrap = clamp((ndl + 0.45) / 1.45, 0.0, 1.0);
  float sh = mix(1.0, softShadow(p + n * 0.02, L), 0.75);
  float ao = occlusion(p, n);
  float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.4);
  vec3 hlf = normalize(L + v);
  float ndh = clamp(dot(n, hlf), 0.0, 1.0);
  float sky = 0.5 + 0.5 * dot(n, up);

  vec3 base; float fuzz = 0.0; float gloss = 0.0; float shine = 24.0; vec3 glow = vec3(0.0);
  float hair = noise(p * vec3(30.0, 60.0, 60.0));
  if (mat < 1.5) {                              // thorax: thick golden-brown fur
    base = mix(vec3(0.36, 0.22, 0.07), vec3(0.80, 0.58, 0.20), hair);
    base = mix(base, vec3(0.20, 0.12, 0.05), smoothstep(0.30, -0.10, p.y) * 0.5);
    fuzz = 1.0;
  } else if (mat < 2.5) {                       // head: dark, short pale hair on top
    base = mix(vec3(0.07, 0.05, 0.035), vec3(0.50, 0.38, 0.17), hair * smoothstep(-0.12, 0.22, p.y));
    fuzz = 0.55; gloss = 0.10;
  } else if (mat < 3.5) {                       // compound eye
    vec2 f = fract(vec2(p.y * 46.0, atan(p.x - 0.8, abs(p.z) - 0.2) * 30.0)) - 0.5;
    base = vec3(0.045, 0.030, 0.022) * (0.82 + 0.5 * smoothstep(0.5, 0.15, length(f)));
    gloss = 0.9; shine = 90.0;
  } else if (mat < 4.5) {                       // abdomen: amber and near-black bands, pale hair at each joint
    float t = abdomenT(p);
    float band = smoothstep(-0.25, 0.25, cos(t * 34.5 + 0.6));
    vec3 amber = mix(vec3(0.74, 0.40, 0.05), vec3(0.93, 0.62, 0.13), hair);
    vec3 dark = vec3(0.055, 0.038, 0.025);
    base = mix(dark, amber, band * smoothstep(0.86, 0.60, t));
    float joint = smoothstep(0.78, 1.0, cos(t * 34.5 + 0.1));
    base = mix(base, vec3(0.82, 0.72, 0.46), joint * 0.55 * hair);
    fuzz = 0.30 + 0.5 * joint;
    gloss = 0.32 * (1.0 - band * 0.5); shine = 30.0;
    glow = vec3(0.50, 0.20, 0.02) * band * clamp(-ndl * 0.6 + 0.25, 0.0, 1.0) * 0.5;  // light through the amber
  } else if (mat < 5.5) {                       // legs, antennae, tongue
    base = vec3(0.060, 0.042, 0.030);
    gloss = 0.45; shine = 36.0; fuzz = 0.2;
  } else {                                      // pollen
    base = mix(vec3(0.92, 0.60, 0.08), vec3(1.0, 0.80, 0.22), noise(p * 70.0));
    fuzz = 0.5;
  }
  vec3 key = vec3(1.00, 0.95, 0.86) * 1.55;
  vec3 col = base * key * wrap * sh;
  col += base * mix(vec3(0.30, 0.24, 0.16), vec3(0.42, 0.52, 0.66), sky) * 0.55 * ao;             // warm from below, sky from above
  col += glow;
  col += fuzz * rim * mix(vec3(0.95, 0.74, 0.36), vec3(1.0, 0.96, 0.88), 0.35) * (0.25 + 0.75 * wrap) * 0.55 * ao;   // light caught in the hair
  col += gloss * pow(ndh, shine) * key * sh * 0.8;
  col += gloss * rim * vec3(0.55, 0.65, 0.80) * 0.25 * ao;
  return col * mix(0.55, 1.0, ao);
}

// the blur of one wing beat: six moments of each wing, each a little see-through
vec4 wings(vec3 ro, vec3 rd, float tMax, vec3 L){
  vec4 acc = vec4(0.0);
  for (int i = 0; i < 6; i++) {
    float th = 2.0 * PI * (float(i) + uAnim.x) / 6.0;
    float phi = 0.42 + 1.02 * sin(th);
    float tw = 0.55 * cos(th);
    for (int k = 0; k < 2; k++) {
      float sg = k == 0 ? 1.0 : -1.0;
      vec3 root = vec3(0.20, 0.36, 0.25 * sg);
      vec3 sp = normalize(vec3(-0.46, sin(phi), cos(phi) * sg));
      vec3 ch = vec3(1.0, tw * 0.6, 0.0);
      ch = normalize(ch - sp * dot(ch, sp));
      vec3 n = cross(sp, ch);
      float dn = dot(rd, n);
      if (abs(dn) < 1e-4) continue;
      float t = dot(root - ro, n) / dn;
      if (t < 0.0 || t > tMax) continue;
      vec3 h = ro + rd * t - root;
      float u = dot(h, sp) / 1.66;
      float w = dot(h, ch);
      if (u < 0.0 || u > 1.0) continue;
      float hw = 0.31 * pow(sin(PI * pow(u, 0.60)), 0.72);
      float mid = -0.11 * u - 0.06;
      float edge = hw - abs(w - mid);
      float a = smoothstep(0.0, 0.035, edge);
      if (a <= 0.0) continue;
      float lead = smoothstep(0.045, 0.0, abs(w - mid - hw + 0.03));               // the stiff front edge
      float vein = max(lead, 0.6 * smoothstep(0.016, 0.0, abs(fract((w - mid) * 5.0 + u * 2.2) - 0.5) * 0.2));
      float fres = pow(1.0 - abs(dn), 3.0);
      float glint = pow(clamp(abs(dot(n, normalize(L - rd))), 0.0, 1.0), 40.0);
      vec3 col = mix(vec3(0.86, 0.82, 0.72), vec3(0.30, 0.22, 0.13), vein * 0.8);
      col += vec3(0.75, 0.90, 1.0) * fres * 0.35 + vec3(1.0) * glint * 0.8;
      float al = a * (0.034 + 0.08 * vein + 0.06 * fres + 0.12 * glint) * (0.6 + 0.4 * smoothstep(0.0, 0.12, u));
      acc.rgb += (1.0 - acc.a) * col * al;
      acc.a += (1.0 - acc.a) * al;
    }
  }
  return acc;
}

void main(){
  vec2 px = gl_FragCoord.xy - uCenter;
  if (uMode > 0.5) {
    vec2 s = px / vec2(uShadow.x, uShadow.x * uShadow.z);
    float a = exp(-dot(s, s) * 1.7) * uShadow.y * uFade;
    gl_FragColor = vec4(vec3(0.03, 0.05, 0.06) * a, a);
    return;
  }
  vec2 uv = px / uScale;
  vec3 roV = vec3(0.0, 0.0, 9.0);
  vec3 rdV = normalize(vec3(uv, 0.0) - roV);
  vec3 off = vec3(-0.10, -0.22, 0.0);
  vec3 ro = roV * uRot + off;
  vec3 rd = rdV * uRot;
  vec3 L = normalize(vec3(-0.45, 0.80, 0.55)) * uRot;
  vec3 up = vec3(0.0, 1.0, 0.0) * uRot;

  // the body lives inside one sphere: rays that miss it only meet the wings
  vec3 bc = vec3(-0.06, -0.34, 0.0);
  vec3 oc = ro - bc;
  float b = dot(oc, rd), c = dot(oc, oc) - 1.74 * 1.74;
  float disc = b * b - c;
  vec4 body = vec4(0.0);
  float tHit = 1e9;
  if (disc > 0.0) {
    float sq = sqrt(disc);
    float t = max(-b - sq, 0.0), tFar = -b + sq;
    float minD = 1e9, tMin = t;
    bool ok = false;
    for (int i = 0; i < 64; i++) {
      float d = map(ro + rd * t).x;
      if (d < minD) { minD = d; tMin = t; }
      if (d < 0.0016) { ok = true; break; }
      t += d * 0.78;
      if (t > tFar) break;
    }
    float pix = 1.3 / uScale;
    float cover = ok ? 1.0 : clamp(1.0 - minD / pix, 0.0, 1.0);
    if (cover > 0.0) {
      if (!ok) t = tMin;
      vec3 p = ro + rd * t;
      vec3 col = shade(p, rd, map(p).y, L, up);
      col = pow(clamp(col, 0.0, 1.0), vec3(0.4545));
      body = vec4(col * cover, cover);
      if (cover > 0.5) tHit = t;
    }
  }
  vec4 w = wings(ro, rd, tHit, L);
  w.rgb = pow(clamp(w.rgb, 0.0, 1.0), vec3(0.4545)) * step(0.0001, w.a) * (w.a > 0.0 ? 1.0 : 0.0);
  vec4 outc = vec4(w.rgb + (1.0 - w.a) * body.rgb, w.a + (1.0 - w.a) * body.a);
  gl_FragColor = outc * uFade;
}`;

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;

/* model -> view: looked at a little from above, turned (yaw), nose up (pitch), banked (roll); column-major */
function rotation(yaw, pitch, roll, elev) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll), ce = Math.cos(elev), se = Math.sin(elev);
  const mul = (a, b) => { const o = new Array(9); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[r * 3 + c] = a[r * 3] * b[c] + a[r * 3 + 1] * b[3 + c] + a[r * 3 + 2] * b[6 + c]; return o; };
  const Rx = [1, 0, 0, 0, cr, -sr, 0, sr, cr];
  const Rz = [cp, -sp, 0, sp, cp, 0, 0, 0, 1];
  const Ry = [cy, 0, sy, 0, 1, 0, -sy, 0, cy];
  const Re = [1, 0, 0, 0, ce, -se, 0, se, ce];
  const m = mul(Re, mul(Ry, mul(Rz, Rx)));
  return new Float32Array([m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]]);
}

function compile(gl, type, src) {
  const sh = gl.createShader(type);
  gl.shaderSource(sh, src);
  gl.compileShader(sh);
  if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh) || 'shader rejected');
  return sh;
}

export function program(gl, frag) {
  const pr = gl.createProgram();
  gl.attachShader(pr, compile(gl, gl.VERTEX_SHADER, VERT));
  gl.attachShader(pr, compile(gl, gl.FRAGMENT_SHADER, frag));
  gl.bindAttribLocation(pr, 0, 'aPos');
  gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr) || 'program rejected');
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  return pr;
}

/* one bee: where it is (CSS pixels in the frame, y down), how fast, which way it faces */
function makeBee(i, opts) {
  return {
    i, size: opts.size, follows: !!opts.follows, seed: 1.7 + i * 2.39,
    x: opts.x, y: opts.y, vx: 0, vy: 0, yaw: opts.left ? -Math.PI + 0.5 : -0.5, left: !!opts.left, roll: 0, pitch: 0.22,
  };
}

export function mount(host, options = {}) {
  const still = host.dataset.beeStill || options.still;
  const fallback = why => {
    host.dataset.beeFallback = why;
    if (still && !host.querySelector('.bee-still')) {
      const img = new Image();
      img.className = 'bee-still';
      img.alt = '';
      img.decoding = 'async';
      img.src = still;
      host.append(img);
    }
    return null;
  };
  const canvas = document.createElement('canvas');
  canvas.className = 'bee-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  let gl = null;
  try { gl = canvas.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true, depth: false, stencil: false }); } catch { gl = null; }
  if (!gl) return fallback('no-webgl');
  // a machine that draws WebGL on the processor cannot ray-march two bees smoothly: it gets the picture
  let renderer = '';
  try { const dbg = gl.getExtension('WEBGL_debug_renderer_info'); renderer = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { renderer = ''; }
  if (/swiftshader|llvmpipe|software|basic render/i.test(renderer)) { gl.getExtension('WEBGL_lose_context')?.loseContext(); return fallback('software'); }
  let pr;
  try { pr = program(gl, BEE_FRAG); } catch (e) { gl.getExtension('WEBGL_lose_context')?.loseContext(); return fallback('shader'); }
  window.__tpGl = (window.__tpGl || 0) + 1;
  host.append(canvas);
  host.dataset.beeMounted = '';
  gl.useProgram(pr);
  const U = {};
  for (const n of ['uCenter', 'uScale', 'uRot', 'uAnim', 'uMode', 'uShadow', 'uFade']) U[n] = gl.getUniformLocation(pr, n);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.enable(gl.SCISSOR_TEST);
  gl.clearColor(0, 0, 0, 0);

  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let W = 0, H = 0, ratio = 1, quality = 1, unit = 60;
  let bees = [];
  let pointer = null, pointerAt = -1e9;
  let last = 0, clock = 0, frame = 0, fade = 0, raf = 0, slow = 0;
  let onScreen = true, paused = false;

  function layout() {
    const r = host.getBoundingClientRect();
    if (r.width < 40 || r.height < 40) return false;
    W = r.width; H = r.height;
    ratio = Math.min(window.devicePixelRatio || 1, W < 500 ? 1.5 : 2) * quality;
    canvas.width = Math.max(2, Math.round(W * ratio));
    canvas.height = Math.max(2, Math.round(H * ratio));
    unit = clamp(Math.min(W, H) * 0.105, 30, 68);
    if (!bees.length) {
      bees = [
        makeBee(0, { size: 1, follows: true, x: W * 0.30, y: H * 0.34 }),
        makeBee(1, { size: 0.56, x: W * 0.78, y: H * 0.80, left: true }),
      ];
    }
    return true;
  }

  // where a bee wants to be when nobody leads it: a slow loop with a few places it hangs at
  function wander(bee, t) {
    const s = bee.seed;
    const mx = unit * bee.size * 2.3, my = unit * bee.size * 2.0;
    const cx = bee.i === 0 ? 0.36 : 0.70, cy = bee.i === 0 ? 0.40 : 0.74;
    const ax = bee.i === 0 ? 0.30 : 0.24, ay = bee.i === 0 ? 0.26 : 0.18;
    const x = W * (cx + ax * Math.sin(t * 0.21 + s) * Math.cos(t * 0.083 + s * 2.0));
    const y = H * (cy + ay * Math.sin(t * 0.17 + s * 1.7));
    return [clamp(x, mx, W - mx), clamp(y, my, H - my)];
  }

  function step(dt, t) {
    for (const bee of bees) {
      let [tx, ty] = wander(bee, t);
      const led = bee.follows && pointer && t - pointerAt < 2.6;
      if (led) {
        const m = unit * bee.size * 2.0;
        tx = clamp(pointer[0] - unit * 0.9, m, W - m);
        ty = clamp(pointer[1] - unit * 1.1, m, H - m);
      }
      const k = led ? 9 : 2.2, damp = led ? 5.2 : 2.6;
      const ax = k * (tx - bee.x) - damp * bee.vx, ay = k * (ty - bee.y) - damp * bee.vy;
      bee.vx += ax * dt; bee.vy += ay * dt;
      const sp = Math.hypot(bee.vx, bee.vy), max = unit * 9;
      if (sp > max) { bee.vx *= max / sp; bee.vy *= max / sp; }
      bee.x += bee.vx * dt; bee.y += bee.vy * dt;
      if (bee.vx > unit * 0.45) bee.left = false; else if (bee.vx < -unit * 0.45) bee.left = true;
      const yawTo = bee.left ? -Math.PI + 0.5 : -0.5;
      bee.yaw = lerp(bee.yaw, yawTo, 1 - Math.exp(-dt * 4.2));
      bee.roll = lerp(bee.roll, clamp(-ax / (unit * 60), -0.38, 0.38) * (bee.left ? -1 : 1), 1 - Math.exp(-dt * 5));
      bee.pitch = lerp(bee.pitch, 0.24 + clamp(-bee.vy / (unit * 14), -0.28, 0.3), 1 - Math.exp(-dt * 4));
    }
  }

  function draw(t) {
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.scissor(0, 0, canvas.width, canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(U.uFade, fade);
    const order = [...bees].sort((a, b) => a.size - b.size);
    for (const pass of [1, 0]) {
      for (const bee of order) {
        const u = unit * bee.size * ratio;
        const bob = Math.sin(t * 2.3 + bee.seed) * 0.07 * u;
        let cx = bee.x * ratio, cy = (H - bee.y) * ratio + bob;
        let half = u * 2.7;
        gl.uniform1f(U.uMode, pass);
        if (pass === 1) {             // the shadow it throws on the frame, down and to the right; a bigger bee flies higher
          cx += u * (0.55 + 0.5 * bee.size); cy -= u * (1.25 + 0.9 * bee.size);
          half = u * 2.4;
          gl.uniform3f(U.uShadow, u * 1.05, 0.20 - 0.05 * bee.size, 0.5);
        }
        gl.uniform2f(U.uCenter, cx, cy);
        gl.uniform1f(U.uScale, u);
        gl.uniformMatrix3fv(U.uRot, false, rotation(bee.yaw + 0.10 * Math.sin(t * 0.9 + bee.seed), bee.pitch, bee.roll + 0.05 * Math.sin(t * 1.7 + bee.seed), 0.20));
        gl.uniform4f(U.uAnim, (frame * 0.6180339 + bee.i * 0.37) % 1, Math.sin(t * 3.1 + bee.seed), Math.sin(t * 5.3 + bee.seed * 3.0) * Math.sin(t * 1.3), Math.sin(t * 4.0 + bee.seed));
        const x0 = Math.max(0, Math.floor(cx - half)), y0 = Math.max(0, Math.floor(cy - half));
        const x1 = Math.min(canvas.width, Math.ceil(cx + half)), y1 = Math.min(canvas.height, Math.ceil(cy + half));
        if (x1 <= x0 || y1 <= y0) continue;
        gl.scissor(x0, y0, x1 - x0, y1 - y0);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    }
  }

  function tick(now) {
    raf = 0;
    const dt = last ? clamp((now - last) / 1000, 0, 0.05) : 0.016;
    if (last && now - last > 34) slow++; else slow = Math.max(0, slow - 1);
    last = now;
    clock += dt; frame++;
    fade = Math.min(1, fade + dt * 1.6);
    step(dt, clock);
    draw(clock);
    if (slow > 40 && quality > 0.5) { quality *= 0.75; slow = 0; layout(); }    // a slow machine gets a softer picture, not a stutter
    run();
  }
  function run() {
    if (raf || paused || !onScreen || document.hidden || reduce.matches) return;
    raf = requestAnimationFrame(tick);
  }
  function stillFrame() {
    if (!layout()) return;
    fade = 1;
    for (let i = 0; i < 30; i++) step(0.03, clock += 0.03);
    draw(clock);
  }

  const area = host.closest('section, header, main') || host;
  area.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    const r = host.getBoundingClientRect();
    pointer = [e.clientX - r.left, e.clientY - r.top];
    pointerAt = clock;
  }, { passive: true });
  area.addEventListener('pointerleave', () => { pointer = null; }, { passive: true });
  new ResizeObserver(() => { if (layout()) { if (reduce.matches || paused) draw(clock); } }).observe(host);
  new IntersectionObserver(es => { onScreen = es[es.length - 1].isIntersecting; last = 0; run(); }, { rootMargin: '80px' }).observe(host);
  document.addEventListener('visibilitychange', () => { last = 0; run(); });
  reduce.addEventListener?.('change', () => { last = 0; reduce.matches ? stillFrame() : run(); });
  // the frame's own pause button (the kit's .loop-pause) holds the bee too
  new MutationObserver(() => {
    const btn = host.querySelector('.loop-pause');
    const p = !!btn && btn.classList.contains('is-paused');
    if (p !== paused) { paused = p; last = 0; run(); }
  }).observe(host, { subtree: true, attributes: true, attributeFilter: ['class'] });
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); raf = 0; canvas.remove(); fallback('lost'); });

  if (layout()) { if (reduce.matches) stillFrame(); else run(); }
  return { canvas, get bees() { return bees; }, draw: () => draw(clock), still: stillFrame };
}

if (typeof document !== 'undefined') {
  const start = () => document.querySelectorAll('[data-bee]').forEach(el => { if (!el.__bee) el.__bee = mount(el) || true; });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
}
