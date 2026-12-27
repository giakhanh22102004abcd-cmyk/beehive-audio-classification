// Every sound of the page on every phone. An iPhone before iOS 18.4 plays no Ogg Vorbis: there the file is read here
// (vorbis.wasm, 40 KB, run only then) and handed on as a WAV, which every browser knows.

const OGG = !!document.createElement('audio').canPlayType('audio/ogg; codecs="vorbis"');
let from = '',
  reader = null;
/** Where the reader for Ogg Vorbis lies. */
export const reads = (url) => {
  from = url;
};

/** A WAV file of 16 bits from pieces of sound: numbers from -1 to 1, or already 16-bit ones. */
export function wavOf(chunks, rate) {
  const n = chunks.reduce((a, c) => a + c.length, 0);
  const buf = new DataView(new ArrayBuffer(44 + n * 2));
  const text = (o, s) => {
    for (let i = 0; i < s.length; i++) buf.setUint8(o + i, s.charCodeAt(i));
  };
  text(0, 'RIFF');
  buf.setUint32(4, 36 + n * 2, true);
  text(8, 'WAVEfmt ');
  buf.setUint32(16, 16, true);
  buf.setUint16(20, 1, true);
  buf.setUint16(22, 1, true);
  buf.setUint32(24, rate, true);
  buf.setUint32(28, rate * 2, true);
  buf.setUint16(32, 2, true);
  buf.setUint16(34, 16, true);
  text(36, 'data');
  buf.setUint32(40, n * 2, true);
  let o = 44;
  for (const c of chunks)
    for (let i = 0; i < c.length; i++, o += 2) {
      const s = c instanceof Int16Array ? c[i] / 0x7fff : Math.max(-1, Math.min(1, c[i]));
      buf.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
  return new Blob([buf], { type: 'audio/wav' });
}

/** The samples of an Ogg Vorbis file, all channels mixed into one, where the browser cannot read it itself; null for any other file. */
export async function readOgg(bytes) {
  const b = new Uint8Array(bytes);
  if (OGG || String.fromCharCode(...b.subarray(0, 4)) !== 'OggS') return null;
  reader ??= fetch(from)
    .then((r) => {
      if (!r.ok) throw new Error(`vorbis: ${r.status}`);
      return r.arrayBuffer();
    })
    .then((w) => WebAssembly.compile(w));
  let made;
  try {
    made = await reader;
  } catch (e) {
    reader = null; // fetched again at the next try
    throw e;
  }
  const { exports: x } = await WebAssembly.instantiate(made, { m: Math }), // one instance a file: its memory goes with it
    p = x.room(b.length);
  if (!p) return null;
  new Uint8Array(x.memory.buffer, p, b.length).set(b);
  const rate = x.open(p, b.length),
    pieces = [];
  let n = 0;
  for (let k; rate && (k = x.next()) > 0; n += k) pieces.push(new Float32Array(x.memory.buffer, x.where(), k).slice());
  if (!n) return null;
  const samples = new Float32Array(n);
  let o = 0;
  for (const q of pieces) {
    samples.set(q, o);
    o += q.length;
  }
  return { samples, rate };
}

const made = new Map();
/** The address of a sound this browser can play: the file itself, or a WAV made of it. */
export async function playable(url) {
  if (OGG || !/\.og[ga]([?#]|$)/i.test(url)) return url;
  if (!made.has(url))
    made.set(
      url,
      fetch(url)
        .then((r) => {
          if (!r.ok) throw new Error(`sound: ${r.status}`);
          return r.arrayBuffer();
        })
        .then(readOgg)
        .then((a) => {
          if (!a) throw new Error('sound: not Ogg Vorbis');
          return URL.createObjectURL(wavOf([a.samples], a.rate));
        }),
    );
  try {
    return await made.get(url);
  } catch (e) {
    made.delete(url);
    throw e;
  }
}

/** One voice that passes from sound to sound, each over and over. A phone lets a page play only what a finger has started,
 *  so the tap itself starts both players on a silence, and every later sound is given to one of them. */
export function voice() {
  const two = [new Audio(), new Audio()];
  let on = 0,
    turn = 0,
    timer = 0,
    hush = '';
  const loud = (a, v) => {
    a.volume = v; // an iPhone keeps its own volume and says so by not changing this one
    return Math.abs(a.volume - v) < 0.01;
  };
  return {
    /** Called by the tap, before anything is fetched. */
    wake() {
      hush ||= URL.createObjectURL(wavOf([new Float32Array(800)], 8000));
      for (const a of two) {
        a.loop = true;
        a.src = hush;
        a.play().catch(() => {}); // the sound that follows says what is wrong
      }
    },
    /** Passes to this sound. False when it was stopped, or another sound asked for, in the meantime. */
    async to(url) {
      const mine = ++turn,
        src = await playable(url);
      if (mine !== turn) return false;
      const next = two[1 - on],
        prev = two[on];
      clearInterval(timer);
      next.src = src;
      const fades = loud(next, 0);
      await next.play();
      if (mine !== turn) return false;
      on = 1 - on;
      let v = 0;
      if (!fades) prev.pause();
      else
        timer = setInterval(() => {
          v = Math.min(1, v + 0.08);
          loud(next, v * 0.9);
          loud(prev, (1 - v) * 0.9);
          if (v < 1) return;
          clearInterval(timer);
          prev.pause();
        }, 40);
      return true;
    },
    stop() {
      turn++;
      clearInterval(timer);
      for (const a of two) a.pause();
    },
  };
}
