// Nghe Tổ, who analyses a new recording: engine.js in a worker of this browser, or web/server.py where that serves the page.

/** The recording is not at fault: the engine or the server cannot be reached. The message is shown as it is. */
export class Down extends Error {
  name = 'Down';
}

export function start({ D, at, S, server }, { AudioError, analyze, faultOf, parseWav, readModel, sniffRate }) {
  const files = { engineUrl: at(D.files.engine), modelUrl: at(D.files.model) };
  const LANES = server
    ? 2
    : Math.max(1, Math.min(matchMedia('(pointer: coarse)').matches ? 2 : 4, (navigator.hardwareConcurrency || 2) - 1));
  const workers = []; // each { it, jobs }: jobs is what it is busy with
  let lanes = LANES, // how many helpers may be at work; none: this thread does it all
    jobN = 0,
    own = null;
  /** A helper that cannot start, or cannot get the engine: Safari without a network may give it to one and not to the next. The others go on, and no more are started. */
  const drop = (w) => {
    if (!workers.includes(w)) return;
    workers.splice(workers.indexOf(w), 1);
    lanes = workers.length;
    w.it.terminate();
    for (const j of w.jobs.values()) j.reject(new Error('worker'));
    w.jobs.clear();
  };
  function startWorker() {
    const w = { it: new Worker(at(D.files.worker), { type: 'module' }), jobs: new Map() };
    w.it.onmessage = ({ data }) => {
      const job = w.jobs.get(data.id);
      if (!job) return;
      if (data.done) {
        job.onStep?.(data.done, data.all);
        return;
      }
      if (data.error && !data.file) return drop(w); // not the recording's fault
      w.jobs.delete(data.id);
      if (data.error) job.reject(new AudioError(data.error));
      else job.resolve(data.result);
    };
    w.it.onerror = () => drop(w);
    workers.push(w);
    return w;
  }
  /** The worker with the least to do; one more is started while all are busy and the machine has room. */
  function freeWorker() {
    const w = workers.reduce((a, b) => (a && a.jobs.size <= b.jobs.size ? a : b), null);
    if (w ? !w.jobs.size || workers.length >= lanes : !lanes) return w;
    try {
      return startWorker();
    } catch {
      lanes = workers.length;
      return w;
    }
  }
  /** One recording through the engine: in a worker, in another one where that breaks, or on this thread where a browser has none. */
  async function engineRun(samples, rate, options, onStep) {
    for (let w = freeWorker(); w; w = freeWorker()) {
      try {
        return await new Promise((resolve, reject) => {
          const id = ++jobN;
          w.jobs.set(id, { resolve, reject, onStep });
          w.it.postMessage({ id, ...files, samples, rate, options });
        });
      } catch (e) {
        if (e.message !== 'worker') throw e;
      }
    }
    own ??= fetch(files.modelUrl)
      .then((r) => {
        if (!r.ok) throw new Error(`model: ${r.status}`);
        return r.arrayBuffer();
      })
      .then(readModel)
      .catch((e) => {
        own = null; // asked for again with the next recording
        throw e;
      });
    const model = await own;
    try {
      return samples ? analyze(model, samples, rate, options) : null;
    } catch (e) {
      throw faultOf(e);
    }
  }
  /** The engine and its model (1.3 MB) are fetched once the keeper turns to the form, not with the page. */
  let warmed = false;
  function warmUp() {
    if (server || warmed) return;
    warmed = true;
    lanes ||= LANES; // the line may be back since the last try
    engineRun(null).catch(() => {
      warmed = false;
    });
  }

  const Offline = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  /** Samples of a sound file, mono, at the file's own rate. */
  async function decodeBlob(blob) {
    const buffer = await blob.arrayBuffer();
    if (!buffer.byteLength) throw new AudioError('Tệp rỗng.');
    const wav = parseWav(buffer) || (await S.readOgg(buffer).catch(() => null)); // null for a file that neither can read
    if (wav) return wav;
    const own = sniffRate(buffer),
      rate = own >= 8000 && own <= 96000 ? own : 48000;
    try {
      const a = await new Offline(1, 1, rate).decodeAudioData(buffer);
      const mono = new Float32Array(a.length),
        n = a.numberOfChannels;
      for (let c = 0; c < n; c++) {
        const x = a.getChannelData(c);
        for (let i = 0; i < x.length; i++) mono[i] += x[i] / n;
      }
      return { samples: mono, rate: a.sampleRate };
    } catch {
      throw new AudioError('Không đọc được tệp âm thanh. Hãy dùng WAV, FLAC, OGG, MP3 hoặc M4A.');
    }
  }
  /** The engine's spectrogram rows as an image address. */
  function imageOf({ width, height, rgba }) {
    const small = Object.assign(document.createElement('canvas'), { width, height }),
      big = Object.assign(document.createElement('canvas'), { width: 1200, height: 96 });
    small.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rgba), width, height), 0, 0);
    const g = big.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.drawImage(small, 0, 0, 1200, 96);
    return big.toDataURL('image/png');
  }
  /** The server's answer for one recording. A file that only the browser can read goes there as WAV. */
  async function askServer(blob, name, sensors, hour, mark) {
    let file = blob,
      as = name;
    if (!/\.(wav|flac|ogg|mp3)$/i.test(name)) {
      const { samples, rate } = await decodeBlob(blob);
      file = S.wavOf([samples], rate);
      as = `${name}.wav`;
    }
    const fd = new FormData();
    fd.append('file', file, as);
    for (const [k, v] of Object.entries({ ...sensors, hour })) fd.append(k, String(v));
    if (mark != null && Math.abs(mark) <= 20) fd.append('mark', String(mark));
    let r;
    try {
      r = await fetch('api/analyze', { method: 'POST', body: fd });
    } catch {
      throw new Down('Mất kết nối tới máy phân tích. Kiểm tra rồi thử lại.');
    }
    const j = await r.json().catch(() => null);
    if (!r.ok || !j || !j.verdict)
      throw new AudioError(
        typeof j?.detail === 'string' ? j.detail : 'Máy phân tích chưa trả lời được. Thử lại sau ít phút.',
      );
    return j;
  }
  /** The same answer, worked out in this browser. */
  async function askEngine(blob, sensors, mark, onStep) {
    const { samples, rate } = await decodeBlob(blob);
    try {
      return await engineRun(samples, rate, { sensors, mark, keep: true }, onStep);
    } catch (e) {
      if (e instanceof AudioError) throw e;
      own = null; // the model is fetched again at the next try
      throw new Down('Chưa tải được bộ phân tích. Kiểm tra kết nối rồi thử lại.');
    }
  }
  return { LANES, warmUp, imageOf, askServer, askEngine };
}
