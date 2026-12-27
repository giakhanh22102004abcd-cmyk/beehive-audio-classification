// The notebook of the keeper's own hives: kept in this browser, thinned as it grows, written to one file and read from it again.
//
// The file has the shape of the station's notebook (so-tram.json, src/beehive/station.py): the hives by 'zone/name', each with
// its entries. So the page also opens a station's notebook, and scripts/field_report.py reads either of the two.

const FIRST_HOME = 'nghe-to:so-to:v2'; // localStorage, where the notebook lay until it outgrew it
export const RECENT = 48; // of a hive the last recordings keep their windows; the older ones the time, the score and its shares
const LONGEST = 40; // letters in a name

// ---------------------------------------------------------------- names
/** Words without accents or case, one space between them: 'Khu_Ong nội' is 'khu ong noi'. */
const plain = (name) =>
  String(name ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/gi, 'd')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
/** Does a hive or its zone say by its name that native bees (Apis cerana) live there? As ``is_native`` in src/beehive/keeper.py. */
export const isNative = (name) => /\bong noi\b/.test(plain(name));
/** Letters and digits alone, without accents or case: 'Tổ số 03', 'To 3' and 'to_3' are one hive. */
export const keyOf = (name) =>
  plain(name)
    .replace(/^to so /, 'to ')
    .replace(/(^|\D)0+(?=\d)/g, '$1')
    .replace(/ /g, '');
const WORD = { '': 'Tổ', to: 'Tổ', hive: 'Tổ', thung: 'Thùng', dan: 'Đàn' };
/** A folder's name as a keeper would write it: 'to_01' is 'Tổ 1', 'khu a1' is 'Khu A1'; any other name, like 'Khu Đồi', stays as it is. */
export function nice(name) {
  const tidy = String(name ?? '')
      .replace(/[_\s]+/g, ' ')
      .trim(),
    key = keyOf(tidy),
    hive = /^(to|hive|thung|dan|)(\d{1,4})$/.exec(key),
    zone = /^khu([a-z]?\d{1,3}|[a-z])$/.exec(key);
  return (hive ? `${WORD[hive[1]]} ${hive[2]}` : zone ? `Khu ${zone[1].toUpperCase()}` : tidy).slice(0, LONGEST);
}
export const sameName = (a, b) => keyOf(nice(a)) === keyOf(nice(b));
/** The highest number a hive of the yard carries: new hives count on from there. */
export const lastNumber = (hives) => Math.max(0, ...hives.map((h) => Number(/(\d+)\D*$/.exec(h.name)?.[1] || 0)));

/** A moment as the clock on this machine's wall shows it: the way a notebook writes its times. */
export const localTime = (ms) => new Date(ms - new Date(ms).getTimezoneOffset() * 60e3).toISOString().slice(0, 16);

// ---------------------------------------------------------------- sound that was pressed
/** Kilobits a second of a recording kept small (MP3, M4A, OGG); null for sound kept whole, and where the notebook does not say. */
export const rateOf = (e) =>
  e.size > 0 && e.dur > 0 && !/\.(wav|flac)$/i.test(e.file || '') ? (e.size * 8) / e.dur / 1000 : null;
const ENOUGH = 128; // below this a lamp may change colour by the file alone (reports/tables/round19_compressed_files.csv)
/** Pressed too hard to be sure of the lamp. Files set to 128 really held 113 to 137 when they were weighed, hence the margin. */
export const pressed = (e) => rateOf(e) != null && rateOf(e) < 0.85 * ENOUGH;
export const KEEP_WHOLE = `Đặt máy ghi lưu tệp WAV, hoặc MP3, M4A từ ${ENOUGH} kbps.`;

// ---------------------------------------------------------------- room
/** All but the last recordings give up what is only needed to look closely at one of them. */
export function thin(h, recent = RECENT) {
  const full = h.entries.filter((e) => e.v);
  if (full.length <= recent) return;
  full.sort((a, b) => (a.t < b.t ? 1 : a.t > b.t ? -1 : 0));
  for (const e of full.slice(recent)) {
    e.st = e.v.status;
    if (e.s?.used) e.s = { used: true, values: e.s.values, notes: [] };
    else delete e.s;
    for (const k of ['v', 'w', 'q', 'm']) delete e[k];
  }
}

let db = null;
const open = () =>
  (db ??= new Promise((ok, no) => {
    const r = indexedDB.open('nghe-to-so', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('so');
    r.onsuccess = () => ok(r.result);
    r.onerror = () => no(r.error);
    setTimeout(() => no(new Error('the store does not answer')), 5000);
  }).catch((e) => {
    db = null; // asked again next time
    throw e;
  }));
const run = (d, mode, f) =>
  new Promise((ok, no) => {
    const tx = d.transaction('so', mode),
      asked = f(tx.objectStore('so'));
    tx.oncomplete = () => ok(asked.map((q) => q.result));
    tx.onabort = tx.onerror = () => no(tx.error);
  });

/** The notebook as it was left: a record for the yard ('trai') and one for every hive ('to:<id>'). */
export async function load() {
  try {
    const [names, things] = await run(await open(), 'readonly', (s) => [s.getAllKeys(), s.getAll()]),
      all = new Map(names.map((k, i) => [k, things[i]])),
      yard = all.get('trai');
    if (yard)
      return {
        hives: yard.order.map((id) => all.get(`to:${id}`)).filter(Boolean),
        current: yard.current,
        backup: yard.backup,
      };
  } catch {
    /* a browser that keeps no such store: the first home serves on */
  }
  try {
    const b = JSON.parse(localStorage.getItem(FIRST_HOME));
    if (b && Array.isArray(b.hives)) return b;
  } catch {
    /* a blocked or broken store: start empty */
  }
  return { hives: [], current: null };
}
/** Write the hives that changed, or all of them when none is named. False when the browser has no room left. */
export async function store(book, ids = null) {
  const here = new Set(book.hives.map((h) => h.id)),
    some = book.hives.filter((h) => !ids || ids.has(h.id));
  for (const recent of [RECENT, 0]) {
    for (const h of some) thin(h, recent);
    try {
      await run(await open(), 'readwrite', (s) => {
        s.put({ order: [...here], current: book.current, backup: book.backup || null }, 'trai');
        for (const h of some) s.put(h, `to:${h.id}`);
        const had = s.getAllKeys();
        had.onsuccess = () => {
          for (const k of had.result) if (k.startsWith('to:') && !here.has(k.slice(3))) s.delete(k);
        };
        return [];
      });
      try {
        localStorage.removeItem(FIRST_HOME);
      } catch {
        /* nothing lies there */
      }
      return true;
    } catch (e) {
      if (e?.name !== 'QuotaExceededError') break;
    }
  }
  try {
    localStorage.setItem(FIRST_HOME, JSON.stringify(book));
    return true;
  } catch {
    return false;
  }
}

// ---------------------------------------------------------------- one file for the whole yard
/** The yard as one file: every recording's time, score and shares, and what was found at every opening. Not the sounds. */
export function pack(hives, { made, model }) {
  const out = {};
  for (const h of hives) {
    const name = [h.zone, h.name]
      .filter(Boolean)
      .map((s) => s.replaceAll('/', ' '))
      .join('/');
    let key = name;
    for (let n = 2; out[key]; n++) key = `${name} (${n})`;
    out[key] = {
      id: h.id,
      ...(h.bee ? { bee: h.bee } : {}),
      entries: h.entries.map((e) => ({
        t: e.t,
        mark: !!e.mark,
        file: e.file || '',
        ...(e.size ? { size: e.size } : {}),
        score_raw: e.score_raw ?? null,
        ...((e.v?.status ?? e.st) ? { status: e.v?.status ?? e.st } : {}),
        ...(e.parts ? { parts: e.parts } : {}),
        ...(e.dur ? { dur: e.dur } : {}),
        ...(number(e.loud) ? { loud: e.loud } : {}),
      })),
      checks: h.checks || [],
    };
  }
  return { app: 'Nghe Tổ', form: 1, made, model, hives: out };
}

const TIME = /^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}/;
/** Is this a day and an hour that there are? A file that was damaged, or changed by hand, may hold the thirtieth of February. */
const real = (t) => {
  if (typeof t !== 'string' || !TIME.test(t)) return false;
  const s = t.slice(0, 16).replace(' ', 'T'),
    x = new Date(`${s}Z`);
  return !Number.isNaN(x.getTime()) && x.toISOString().slice(0, 16) === s;
};
const FOUND = ['queen', 'none', 'cells', 'laying', 'brood', 'mite', 'dead', 'empty', 'unsure']; // as src/beehive/keeper.py names them
/** What a keeper does to a hive besides looking into it (WORKS in keeper.py): after the first three the healthy sound of before is another
 *  colony's or another place's, after the next two the lamp rests for a day. */
export const ANEW = ['moved', 'split', 'joined'],
  RESTS = ['honey', 'drug'];
const WORKS = [...ANEW, ...RESTS, 'requeened'];
const LAMPS = ['alarm', 'watch', 'ok', 'none'],
  ASKED = ['hush', ...LAMPS]; // what an opening answered: a hive that had fallen silent shows red too
const number = (x) => typeof x === 'number' && Number.isFinite(x);
/** One opening of a hive as the file tells it, or null: what was found, the lamp of that moment, the day agreed for another look. */
function opening(c) {
  if (!real(c?.t) || ![...FOUND, ...WORKS].includes(c.found) || !ASKED.includes(c.st)) return null;
  return {
    t: c.t.slice(0, 16),
    found: c.found,
    st: c.st,
    score: number(c.score) ? c.score : null,
    ...(/^\d{4}-\d{2}-\d{2}$/.test(c.again) && real(`${c.again}T00:00`)
      ? { way: Number(c.way) || 0, again: c.again, ask: typeof c.ask === 'string' ? c.ask.slice(0, 200) : '' }
      : {}),
    ...(c.pick ? { pick: 1 } : {}),
    ...(c.well && c.found === 'queen' ? { well: 1 } : {}),
    ...(c.yard && LAMPS.every((k) => number(c.yard[k]))
      ? { yard: Object.fromEntries(LAMPS.map((k) => [k, c.yard[k]])) }
      : {}),
  };
}
// ---- what the openings of a hive say about its lamp: the rules of src/beehive/openings.py, held together by tests/test_in_browser.py
export const isWork = (c) => WORKS.includes(c?.found);
/** The entry whose day counts: the last look into the hive, or a later work that asks for one. Taking honey puts off no appointment. */
export const agreed = (checks = []) => checks.filter((c) => !isWork(c) || c.again).at(-1) || null;
/** An hour after the opening the bees have calmed down: from then on the healthy sound is taken. */
export const settled = (t) => new Date(Date.parse(`${t}Z`) + 3600e3).toISOString().slice(0, 16);
/** Since when a hive's recordings count for its lamp, and the opening with which its healthy sound was begun on the phone; '' for never. */
export function renewed(checks = []) {
  const last = (test) => checks.reduce((a, c) => (test(c) && c.t > a ? c.t : a), ''),
    anew = last((c) => ANEW.includes(c.found)),
    well = last((c) => c.well);
  return well && well >= anew ? { since: settled(well), well } : { since: anew, well: '' };
}
/** The recordings that a hive's lamp rests on: all of them, or those made since it became another colony, or stood in another place. Not one
 *  from tomorrow or later: that recorder's clock is wrong (AHEAD in src/beehive/station.py). */
export function counting(h) {
  const { since } = renewed(h.checks),
    ahead = localTime(Date.now() + 24 * 3600e3);
  return h.entries.filter((e) => e.t >= since && e.t <= ahead);
}
/** Is a recording of that moment one of the healthy sound being taken: from then on, until there are ``hours`` of them? */
export function takes(h, t, hours) {
  const { since, well } = renewed(h.checks);
  return !!well && t >= since && h.entries.filter((e) => e.mark && e.t >= since).length < hours;
}
/** The work that lets a hive's lamp rest now, and until when: { found, t, until }, or null. ``now``: the clock on the wall, as the notebook writes it. */
export function resting(checks = [], hours, now) {
  const last = checks.filter((c) => RESTS.includes(c.found)).at(-1);
  if (!last) return null;
  const until = new Date(Date.parse(`${last.t}Z`) + hours * 3600e3).toISOString().slice(0, 16);
  return now < until ? { found: last.found, t: last.t, until } : null;
}
/** What other phones of the yard have written of a hive joins what this one has. Null where nothing is new. */
export function joined(mine = [], theirs = []) {
  const fresh = theirs.map(opening).filter((c) => c && !mine.some((x) => x.t === c.t && x.found === c.found));
  return fresh.length ? [...mine, ...fresh].sort((a, b) => (a.t < b.t ? -1 : 1)) : null;
}
/** The hives of such a file, or of a station's own notebook; an Error in the keeper's words when it is neither. */
export function unpack(text) {
  let d;
  try {
    d = JSON.parse(text);
  } catch {
    d = null;
  }
  const hives = d?.hives;
  if (!hives || typeof hives !== 'object' || Array.isArray(hives))
    throw new Error('Tệp này không phải sổ của Nghe Tổ. Chọn tệp có tên bắt đầu bằng so-trai hoặc so-tram.');
  return Object.entries(hives)
    .slice(0, 2000)
    .map(([key, h]) => {
      const cut = key.lastIndexOf('/');
      return {
        id: /^h[a-z0-9]{4,24}$/.test(h?.id) ? h.id : null, // a hive of a station gets one of its own
        name: nice(key.slice(cut + 1)) || 'Tổ',
        zone: cut < 0 ? '' : nice(key.slice(0, cut)),
        ...(h?.bee === 'noi' ? { bee: 'noi' } : {}),
        entries: (Array.isArray(h?.entries) ? h.entries : [])
          .filter((e) => real(e?.t) && (e.score_raw == null || number(e.score_raw)))
          .map((e) => ({
            t: e.t.slice(0, 16).replace(' ', 'T'),
            mark: !!e.mark,
            file: String(e.file || '').slice(0, 200),
            ...(number(e.size) ? { size: e.size } : {}),
            score_raw: e.score_raw ?? null,
            ...(typeof e.status === 'string' ? { st: e.status } : {}),
            ...(Array.isArray(e.parts) && e.parts.length === 7 && e.parts.every(number) ? { parts: e.parts } : {}),
            ...(number(e.dur) ? { dur: e.dur } : {}),
            ...(number(e.loud) ? { loud: e.loud } : {}),
          })),
        checks: (Array.isArray(h?.checks) ? h.checks : []).map(opening).filter(Boolean),
      };
    });
}

export const newId = (lead = '') =>
  `${lead}${Date.now().toString(36)}${Math.floor(Math.random() * 36 ** 5)
    .toString(36)
    .padStart(5, '0')}`;
/** Two notes of one recording: the same file at the same time. */
export const sameSound = (a, b) => a.t === b.t && (a.file || '') === (b.file || '');
/** Hives of a file join those of the notebook: the same hive once, its recordings and its openings together. */
export function join(hives, more) {
  const told = { hives: 0, met: 0, entries: 0, checks: 0 };
  for (const m of more) {
    const like = hives.filter((h) => sameName(h.name, m.name)),
      h =
        hives.find((x) => x.id === m.id) ||
        like.find((x) => sameName(x.zone || '', m.zone)) ||
        (like.length === 1 && (!m.zone || !like[0].zone) ? like[0] : null);
    const into = h || {
      id: m.id || newId('h'),
      name: m.name,
      zone: m.zone,
      ...(m.bee ? { bee: m.bee } : {}),
      entries: [],
      checks: [],
    };
    if (h) told.met++;
    else {
      hives.push(into);
      told.hives++;
    }
    const had = new Set(into.entries.map((e) => `${e.t}|${e.file || ''}`));
    for (const e of m.entries) {
      if (had.has(`${e.t}|${e.file}`)) continue;
      into.entries.push({ id: newId(), ...e });
      told.entries++;
    }
    into.checks ??= [];
    for (const c of m.checks) {
      if (into.checks.some((x) => x.t === c.t && x.found === c.found)) continue;
      into.checks.push(c);
      told.checks++;
    }
    into.checks.sort((a, b) => (a.t < b.t ? -1 : 1));
    if (!into.zone && m.zone) into.zone = m.zone;
  }
  return told;
}
