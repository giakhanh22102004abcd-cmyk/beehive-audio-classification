// A square code that a phone's camera reads: ISO/IEC 18004, bytes, level M (a seventh of it may be dirty), sizes 1 to 10.
// Written here so that labels can be printed in a yard without a network and without another site learning the hives' names.

/** Of every size: all its bytes, the spare ones of a block, and the blocks' own bytes. */
const SIZES = [
  [26, 10, [16]],
  [44, 16, [28]],
  [70, 26, [44]],
  [100, 18, [32, 32]],
  [134, 24, [43, 43]],
  [172, 16, [27, 27, 27, 27]],
  [196, 18, [31, 31, 31, 31]],
  [242, 22, [38, 38, 39, 39]],
  [292, 22, [36, 36, 36, 37, 37]],
  [346, 26, [43, 43, 43, 43, 44]],
];
const MARKS = [[], [6, 18], [6, 22], [6, 26], [6, 30], [6, 34], [6, 22, 38], [6, 24, 42], [6, 26, 46], [6, 28, 50]]; // where the small squares stand
const MASKS = [
  (x, y) => (x + y) % 2,
  (x, y) => y % 2,
  (x) => x % 3,
  (x, y) => (x + y) % 3,
  (x, y) => ((y >> 1) + Math.floor(x / 3)) % 2,
  (x, y) => ((x * y) % 2) + ((x * y) % 3),
  (x, y) => (((x * y) % 2) + ((x * y) % 3)) % 2,
  (x, y) => (((x + y) % 2) + ((x * y) % 3)) % 2,
];

// ---- numbers of one byte, as the spare bytes are counted
const EXP = new Uint8Array(512),
  LOG = new Uint8Array(256);
for (let i = 0, x = 1; i < 255; i++) {
  EXP[i] = EXP[i + 255] = x;
  LOG[x] = i;
  x = (x << 1) ^ (x > 127 ? 0x11d : 0);
}
const times = (a, b) => (a && b ? EXP[LOG[a] + LOG[b]] : 0);
/** The spare bytes of one block: what is left when it is divided by the product of (x - 2^i). */
function spare(data, n) {
  let by = [1];
  for (let i = 0; i < n; i++) {
    const next = [...by, 0];
    by.forEach((c, k) => {
      next[k + 1] ^= times(c, EXP[i]);
    });
    by = next;
  }
  const rest = [...data, ...Array(n).fill(0)];
  for (let i = 0; i < data.length; i++) {
    const f = rest[i];
    if (f) by.forEach((c, k) => (rest[i + k] ^= times(c, f)));
  }
  return rest.slice(data.length);
}
/** ``value`` with the check bits behind it that ``by`` asks for. */
function checked(value, by, bits) {
  let r = value << bits;
  const top = 31 - Math.clz32(by);
  while (r && 31 - Math.clz32(r) >= top) r ^= by << (31 - Math.clz32(r) - top);
  return (value << bits) | r;
}

function bytesOf(text) {
  const own = new TextEncoder().encode(text),
    size = SIZES.findIndex(([, , blocks], i) => own.length + (i < 9 ? 2 : 3) <= blocks.reduce((a, b) => a + b));
  if (size < 0) throw new Error('too long for a code');
  const [, n, blocks] = SIZES[size],
    room = blocks.reduce((a, b) => a + b),
    bits = [];
  const put = (v, k) => {
    for (let i = k - 1; i >= 0; i--) bits.push((v >> i) & 1);
  };
  put(4, 4);
  put(own.length, size < 9 ? 8 : 16);
  own.forEach((b) => put(b, 8));
  put(0, Math.min(4, room * 8 - bits.length));
  while (bits.length % 8) bits.push(0);
  const data = [];
  for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2));
  for (let i = 0; data.length < room; i++) data.push(i % 2 ? 0x11 : 0xec);
  let from = 0;
  const parts = blocks.map((k) => data.slice(from, (from += k))),
    extra = parts.map((p) => spare(p, n)),
    out = [];
  for (const group of [parts, extra])
    for (let i = 0; i < Math.max(...group.map((g) => g.length)); i++)
      for (const g of group) if (i < g.length) out.push(g[i]);
  return [size + 1, out];
}

/** How hard a pattern is to read: long runs, full squares, what looks like a corner, too dark or too light. */
function unrest(m) {
  const n = m.length;
  let bad = 0,
    dark = 0;
  for (const at of [(i, j) => m[i][j], (i, j) => m[j][i]])
    for (let i = 0; i < n; i++) {
      let run = 1,
        line = '';
      for (let j = 0; j < n; j++) {
        line += at(i, j) ? 1 : 0;
        if (j && at(i, j) === at(i, j - 1)) run++;
        else run = 1;
        if (run === 5) bad += 3;
        else if (run > 5) bad++;
      }
      for (const like of ['10111010000', '00001011101'])
        for (let k = line.indexOf(like); k >= 0; k = line.indexOf(like, k + 1)) bad += 40;
    }
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      dark += m[y][x];
      if (x && y && m[y][x] === m[y - 1][x] && m[y][x] === m[y][x - 1] && m[y][x] === m[y - 1][x - 1]) bad += 3;
    }
  return bad + 10 * Math.floor(Math.abs((dark * 100) / (n * n) - 50) / 5);
}

/** Rows of 0 and 1, 1 for dark. ``mask`` is chosen as the standard says, unless one is asked for. */
export function qr(text, mask = null) {
  const [size, bytes] = bytesOf(text),
    n = 17 + 4 * size,
    m = Array.from({ length: n }, () => Array(n).fill(null)); // null: still free
  const square = (x0, y0, w, dark) => {
    for (let y = Math.max(0, y0); y < Math.min(n, y0 + w); y++)
      for (let x = Math.max(0, x0); x < Math.min(n, x0 + w); x++) m[y][x] = dark;
  };
  for (const [x, y] of [
    [0, 0],
    [n - 7, 0],
    [0, n - 7],
  ]) {
    square(x - 1, y - 1, 9, 0);
    square(x, y, 7, 1);
    square(x + 1, y + 1, 5, 0);
    square(x + 2, y + 2, 3, 1);
  }
  for (const y of MARKS[size - 1])
    for (const x of MARKS[size - 1]) {
      if ((x === 6 && (y === 6 || y === n - 7)) || (y === 6 && x === n - 7)) continue;
      square(x - 2, y - 2, 5, 1);
      square(x - 1, y - 1, 3, 0);
      m[y][x] = 1;
    }
  for (let i = 8; i < n - 8; i++) m[6][i] = m[i][6] = (i + 1) % 2;
  // room for what the code says of itself
  const about = (value) => {
    for (let i = 0; i < 15; i++) {
      const b = (value >> i) & 1;
      if (i < 6) m[i][8] = b;
      else if (i < 8) m[i + 1][8] = b;
      else m[n - 15 + i][8] = b;
      if (i < 8) m[8][n - 1 - i] = b;
      else if (i === 8) m[8][7] = b;
      else m[8][14 - i] = b;
    }
    m[n - 8][8] = 1;
  };
  about(0);
  if (size > 6) {
    const v = checked(size, 0x1f25, 12);
    for (let i = 0; i < 18; i++)
      m[Math.floor(i / 3)][n - 11 + (i % 3)] = m[n - 11 + (i % 3)][Math.floor(i / 3)] = (v >> i) & 1;
  }
  // the bytes go in two columns at a time, up and down, from the right
  const free = m.map((r) => r.map((c) => c === null)),
    places = [];
  for (let right = n - 1, up = true; right > 0; right -= 2, up = !up) {
    if (right === 6) right = 5;
    for (let k = 0; k < n; k++)
      for (const x of [right, right - 1]) if (free[up ? n - 1 - k : k][x]) places.push([x, up ? n - 1 - k : k]);
  }
  places.forEach(([x, y], i) => {
    m[y][x] = i < bytes.length * 8 ? (bytes[i >> 3] >> (7 - (i % 8))) & 1 : 0;
  });
  const flip = (k) => {
    for (const [x, y] of places) if (MASKS[k](x, y) === 0) m[y][x] ^= 1;
    about(checked(k, 0x537, 10) ^ 0x5412); // level M is written as 00
  };
  if (mask === null) {
    let least = Infinity;
    for (let k = 0; k < 8; k++) {
      flip(k);
      const u = unrest(m);
      if (u < least) [least, mask] = [u, k];
      flip(k);
    }
  }
  flip(mask);
  return m;
}

/** The code as one drawing, black on white with the empty border it needs. */
export function drawn(text, label) {
  const m = qr(text),
    n = m.length + 8,
    path = m
      .flatMap((row, y) => {
        const out = [];
        for (let x = 0; x < row.length; x++) {
          if (!row[x]) continue;
          const from = x;
          while (row[x + 1]) x++;
          out.push(`M${from + 4} ${y + 4}h${x - from + 1}v1H${from + 4}z`);
        }
        return out;
      })
      .join('');
  return `<svg viewBox="0 0 ${n} ${n}" role="img" aria-label="${label}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h${n}v${n}H0z"/><path d="${path}"/></svg>`;
}
