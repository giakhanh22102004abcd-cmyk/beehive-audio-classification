// Nghe Tổ, the sounds that stay in this browser and are never sent: of each hive one healthy sound, the latest one and the day's most telling
// one, so that the ear can compare. A hive that a station hears has them there.

const KEPT = ['khoe', 'moi', 'ro'];

export function start({ W, S, server, wall, reason, monitorLocal, byTimeDesc, counting }) {
  const voices = new Map(); // the sounds of this visit, as addresses the player can open
  const shelf = (() => {
    let db = null;
    const open = () =>
      (db ??= new Promise((ok, no) => {
        const r = indexedDB.open('nghe-to-tieng', 1);
        r.onupgradeneeded = () => r.result.createObjectStore('tieng');
        r.onsuccess = () => ok(r.result);
        r.onerror = () => no(r.error);
      }).catch(() => null));
    const run = async (mode, f) => {
      const d = await open();
      if (!d) return null;
      return new Promise((ok) => {
        const q = f(d.transaction('tieng', mode).objectStore('tieng'));
        q.onsuccess = () => ok(q.result ?? null);
        q.onerror = () => ok(null);
      });
    };
    /** A large file is kept as the model hears it, about 8,000 samples a second: a fraction of its room. */
    const small = async (blob) => {
      if (blob.size < 6e6) return blob;
      const { y, rate } = await W.decode(await blob.arrayBuffer());
      return S.wavOf([y], Math.round(rate));
    };
    return {
      put: async (h, kind, x) => {
        const blob = await small(x.blob).catch(() => null);
        return blob && blob.size < 12e6 ? run('readwrite', (s) => s.put({ ...x, blob }, `${h}:${kind}`)) : null;
      },
      get: (h, kind) => run('readonly', (s) => s.get(`${h}:${kind}`)),
      drop: (h, kind) => run('readwrite', (s) => s.delete(`${h}:${kind}`)),
    };
  })();
  /** Where the yard's own station keeps a recording (web/server.py); nothing for a hive of this browser. */
  const atStation = (h, e) =>
    server && h.id.startsWith('tram:') && e?.file
      ? `api/yard/${encodeURIComponent(h.id.slice(5))}/${encodeURIComponent(e.file)}${e.from == null ? '' : `?giay=${e.from}`}`
      : null;
  async function soundsOf(h, e) {
    if (atStation(h, e)) {
      const well = byTimeDesc(h).find((x) => x.mark && x.id !== e.id);
      return { audio: atStation(h, e), well: atStation(h, well) };
    }
    const all = await Promise.all(KEPT.map((kind) => shelf.get(h.id, kind))),
      well = all[0],
      mine = all.find((x) => x?.id === e.id);
    const url = (x) => {
      if (!voices.has(x.id)) voices.set(x.id, URL.createObjectURL(x.blob));
      return voices.get(x.id);
    };
    return { audio: voices.get(e.id) || (mine ? url(mine) : null), well: well && well.id !== e.id ? url(well) : null };
  }
  /**
   * The sounds of many new recordings at once (card.js): of each hive only the three worth keeping. ``got`` holds each new
   * entry's sound by its id.
   */
  async function keepSounds(h, got) {
    const late = byTimeDesc(h).filter((e) => got.has(e.id)),
      put = (kind, e) => e && shelf.put(h.id, kind, { id: e.id, t: e.t, parts: e.parts, blob: got.get(e.id) });
    if (!late.length) return;
    const newest = byTimeDesc(h)[0],
      well = late.filter((e) => e.mark && e.score_raw != null);
    if (well.length) await put('khoe', well[Math.floor(well.length / 2)]);
    if (late[0] === newest) await put('moi', newest);
    const g = bandOf(h),
      day = late.filter((e) => !e.mark && e.parts && wall(e.t) > wall(newest.t) - 24 * 3600e3);
    if (day.length)
      await put(
        'ro',
        day.reduce((a, b) => (b.parts[g] > a.parts[g] ? b : a)),
      );
  }
  /** While a whole card is heard: of the day's sounds only those ``keepSounds`` can still choose stay in memory, the newest and the loudest of every band. */
  function siftSounds(h, got) {
    const day = byTimeDesc(h).filter((e) => !e.mark && got.has(e.id)),
      told = day.filter((e) => e.parts),
      stay = new Set([day[0]?.id]);
    if (told.length)
      told[0].parts.forEach((_, g) => stay.add(told.reduce((a, b) => (b.parts[g] > a.parts[g] ? b : a)).id));
    for (const e of day) if (!stay.has(e.id)) got.delete(e.id);
  }
  /** The band of sound the hive's day rests on most; before there is a day, the one the report found to lead (300-600 Hz). */
  function bandOf(h) {
    const w = monitorLocal(counting(h)).why;
    return w ? reason.top(w) : 2;
  }
  /** Put a new recording's sound on the shelf. The day's most telling one gives way after a day, or to one that says more in the same band. */
  async function keepSound(h, e, blob) {
    const x = { id: e.id, t: e.t, parts: e.parts, blob };
    shelf.put(h.id, 'moi', x);
    if (e.mark) {
      shelf.put(h.id, 'khoe', x);
      return;
    }
    if (!e.parts) return;
    const g = bandOf(h),
      top = await shelf.get(h.id, 'ro');
    if (!(
      top &&
      h.entries.some((q) => q.id === top.id) &&
      top.parts[g] >= e.parts[g] &&
      wall(e.t) - wall(top.t) < 24 * 3600e3
    ))
      shelf.put(h.id, 'ro', x);
  }
  return { KEPT, shelf, voices, atStation, soundsOf, keepSounds, siftSounds, bandOf, keepSound };
}
