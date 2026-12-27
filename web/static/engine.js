// Nghe Tổ in the browser: the recording never leaves the machine it is on.
//
// A port of src/beehive (audio.resample, audio.split_windows, features.Acoustic, features.clip_vector,
// inference.verdict, inference.HiveAnalyzer.analyze, env.sensor_notes) that runs the shipped model
// from web/static/model/nghe-to.bin, which scripts/09_web_model.py writes from models/nghe_to.
// tests/test_browser_engine.py runs both sides on the same recordings and compares them.
//
// No DOM and no network in this file: it runs in a page, in a worker and in Node.

export const SAMPLE_RATE = 8000;
export const WINDOW_SECONDS = 5;
const WINDOW = SAMPLE_RATE * WINDOW_SECONDS;
const N_FFT = 512,
  HOP = 160,
  BINS = N_FFT / 2 + 1,
  FRAMES = 1 + WINDOW / HOP;
const N_MELS = 64,
  F_MIN = 50,
  F_MAX = 4000,
  N_MFCC = 20,
  TOP_DB = 80,
  EPS = 1e-10;
const REGIONS = [
  [50, 150],
  [150, 300],
  [300, 600],
  [600, 1200],
  [1200, 2400],
  [2400, 4000],
];
const MOD_EDGES = [0.5, 1, 2, 4, 6, 9, 13, 18, 25];
const MIN_SECONDS = 1,
  MAX_SECONDS = 30 * 60,
  HIGHEST_RATE = 400_000, // Hz: no recorder writes more, so a head that says so is damaged
  LOUDEST = 1000, // times full scale: a file of floating numbers may go a little beyond 1, not this far
  SILENT_RMS = 1e-4,
  CLIP_WINDOWS = 12;
export const N_FEATURES = 322;
export const STATE_KEYS = ['queenright', 'queenless', 'rejecting'];

/** The audio cannot be analysed; the message is shown to the user as is. */
export class AudioError extends Error {}

/** What went wrong while a recording was heard, as something to say of that file: whatever it was, the next file is none the worse for it. */
export const faultOf = (e) =>
  e instanceof AudioError ? e : new AudioError(`Máy không chấm được tệp này (${e?.name}: ${e?.message}).`);

/** Is this a recording that can be heard: a rate that a recorder writes, and neither too short nor too long? Asked before any memory is
 *  taken for it, and answered in the words of src/beehive/audio.py. */
export function check(frames, rate) {
  const said = String(rate).replace(/\B(?=(\d{3})+$)/g, '.');
  if (!(rate >= 1 && rate <= HIGHEST_RATE))
    throw new AudioError(`Đầu tệp ghi tần số lấy mẫu ${said} Hz, không máy ghi nào như vậy: tệp bị hỏng.`);
  if (rate < SAMPLE_RATE)
    throw new AudioError(
      `Tệp ghi ở ${said} Hz, thiếu phần tiếng cao mà máy cần. Chỉnh tần số lấy mẫu của máy ghi lên 16 kHz.`,
    );
  if (frames > MAX_SECONDS * rate)
    throw new AudioError(
      `Bản ghi dài ${Math.round(frames / rate / 60)} phút; giới hạn là ${MAX_SECONDS / 60} phút mỗi lần.`,
    );
  if (frames < MIN_SECONDS * rate) throw new AudioError('Bản ghi ngắn hơn 1 giây, chưa đủ để phân tích.');
}

const log10 = Math.log10;
const f32 = Math.fround;

// ------------------------------------------------------------------ reading a WAV file
// Browsers resample while they decode. A WAV is read here instead, sample by sample, so the numbers
// are the ones that Python reads from the same file.
export function parseWav(buffer) {
  const v = new DataView(buffer);
  const tag = (o) => String.fromCharCode(v.getUint8(o), v.getUint8(o + 1), v.getUint8(o + 2), v.getUint8(o + 3));
  if (v.byteLength < 44 || tag(0) !== 'RIFF' || tag(8) !== 'WAVE') return null;
  let fmt = null,
    at = 12;
  while (at + 8 <= v.byteLength) {
    const id = tag(at),
      size = v.getUint32(at + 4, true),
      body = at + 8;
    if (id === 'fmt ') {
      if (size < 16 || body + 16 > v.byteLength) return null; // cut off in the middle of its own head
      fmt = {
        code: v.getUint16(body, true),
        channels: v.getUint16(body + 2, true),
        rate: v.getUint32(body + 4, true),
        bits: v.getUint16(body + 14, true),
      };
      if (fmt.code === 0xfffe && size >= 26 && body + 26 <= v.byteLength) fmt.code = v.getUint16(body + 24, true); // WAVE_FORMAT_EXTENSIBLE
    } else if (id === 'data' && fmt) {
      const bytes = fmt.bits / 8,
        frame = bytes * fmt.channels;
      // a recorder that lost its power had no time to write down how much it had written: then all that is there
      const n = Math.floor(Math.min(size || Infinity, v.byteLength - body) / frame);
      const read =
        fmt.code === 1 && bytes === 1
          ? (o) => (v.getUint8(o) - 128) / 128
          : fmt.code === 1 && bytes === 2
            ? (o) => v.getInt16(o, true) / 32768
            : fmt.code === 1 && bytes === 3
              ? (o) => (v.getUint8(o) | (v.getUint8(o + 1) << 8) | (v.getInt8(o + 2) << 16)) / 8388608
              : fmt.code === 1 && bytes === 4
                ? (o) => v.getInt32(o, true) / 2147483648
                : fmt.code === 3 && bytes === 4
                  ? (o) => v.getFloat32(o, true)
                  : fmt.code === 3 && bytes === 8
                    ? (o) => v.getFloat64(o, true)
                    : null;
      if (!read || !fmt.channels || !fmt.rate) return null;
      const out = new Float32Array(n);
      for (let i = 0, o = body; i < n; i++) {
        let s = 0;
        for (let c = 0; c < fmt.channels; c++, o += bytes) s += read(o);
        out[i] = s / fmt.channels;
      }
      return { samples: out, rate: fmt.rate };
    }
    at = body + size + (size % 2);
  }
  return null;
}

/** The sample rate written in the first bytes of an OGG, FLAC or MP3 file, or null. A page decodes at
 *  that rate, so the browser has no reason to resample. */
export function sniffRate(buffer) {
  const b = new Uint8Array(buffer, 0, Math.min(buffer.byteLength, 65536));
  const is = (o, s) => [...s].every((c, i) => b[o + i] === c.charCodeAt(0));
  if (is(0, 'fLaC') && b.length > 21) return (b[18] << 12) | (b[19] << 4) | (b[20] >> 4);
  if (is(0, 'OggS')) {
    for (let i = 0; i < Math.min(b.length - 16, 200); i++) {
      if (b[i] === 1 && is(i + 1, 'vorbis'))
        return b[i + 12] | (b[i + 13] << 8) | (b[i + 14] << 16) | (b[i + 15] << 24);
      if (is(i, 'OpusHead')) return 48000;
    }
  }
  let at = 0;
  if (is(0, 'ID3')) at = 10 + ((b[6] << 21) | (b[7] << 14) | (b[8] << 7) | b[9]);
  for (let i = at; i < b.length - 3; i++) {
    if (b[i] !== 0xff || (b[i + 1] & 0xe0) !== 0xe0) continue;
    const version = (b[i + 1] >> 3) & 3,
      layer = (b[i + 1] >> 1) & 3,
      rate = (b[i + 2] >> 2) & 3;
    if (version === 1 || layer === 0 || rate === 3) continue;
    return [44100, 48000, 32000][rate] / (version === 3 ? 1 : version === 2 ? 2 : 4);
  }
  return null;
}

// ------------------------------------------------------------------ to 8 kHz: scipy.signal.resample_poly
const gcd = (a, b) => (b ? gcd(b, a % b) : a);
function bessel0(x) {
  let sum = 1,
    term = 1;
  for (let k = 1; k < 60; k++) {
    term *= (x / (2 * k)) ** 2;
    sum += term;
    if (term < sum * 1e-17) break;
  }
  return sum;
}
const filters = new Map();
function lowpass(up, down) {
  // scipy.signal.firwin(2 * 10 * m + 1, 1 / m, window=('kaiser', 5.0)) * up
  const key = `${up}/${down}`;
  if (filters.has(key)) return filters.get(key);
  const m = Math.max(up, down),
    half = 10 * m,
    h = new Float64Array(2 * half + 1),
    i0b = bessel0(5);
  let sum = 0;
  for (let i = 0; i < h.length; i++) {
    const t = i - half,
      a = (Math.PI * t) / m,
      r = t / half;
    h[i] = (((t === 0 ? 1 : Math.sin(a) / a) / m) * bessel0(5 * Math.sqrt(Math.max(0, 1 - r * r)))) / i0b;
    sum += h[i];
  }
  for (let i = 0; i < h.length; i++) h[i] = (h[i] / sum) * up;
  filters.set(key, { h, half });
  return filters.get(key);
}
export function resample(x, rate, target = SAMPLE_RATE) {
  if (rate === target) return x instanceof Float32Array ? x : Float32Array.from(x);
  const g = gcd(rate, target),
    up = target / g,
    down = rate / g;
  const { h, half } = lowpass(up, down);
  const n = Math.ceil((x.length * up) / down),
    out = new Float32Array(n),
    last = x.length - 1;
  for (let m = 0; m < n; m++) {
    const centre = m * down; // the output sample on the up-sampled axis
    const lo = Math.max(0, Math.ceil((centre - half) / up)),
      hi = Math.min(last, Math.floor((centre + half) / up));
    let s = 0;
    for (let k = lo, j = centre - lo * up + half; k <= hi; k++, j -= up) s += x[k] * h[j];
    out[m] = s;
  }
  return out;
}

// ------------------------------------------------------------------ five-second windows
export function windowStarts(n) {
  if (n < MIN_SECONDS * SAMPLE_RATE) return [];
  if (n < WINDOW) return [0];
  const starts = [];
  for (let s = 0; s + WINDOW <= n; s += WINDOW) starts.push(s);
  if (n - (starts[starts.length - 1] + WINDOW) >= MIN_SECONDS * SAMPLE_RATE) starts.push(n - WINDOW); // overlaps the one before
  return starts;
}
function windowAt(y, start) {
  if (y.length >= WINDOW) return y.subarray(start, start + WINDOW);
  const w = new Float32Array(WINDOW);
  for (let i = 0; i < WINDOW; i++) w[i] = y[i % y.length]; // a short piece repeats, so its padding is not silence
  return w;
}

// ------------------------------------------------------------------ the fixed tables of the features
const hann = (n) => Float64Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n)); // periodic, as torch.hann_window
const T = (() => {
  const window = hann(N_FFT),
    cos = new Float64Array(N_FFT / 2),
    sin = new Float64Array(N_FFT / 2),
    rev = new Uint16Array(N_FFT);
  for (let i = 0; i < N_FFT / 2; i++) {
    cos[i] = Math.cos((2 * Math.PI * i) / N_FFT);
    sin[i] = -Math.sin((2 * Math.PI * i) / N_FFT);
  }
  const bits = Math.log2(N_FFT);
  for (let i = 0; i < N_FFT; i++) for (let b = 0; b < bits; b++) if (i & (1 << b)) rev[i] |= 1 << (bits - 1 - b);
  const freqs = Float64Array.from({ length: BINS }, (_, i) => (i * SAMPLE_RATE) / N_FFT);

  // Slaney's mel scale and area-normalised triangles, as torchaudio.functional.melscale_fbanks
  const step = 200 / 3,
    logStep = Math.log(6.4) / 27;
  const toMel = (f) => (f >= 1000 ? 15 + Math.log(f / 1000) / logStep : f / step);
  const toHz = (m) => (m >= 15 ? 1000 * Math.exp(logStep * (m - 15)) : m * step);
  const m0 = toMel(F_MIN),
    m1 = toMel(F_MAX);
  const pts = Array.from({ length: N_MELS + 2 }, (_, i) => toHz(m0 + ((m1 - m0) * i) / (N_MELS + 1)));
  const mel = [];
  for (let b = 0; b < N_MELS; b++) {
    const [a, c, d] = [pts[b], pts[b + 1], pts[b + 2]],
      bins = [],
      w = [];
    for (let k = 0; k < BINS; k++) {
      const v = Math.min((freqs[k] - a) / (c - a), (d - freqs[k]) / (d - c));
      if (v > 0) {
        bins.push(k);
        w.push((v * 2) / (d - a));
      }
    }
    mel.push({ first: bins[0], w: Float64Array.from(w) }); // a triangle covers neighbouring bins
  }
  const dct = Array.from({ length: N_MFCC }, (_, k) =>
    Float64Array.from(
      { length: N_MELS },
      (_, n) => Math.cos((Math.PI / N_MELS) * (n + 0.5) * k) * Math.sqrt(2 / N_MELS) * (k === 0 ? Math.SQRT1_2 : 1),
    ),
  );
  const range = (test) => {
    const r = [];
    for (let k = 0; k < BINS; k++) if (test(freqs[k])) r.push(k);
    return [r[0], r[r.length - 1] + 1];
  };
  const regions = REGIONS.map(([lo, hi]) => range((f) => f >= lo && f < hi));

  // the slow rhythm: a 251-point transform, only at the frequencies the bands use
  const wn = hann(FRAMES),
    mc = new Float64Array(FRAMES),
    ms = new Float64Array(FRAMES);
  for (let i = 0; i < FRAMES; i++) {
    mc[i] = Math.cos((2 * Math.PI * i) / FRAMES);
    ms[i] = Math.sin((2 * Math.PI * i) / FRAMES);
  }
  const rate = SAMPLE_RATE / HOP,
    mods = [];
  for (let b = 0; b + 1 < MOD_EDGES.length; b++) {
    const ks = [];
    for (let k = 0; k <= FRAMES >> 1; k++) {
      const f = (k * rate) / FRAMES;
      if (f >= MOD_EDGES[b] && f < MOD_EDGES[b + 1]) ks.push(k);
    }
    mods.push(ks);
  }
  return {
    window,
    cos,
    sin,
    rev,
    freqs,
    mel,
    dct,
    regions,
    band: range((f) => f >= F_MIN && f <= F_MAX),
    hum: range((f) => f >= 100 && f <= 600),
    wn,
    mc,
    ms,
    mods,
  };
})();

const re = new Float64Array(N_FFT),
  im = new Float64Array(N_FFT);
/** Power spectrum of one frame into ``out`` at ``at``: radix-2, in place, tables ready. */
function framePower(get, out, at) {
  for (let i = 0; i < N_FFT; i++) {
    re[T.rev[i]] = get(i) * T.window[i];
  }
  im.fill(0);
  for (let size = 2; size <= N_FFT; size <<= 1) {
    const half = size >> 1,
      step = N_FFT / size;
    for (let i = 0; i < N_FFT; i += size) {
      for (let j = i, k = 0; j < i + half; j++, k += step) {
        const l = j + half,
          tr = re[l] * T.cos[k] - im[l] * T.sin[k],
          ti = re[l] * T.sin[k] + im[l] * T.cos[k];
        re[l] = re[j] - tr;
        im[l] = im[j] - ti;
        re[j] += tr;
        im[j] += ti;
      }
    }
  }
  for (let k = 0; k < BINS; k++) out[at + k] = re[k] * re[k] + im[k] * im[k];
}

const spec = new Float64Array(FRAMES * BINS),
  db = new Float64Array(FRAMES * N_MELS);
function spectrogram(w) {
  // fills spec (frames x bins) and db (frames x mel bands) for one window
  const half = N_FFT / 2,
    last = WINDOW - 1;
  for (let t = 0; t < FRAMES; t++) {
    const from = t * HOP - half;
    const inside = from >= 0 && from + N_FFT <= WINDOW;
    framePower(
      inside
        ? (i) => w[from + i]
        : (i) => {
            const p = from + i;
            return w[p < 0 ? -p : p > last ? 2 * last - p : p];
          },
      spec,
      t * BINS,
    ); // reflect at the ends
    for (let b = 0; b < N_MELS; b++) {
      const { first, w: tri } = T.mel[b];
      let s = 0;
      for (let i = 0, k = t * BINS + first; i < tri.length; i++, k++) s += spec[k] * tri[i];
      db[t * N_MELS + b] = 10 * log10(Math.max(s, EPS));
    }
  }
}

function quantile(sorted, q) {
  const p = q * (sorted.length - 1),
    lo = Math.floor(p),
    hi = Math.min(lo + 1, sorted.length - 1);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (p - lo);
}

/** The 322 numbers of one window (features.Acoustic). ``keepDb`` receives the window's picture. */
export function windowFeatures(w, keepDb = null) {
  spectrogram(w);
  const out = new Float32Array(N_FEATURES),
    nm = FRAMES * N_MELS;
  let level = 0;
  for (let i = 0; i < nm; i++) level += db[i];
  level /= nm;
  const frameMean = new Float64Array(FRAMES);
  for (let t = 0; t < FRAMES; t++) {
    let s = 0;
    for (let b = 0; b < N_MELS; b++) s += db[t * N_MELS + b];
    frameMean[t] = s / N_MELS;
  }

  let at = 0;
  for (let b = 0; b < N_MELS; b++) {
    // the shape of the spectrum, how much and how fast each band moves
    let mean = 0,
      flux = 0,
      sq = 0;
    for (let t = 0; t < FRAMES; t++) mean += db[t * N_MELS + b] - frameMean[t];
    mean /= FRAMES;
    for (let t = 0; t < FRAMES; t++) {
      sq += (db[t * N_MELS + b] - frameMean[t] - mean) ** 2;
      if (t) flux += Math.abs(db[t * N_MELS + b] - db[(t - 1) * N_MELS + b]);
    }
    out[b] = mean;
    out[N_MELS + b] = Math.sqrt(sq / (FRAMES - 1));
    out[2 * N_MELS + b] = flux / (FRAMES - 1);
  }
  at = 3 * N_MELS;
  const c = new Float64Array(FRAMES);
  for (let k = 0; k < N_MFCC; k++) {
    const row = T.dct[k];
    let mean = 0,
      move = 0,
      sq = 0;
    for (let t = 0; t < FRAMES; t++) {
      let s = 0;
      for (let b = 0; b < N_MELS; b++) s += (db[t * N_MELS + b] - level) * row[b];
      c[t] = s;
      mean += s;
    }
    mean /= FRAMES;
    for (let t = 0; t < FRAMES; t++) {
      sq += (c[t] - mean) ** 2;
      if (t) move += Math.abs(c[t] - c[t - 1]);
    }
    out[at + k] = mean;
    out[at + N_MFCC + k] = Math.sqrt(sq / (FRAMES - 1));
    out[at + 2 * N_MFCC + k] = move / (FRAMES - 1);
  }
  at += 3 * N_MFCC;

  const regSum = new Float64Array(REGIONS.length),
    env = new Float64Array(FRAMES);
  let total = 0;
  T.regions.forEach(([lo, hi], r) => {
    // the rhythm of the loudness in six regions
    let mean = 0;
    for (let t = 0; t < FRAMES; t++) {
      let s = 0;
      for (let k = t * BINS + lo; k < t * BINS + hi; k++) s += spec[k];
      regSum[r] += s;
      env[t] = Math.log(Math.max(s, EPS));
      mean += env[t];
    }
    total += regSum[r];
    mean /= FRAMES;
    for (let t = 0; t < FRAMES; t++) env[t] = (env[t] - mean) * T.wn[t];
    T.mods.forEach((ks, b) => {
      let p = 0;
      for (const k of ks) {
        let a = 0,
          d = 0;
        for (let t = 0, i = 0; t < FRAMES; t++) {
          a += env[t] * T.mc[i];
          d += env[t] * T.ms[i];
          i += k;
          if (i >= FRAMES) i -= FRAMES;
        }
        p += a * a + d * d;
      }
      out[at + r * T.mods.length + b] = Math.log(Math.max(p / ks.length, EPS));
    });
  });
  at += REGIONS.length * T.mods.length;
  total = Math.max(total, EPS);
  for (let r = 0; r < REGIONS.length; r++) out[at + r] = Math.log(Math.max(regSum[r] / total, 1e-8));
  at += REGIONS.length;

  const [b0, b1] = T.band,
    [h0, h1] = T.hum,
    avg = new Float64Array(BINS); // the long-term spectrum
  let sum = 0;
  for (let k = b0; k < b1; k++) {
    let s = 0;
    for (let t = 0; t < FRAMES; t++) s += spec[t * BINS + k];
    avg[k] = s / FRAMES;
    sum += avg[k];
  }
  const pSum = Math.max(sum, EPS);
  let centroid = 0,
    varr = 0,
    skew = 0,
    kurt = 0,
    logs = 0,
    cum = 0,
    r85 = 0,
    r95 = 0,
    peak = h0,
    humSum = 0;
  for (let k = 0; k < BINS; k++) centroid += (avg[k] / pSum) * T.freqs[k];
  for (let k = 0; k < BINS; k++) varr += (avg[k] / pSum) * (T.freqs[k] - centroid) ** 2;
  const spread = Math.sqrt(Math.max(varr, EPS));
  for (let k = 0; k < BINS; k++) {
    const p = avg[k] / pSum,
      z = (T.freqs[k] - centroid) / spread;
    skew += p * z ** 3;
    kurt += p * z ** 4;
    cum += p;
    if (cum < 0.85) r85++;
    if (cum < 0.95) r95++;
  }
  for (let k = b0; k < b1; k++) logs += Math.log(Math.max(avg[k], EPS));
  for (let k = h0; k < h1; k++) {
    humSum += avg[k];
    if (avg[k] > avg[peak]) peak = k;
  }
  let sq = 0,
    top = 0,
    cross = 0;
  for (let i = 0; i < WINDOW; i++) {
    const s = w[i];
    sq += s * s;
    if (Math.abs(s) > top) top = Math.abs(s);
    if (i && s * w[i - 1] < 0) cross++;
  }
  const rms = Math.sqrt(Math.max(sq / WINDOW, EPS));
  const frame = new Float64Array(FRAMES);
  for (let t = 0; t < FRAMES; t++) {
    let s = 0;
    for (let k = 0; k < BINS; k++) s += spec[t * BINS + k];
    frame[t] = 10 * log10(Math.max(s, EPS));
  }
  frame.sort();
  const q10 = quantile(frame, 0.1),
    q50 = quantile(frame, 0.5),
    q90 = quantile(frame, 0.9);
  out.set(
    [
      centroid,
      spread,
      skew,
      kurt,
      Math.exp(logs / (b1 - b0)) / Math.max(sum / (b1 - b0), EPS),
      T.freqs[Math.min(r85, BINS - 1)],
      T.freqs[Math.min(r95, BINS - 1)],
      T.freqs[peak],
      10 * log10(Math.max(avg[peak] / Math.max(humSum / (h1 - h0), EPS), EPS)),
      20 * log10(Math.max(top / rms, EPS)),
      cross / (WINDOW - 1),
      q10 - q50,
      q50 - level,
      q90 - q50,
      q90 - q10,
      level,
    ],
    at,
  );
  if (keepDb) keepDb(db);
  return out;
}

// ------------------------------------------------------------------ the model file
/** Read nghe-to.bin: "NGTO", header length, a JSON header, then the arrays it lists. */
export function readModel(buffer) {
  const v = new DataView(buffer);
  if (v.getUint32(0, false) !== 0x4e47544f) throw new Error('nghe-to.bin: not a model file');
  const size = v.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, size)));
  const TYPES = { f8: Float64Array, f4: Float32Array, i4: Int32Array, u2: Uint16Array, i2: Int16Array, u1: Uint8Array };
  const a = {};
  for (const [name, [type, at, n]] of Object.entries(head.arrays)) a[name] = new TYPES[type](buffer, 8 + size + at, n);
  return { ...head, a };
}

// one row through "fill the gaps, centre, scale" in 32-bit steps, as scikit-learn does it on a float32 matrix
function prepare(x, median, mean, scale) {
  const out = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) {
    const v = Number.isNaN(x[i]) ? f32(median[i]) : x[i];
    out[i] = f32(f32(v - mean[i]) / scale[i]);
  }
  return out;
}

/** P(bees are heard) of one window: 300 boosted trees. */
export function beeProbability(model, features) {
  const a = model.a,
    x = prepare(features, a.bee_median, a.bee_mean, a.bee_scale);
  let s = 0;
  for (let t = 0; t < model.bee_trees; t++) {
    let node = a.bee_root[t];
    while (node >= 0) node = x[a.bee_feature[node]] <= a.bee_threshold[node] ? a.bee_left[node] : a.bee_right[node];
    s += a.bee_value[-node - 1];
  }
  return 1 / (1 + Math.exp(-s));
}

/** What the state model reads of one minute, filled, centred and scaled: the mean of its windows, then their
 *  spread. ``skip`` leaves one window out. */
function minuteOf(model, windows, skip = -1) {
  const a = model.a,
    d = a.columns.length,
    x = new Float32Array(d),
    used = windows.filter((_, i) => i !== skip),
    n = used.length;
  for (let j = 0; j < d; j++) {
    const c = a.columns[j],
      f = c % N_FEATURES;
    let mean = 0,
      sq = 0;
    for (const w of used) mean += w[f];
    mean /= n;
    if (c >= N_FEATURES) {
      for (const w of used) sq += (w[f] - mean) ** 2;
      x[j] = Math.sqrt(sq / n);
    } else x[j] = mean;
  }
  // a column that only holds rounding noise in Python (rule 44) takes its usual value here
  for (const j of model.noise_columns) x[j] = a.median[j];
  return prepare(x, a.median, a.mean, a.scale);
}

/** A linear model and a forest, one vote each: the three state probabilities of one scaled minute. */
function vote(model, z) {
  const a = model.a,
    d = z.length,
    linear = [0, 0, 0];
  for (let k = 0; k < 3; k++) {
    let s = a.intercept[k];
    for (let j = 0; j < d; j++) s += z[j] * a.coef[k * d + j];
    linear[k] = s;
  }
  const top = Math.max(...linear),
    e = linear.map((s) => Math.exp(s - top)),
    es = e[0] + e[1] + e[2];

  let p1 = 0,
    p2 = 0;
  for (let t = 0; t < model.forest_trees; t++) {
    const from = a.node_start[t];
    let node = 0;
    while (node >= 0) {
      const i = from + node;
      node = z[a.feature[i]] <= a.threshold[i] ? a.left[i] : a.right[i];
    }
    const leaf = 2 * (a.leaf_start[t] - node - 1);
    p1 += a.leaf[leaf];
    p2 += a.leaf[leaf + 1];
  }
  p1 /= model.forest_trees * 65535;
  p2 /= model.forest_trees * 65535;
  const forest = [1 - p1 - p2, p1, p2];
  return forest.map((p, k) => (p + e[k] / es) / 2);
}

/** The three queen-state probabilities of one minute. */
export const stateProbabilities = (model, windows) => vote(model, minuteOf(model, windows)).map(f32);

// ------------------------------------------------------------------ why: the same as src/beehive/explain.py
const N_GROUPS = 7; // the six frequency regions, and what reads the whole spectrum at once
/** The reason of one recording: ``parts`` split its score over the groups (Shapley's rule, so base + parts = score_raw),
 *  ``squares`` say what each band of each window adds to its minute. The model itself answers every question again. */
export function why(model, feats, bee, cuts) {
  const total = bee.filter(Boolean).length;
  if (!total) return null;
  const group = model.groups,
    d = group.length,
    all = 2 ** N_GROUPS,
    p = new Float64Array(all),
    squares = feats.map(() => new Array(N_GROUPS).fill(0));
  for (let c = 0; c + 1 < cuts.length; c++) {
    const lo = cuts[c],
      hi = cuts[c + 1],
      heard = bee.slice(lo, hi).filter(Boolean).length,
      minute = feats.slice(lo, hi);
    if (hi === lo) continue;
    const z = minuteOf(model, minute),
      some = new Float32Array(d);
    if (heard)
      for (let k = 0; k < all; k++) {
        for (let j = 0; j < d; j++) some[j] = (k >> group[j]) & 1 ? z[j] : 0; // 0 is the average training minute
        p[k] += (heard / total) * (1 - vote(model, some)[0]);
      }
    if (hi - lo < 2) continue;
    const full = rawScore(1 - vote(model, z)[0]);
    for (let i = lo; i < hi; i++) {
      const without = minuteOf(model, minute, i - lo);
      for (let g = 0; g < N_GROUPS; g++) {
        for (let j = 0; j < d; j++) some[j] = group[j] === g ? without[j] : z[j];
        squares[i][g] = Number(fixed(full - rawScore(1 - vote(model, some)[0]), 3));
      }
    }
  }
  const v = Array.from(p, rawScore),
    fact = [1, 1, 2, 6, 24, 120, 720, 5040],
    parts = [];
  for (let g = 0; g < N_GROUPS; g++) {
    let s = 0;
    for (let k = 0; k < all; k++) {
      if ((k >> g) & 1) continue;
      let n = 0;
      for (let b = k; b; b >>= 1) n += b & 1;
      s += ((fact[n] * fact[N_GROUPS - n - 1]) / fact[N_GROUPS]) * (v[k | (1 << g)] - v[k]);
    }
    parts.push(round4(s));
  }
  return { base: round4(v[0]), parts, squares };
}

// ------------------------------------------------------------------ the verdict of one recording
// Python's f"{x:.4f}" and round(x, 4): to the nearest, an exact tie to the even digit (toFixed takes the larger)
export function fixed(x, digits) {
  const s = Math.abs(x).toFixed(20),
    cut = s.indexOf('.') + digits + 1,
    tie = s[cut] === '5' && /^0*$/.test(s.slice(cut + 1));
  if (!tie) return x.toFixed(digits);
  const down = s.slice(0, digits ? cut : cut - 1),
    odd = Number(down[down.length - 1]) % 2 === 1;
  return `${x < 0 ? '-' : ''}${odd ? (Number(down) + 10 ** -digits).toFixed(digits) : down}`;
}
export const round4 = (x) => Number(fixed(x, 4));
export function rawScore(p) {
  const q = Math.min(Math.max(p, 1e-4), 1 - 1e-4);
  return Math.log(q / (1 - q));
}

export function verdict(pState, pBee, rules, mark = null) {
  const n = pBee.length,
    has = pBee.map((p) => p >= rules.bee_threshold),
    heard = has.filter(Boolean).length;
  const nobee = n ? 1 - heard / n : 1;
  const mean = heard
    ? STATE_KEYS.map((_, k) => pState.reduce((s, p, i) => s + (has[i] ? p[k] : 0), 0) / heard)
    : [NaN, NaN, NaN];
  const pAlarm = heard ? 1 - mean[0] : NaN;
  const judged = n > 0 && nobee < rules.nobee_share,
    own = mark != null;
  const score = !judged ? null : own ? rawScore(pAlarm) - mark : pAlarm;
  const threshold = !judged ? null : own ? rules.own_threshold : rules.alarm_threshold;
  const margin = own ? rules.own_margin : rules.margin;
  const status = !judged ? 'nobee' : score >= threshold ? 'alarm' : 'queenright';
  const close = [];
  if (n < rules.min_windows) close.push('short');
  if (n && Math.abs(nobee - rules.nobee_share) < 0.1) close.push('nobee_share');
  if (judged && Math.abs(score - threshold) < margin) close.push('alarm_threshold');
  if (judged && !own && rules.mark_needed) close.push('no_mark');
  const r = (v) => (v != null && Number.isFinite(v) ? round4(v) : null);
  return {
    status,
    alarm: status === 'alarm',
    lean: judged ? (mean[1] >= mean[2] ? 'queenless' : 'rejecting') : null,
    mode: own ? 'own_mark' : 'absolute',
    p: Object.fromEntries(STATE_KEYS.map((k, i) => [k, r(mean[i])])),
    p_alarm: r(pAlarm),
    score_raw: Number.isFinite(pAlarm) ? round4(rawScore(pAlarm)) : null,
    score: r(score),
    threshold: r(threshold),
    mark: r(mark),
    nobee_share: round4(nobee),
    confident: !close.length,
    close_call: close,
  };
}

// ------------------------------------------------------------------ the sensor readings, in words
const vn = (x, d) => fixed(x, d).replace('.', ',').replace('-', '−');
export function sensorNotes({ hive_temp: ht, hive_humidity: hh, weather_temp: wt } = {}) {
  const ok = (v) => typeof v === 'number' && Number.isFinite(v),
    notes = [];
  const add = (key, level, text) => notes.push({ key, level, text });
  if (ok(ht)) {
    const t = `Nhiệt độ trong tổ ${vn(ht, 1)} °C`;
    if (ht < 25)
      add(
        'hive_temp',
        'warn',
        `${t}, thấp hơn nhiều so với vùng nuôi ấu trùng (32–36 °C). Cảm biến có thể nằm xa cụm ong, hoặc đàn yếu, ít ấu trùng.`,
      );
    else if (ht < 32) add('hive_temp', 'watch', `${t}, hơi thấp so với vùng nuôi ấu trùng (32–36 °C).`);
    else if (ht <= 36) add('hive_temp', 'ok', `${t}, đúng khoảng đàn giữ cho ấu trùng (32–36 °C).`);
    else if (ht <= 38)
      add('hive_temp', 'watch', `${t}, hơi cao. Ong sẽ quạt gió nhiều hơn, tiếng tổ to hơn bình thường.`);
    else add('hive_temp', 'warn', `${t}, quá nóng. Che nắng, mở thêm lối thông gió và cấp nước gần tổ.`);
  }
  if (ok(hh)) {
    const t = `Độ ẩm trong tổ ${vn(hh, 0)}%`;
    if (hh < 40) add('hive_humidity', 'watch', `${t}, khô. Trứng dễ khô nếu kéo dài; đặt nguồn nước gần tổ.`);
    else if (hh <= 80) add('hive_humidity', 'ok', `${t}, trong khoảng thường gặp (40–80%).`);
    else add('hive_humidity', 'warn', `${t}, quá ẩm. Dễ nấm mốc và bệnh ấu trùng; kiểm tra thông gió và nước đọng.`);
  }
  if (ok(ht) && ok(wt)) {
    const gap = ht - wt;
    if (gap < 1 && wt < 30)
      add(
        'temp_gap',
        'watch',
        `${gap >= 0 ? `Trong tổ chỉ ấm hơn ngoài trời ${vn(gap, 1)} °C` : `Trong tổ mát hơn ngoài trời ${vn(-gap, 1)} °C`}. Đàn đang ít giữ nhiệt; nếu kéo dài nhiều ngày, hãy kiểm tra số ấu trùng.`,
      );
    else add('temp_gap', 'ok', `Trong tổ ${gap >= 0 ? 'ấm' : 'mát'} hơn ngoài trời ${vn(Math.abs(gap), 1)} °C.`);
  }
  if (ok(wt) && (wt < 12 || wt > 38))
    add('weather_temp', 'watch', `Ngoài trời ${vn(wt, 1)} °C, ong ít bay; tiếng tổ lúc này khác lúc thời tiết ôn hòa.`);
  return notes;
}

// ------------------------------------------------------------------ the whole recording
/** The spectrogram as RGBA rows, at most ``maxWidth`` wide: every window against its own loudest point. */
function pictureOf(model, columns, maxWidth = 1200) {
  const n = columns.length / N_MELS,
    width = Math.min(n, maxWidth),
    map = model.a.magma,
    rgba = new Uint8ClampedArray(width * N_MELS * 4);
  for (let x = 0; x < width; x++) {
    const a = Math.floor((x * n) / width),
      b = Math.max(a + 1, Math.floor(((x + 1) * n) / width));
    for (let m = 0; m < N_MELS; m++) {
      let s = 0;
      for (let t = a; t < b; t++) s += columns[t * N_MELS + m];
      const c = 3 * Math.round(Math.min(Math.max(s / (b - a) / TOP_DB + 1, 0), 1) * 255),
        o = 4 * ((N_MELS - 1 - m) * width + x);
      rgba[o] = map[c];
      rgba[o + 1] = map[c + 1];
      rgba[o + 2] = map[c + 2];
      rgba[o + 3] = 255;
    }
  }
  return { width, height: N_MELS, rgba };
}

/** What /api/analyze answers for one recording. ``mark`` is the hive's mark or null; ``picture`` holds
 *  RGBA rows here, which the page turns into an image. ``onStep(done, all)`` is called after each window.
 *  ``keep`` adds the sound as the model heard it: 8 kHz, 16 bits, a sixth of what most recorders write. */
export function analyze(model, samples, rate, { sensors = {}, mark = null, onStep = null, keep = false } = {}) {
  check(samples.length, rate);
  for (let i = 0; i < samples.length; i++)
    if (!(Math.abs(samples[i]) <= LOUDEST)) throw new AudioError('Tệp âm thanh chứa giá trị lỗi.'); // neither is one that is no number
  const y = resample(samples, rate),
    seconds = y.length / SAMPLE_RATE,
    rules = model.rules;
  const starts = windowStarts(y.length),
    n = starts.length,
    picture = new Float32Array(n * FRAMES * N_MELS);
  const pState = [],
    pBee = [],
    silent = [],
    loud = [],
    feats = [];
  starts.forEach((s, i) => {
    const w = windowAt(y, s);
    let sq = 0;
    for (let k = 0; k < WINDOW; k++) sq += w[k] * w[k];
    silent.push(Math.sqrt(sq / WINDOW) < SILENT_RMS);
    const x = windowFeatures(w, (d) => {
      let top = -Infinity;
      for (let k = 0; k < d.length; k++) if (d[k] > top) top = d[k];
      for (let k = 0; k < d.length; k++) picture[i * d.length + k] = Math.max(d[k] - top, -TOP_DB);
    });
    pState.push([0, 0, 0]);
    pBee.push(silent[i] ? 0 : f32(beeProbability(model, x)));
    if (!silent[i]) {
      loud.push(i);
      feats.push(x);
    }
    if (onStep) onStep(i + 1, n);
  });
  const cuts = []; // a minute at a time; a tail of less than half a minute joins the minute before it
  for (let i = 0; i < loud.length; i += CLIP_WINDOWS) cuts.push(i);
  if (cuts.length > 1 && loud.length - cuts[cuts.length - 1] < CLIP_WINDOWS / 2) cuts.pop();
  cuts.push(loud.length);
  for (let c = 0; c + 1 < cuts.length; c++) {
    if (cuts[c + 1] === cuts[c]) continue;
    const p = stateProbabilities(model, feats.slice(cuts[c], cuts[c + 1]));
    for (let i = cuts[c]; i < cuts[c + 1]; i++) pState[loud[i]] = p;
  }
  const reason = why(
    model,
    feats,
    loud.map((i) => pBee[i] >= rules.bee_threshold),
    cuts,
  );
  if (reason) {
    const own = reason.squares;
    reason.squares = starts.map((_, i) => own[loud.indexOf(i)] ?? new Array(N_GROUPS).fill(0));
  }
  const windows = starts.map((s, i) => {
    const bee = pBee[i] >= rules.bee_threshold,
      top = pState[i].indexOf(Math.max(...pState[i]));
    return {
      start: Number(fixed(s / SAMPLE_RATE, 2)),
      end: Number(fixed(Math.min(s / SAMPLE_RATE + WINDOW_SECONDS, seconds), 2)),
      label: bee ? STATE_KEYS[top] : 'nobee',
      p: Object.fromEntries(STATE_KEYS.map((k, j) => [k, round4(pState[i][j])])),
      p_bee: round4(pBee[i]),
      sure: (bee ? pState[i][top] >= rules.sure_window : pBee[i] <= 1 - rules.sure_window) || silent[i],
      silent: silent[i],
    };
  });
  const v = verdict(pState, pBee, rules, mark),
    info = model.states[v.status];
  const loudness = loudnessOf(feats, silent);
  const note = v.close_call.includes('no_mark') ? model.notes.no_mark : v.confident ? '' : model.notes.unsure;
  const counts = Object.fromEntries(
    [...STATE_KEYS, 'nobee'].map((k) => [k, windows.filter((w) => w.label === k).length]),
  );
  const values = Object.fromEntries(
    Object.entries(sensors).filter(([k, x]) => k !== 'hour' && typeof x === 'number' && Number.isFinite(x)),
  );
  return {
    loudness,
    duration_s: Number(fixed(seconds, 2)),
    n_windows: n,
    window_seconds: WINDOW_SECONDS,
    source_sample_rate: rate,
    verdict: {
      ...v,
      counts,
      title: info.label,
      meaning: info.meaning,
      action: info.action,
      note,
      unsure_share: round4(windows.filter((w) => !w.sure).length / n),
    },
    mark: { used: mark != null, source: mark != null ? 'number' : null, value: v.mark },
    sensors: { used: Object.keys(values).length > 0, values, notes: sensorNotes(values) },
    windows,
    why: reason,
    picture: pictureOf(model, picture),
    ...(keep ? { sound: Int16Array.from(y, (v) => Math.max(-32768, Math.min(32767, Math.round(v * 32767)))) } : {}),
  };
}

// ------------------------------------------------------------------ a hive that has fallen silent (src/beehive/hush.py)
const HUM = [2, 15], // of the 64 Mel bands those between 150 and 600 Hz: the wing beat and its second harmonic
  FLOOR = -100; // dB: a window without any signal
const median = (a) => {
  const s = [...a].sort((x, y) => x - y),
    k = s.length >> 1;
  return s.length % 2 ? s[k] : (s[k - 1] + s[k]) / 2;
};
/** Loudness of the hum in one recording, dB: the median over its windows, so that a car or a bird does not count. */
function loudnessOf(feats, silent) {
  const own = feats.map((x) => {
    let s = 0;
    for (let i = HUM[0]; i < HUM[1]; i++) s += x[i];
    return x[N_FEATURES - 1] + s / (HUM[1] - HUM[0]);
  });
  for (const quiet of silent) if (quiet) own.push(FLOOR);
  return Number(fixed(median(own), 2));
}
/** Has the hive fallen silent? Its last recordings, ``rule.in_a_row`` of them or more, all lie ``rule.db`` or more below its healthy sound:
 *  since when, how many, by how many dB; otherwise null. A healthy recording taken since then ends it. */
export function hushed(entries, rule) {
  const rows = [];
  for (const e of entries || []) {
    const t = wall(e?.t);
    if (typeof e?.loud === 'number' && Number.isFinite(e.loud) && !Number.isNaN(t)) rows.push([t, e.loud, !!e.mark]);
  }
  rows.sort((a, b) => a[0] - b[0]);
  const healthy = rows.filter((r) => r[2]).map((r) => r[1]);
  if (healthy.length < rule.healthy) return null;
  const own = median(healthy),
    run = [];
  for (let i = rows.length - 1; i >= 0 && !rows[i][2] && rows[i][1] <= own - rule.db; i--) run.push(rows[i]);
  if (run.length < rule.in_a_row) return null;
  return {
    since: iso(run.at(-1)[0]),
    recordings: run.length,
    softer: Number(fixed(own - median(run.map((r) => r[1])), 1)),
  };
}

// ------------------------------------------------------------------ the verdict of a day
// A notebook time is what the keeper's clock said: kept as "YYYY-MM-DDTHH:MM" and compared as such,
// the way monitor() in src/beehive/inference.py drops the zone without converting.
const pad2 = (n) => String(n).padStart(2, '0');
const T_RE = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(\.\d+)?)?)?/;
export function wall(iso) {
  const m = T_RE.exec(String(iso ?? ''));
  if (!m) return NaN;
  const ms =
    Date.UTC(+m[1], m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0)) + (m[7] ? Math.round(+m[7] * 1000) : 0);
  const d = new Date(ms);
  return d.getUTCMonth() === m[2] - 1 && d.getUTCDate() === +m[3] && d.getUTCHours() === +(m[4] || 0) ? ms : NaN;
}
export function iso(ms) {
  const d = new Date(ms);
  return `${d.getUTCFullYear()}-${pad2(d.getUTCMonth() + 1)}-${pad2(d.getUTCDate())}T${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`;
}

// numpy's pairwise sum (np.mean of a float array), so a daily mean has the same last bit
function npSum(a, lo = 0, n = a.length) {
  if (n < 8) {
    let s = 0;
    for (let i = lo; i < lo + n; i++) s += a[i];
    return s;
  }
  if (n <= 128) {
    const r = [a[lo], a[lo + 1], a[lo + 2], a[lo + 3], a[lo + 4], a[lo + 5], a[lo + 6], a[lo + 7]];
    let i = 8;
    for (; i < n - (n % 8); i += 8) for (let j = 0; j < 8; j++) r[j] += a[lo + i + j];
    let s = r[0] + r[1] + (r[2] + r[3]) + (r[4] + r[5] + (r[6] + r[7]));
    for (; i < n; i++) s += a[lo + i];
    return s;
  }
  let n2 = Math.floor(n / 2);
  n2 -= n2 % 8;
  return npSum(a, lo, n2) + npSum(a, lo + n2, n - n2);
}
export const npMean = (a) => npSum(a) / a.length;

/** The seven shares a notebook entry carries, or null for one written before they existed. */
const partsOf = (v) =>
  Array.isArray(v) && v.length === N_GROUPS && v.every((x) => typeof x === 'number' && Number.isFinite(x)) ? v : null;

/** The verdict of one hive over a day (inference.monitor): same order of operations, same sums, same
 *  rounding. ``texts`` is the title and the advice of every status. */
export function monitor(entries, rules, texts = {}) {
  const rows = [];
  for (const e of entries || []) {
    if (!e || e.t == null || e.score_raw == null) continue;
    const t = wall(e.t);
    const z =
      typeof e.score_raw === 'number'
        ? e.score_raw
        : typeof e.score_raw === 'string' && e.score_raw.trim()
          ? Number(e.score_raw)
          : NaN;
    if (Number.isNaN(t) || !Number.isFinite(z)) continue;
    rows.push([t, z, !!e.mark, partsOf(e.parts)]);
  }
  rows.sort((a, b) => a[0] - b[0]); // stable, like Python's sort on the time alone
  const marks = rows.filter((r) => r[2]).map((r) => r[1]);
  const healthy = rows.filter((r) => r[2]).map((r) => r[3]);
  const later = rows.filter((r) => !r[2]);
  const hours = Number(rules.monitor_hours) * 3600e3;
  const alarmLine = Number(rules.monitor_threshold);
  const watchLine = rules.monitor_watch != null ? Math.min(Number(rules.monitor_watch), alarmLine) : alarmLine;
  const level = (mean) => (mean >= alarmLine ? 'alarm' : mean >= watchLine ? 'watch' : 'queenright');
  const out = {
    status: 'need_mark',
    alarm: false,
    mark: null,
    mark_recordings: marks.length,
    score: null,
    threshold: round4(alarmLine),
    watch_threshold: round4(watchLine),
    hours: Number(rules.monitor_hours),
    recordings: 0,
    from: null,
    to: null,
    confident: false,
    close_call: [],
    why: null,
    series: [],
  };
  if (marks.length) {
    const mark = npMean(marks);
    out.mark = round4(mark);
    out.status = 'need_recordings';
    let from = 0; // the first recording of the day that ends with this one
    later.forEach(([t, z], i) => {
      while (later[from][0] <= t - hours) from++;
      const day = [];
      for (let k = from; k <= i; k++) day.push(later[k][1] - mark);
      const mean = npMean(day);
      out.series.push({
        t: iso(t),
        score: round4(z - mark),
        day: round4(mean),
        recordings: day.length,
        level: level(mean),
      });
    });
    if (later.length) {
      const last = out.series[out.series.length - 1];
      const lastT = later[later.length - 1][0];
      const day = later.filter((r) => r[0] > lastT - hours),
        dayTimes = day.map((r) => r[0]);
      if (day.every((r) => r[3]) && healthy.every(Boolean))
        out.why = Array.from({ length: N_GROUPS }, (_, g) =>
          round4(npMean(day.map((r) => r[3][g])) - npMean(healthy.map((v) => v[g]))),
        );
      const close = [];
      if (marks.length < rules.mark_min_recordings) close.push('few_marks');
      if (last.recordings < rules.monitor_min_recordings) close.push('few_recordings');
      if (Math.min(Math.abs(last.day - alarmLine), Math.abs(last.day - watchLine)) < rules.monitor_margin)
        close.push('alarm_threshold');
      Object.assign(out, {
        status: last.level,
        alarm: last.level === 'alarm',
        score: last.day,
        recordings: last.recordings,
        from: iso(dayTimes[0]),
        to: iso(dayTimes[dayTimes.length - 1]),
        confident: !close.length,
        close_call: close,
      });
    }
  }
  return Object.assign(out, texts[out.status]);
}
