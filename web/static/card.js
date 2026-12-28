// A whole memory card at once. From the folders the page reads which hive in which zone, from the file names when; it shows
// what it understood, then hears every recording while the lamps of the yard come on one after another. Here too: a yard set
// up in one go, what was done to one hive or to all of them, and the notebook put into one file and taken out again (book.js).
//
// Folders and names are read by the rules of the yard's station (src/beehive/station.py): a folder for every hive, the hives
// of a zone in the folder of that zone, the healthy sound in a folder 'khoe'. field.js starts this file and hands over the rest.

const SOUND = /\.(wav|flac|ogg|oga|opus|mp3|m4a|aac|mp4|webm)$/i,
  WAV = /\.wav$/i;
const STAMP = /(20\d\d)[-_.]?(\d\d)[-_.]?(\d\d)[ T_-]*(\d\d)[-_:.h]?(\d\d)/;
const WELL = /^(tieng)?(luc)?(to)?(con|dang|ro)?khoe$|^healthy$/; // keyOf() of the folder that holds a hive's healthy sound
const NOISE =
  /^(20\d\d|\d{6}|\d{8}|data|dcim|rec|record(s|ing|ings)?|audio|sounds?|voices?|music|mono|stereo|private|folder\d*|ste\d*|zoom\d*|tascam\d*|newfolder|untitled|noname|card|sdcard|thenho|ghiam|thuam|banghi)$/; // folders a recorder makes by itself
const MOST = 200000, // files of one card: forty hives and a month of hours are 28,800
  HEAVY = 80e6, // bytes: a compressed file past this opens to more sound than a phone can hold
  LONG = 30 * 60, // seconds the engine hears in one go (engine.js)
  PIECE = 5 * 60, // of a longer WAV file: the first five minutes of every hour, about as much as the measurements had
  LEAST = 60, // and nothing shorter than this at its end
  HOUR = 3600e3;

/** A count as it is written here: 28.800. */
const dots = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '.');

// ---------------------------------------------------------------- when
const iso = (x) => x.toISOString().slice(0, 16);
const stem = (name) => name.replace(/\.[^.]*$/, '');
/** When a recording was made, from its name (20261226_060000, 2026-12-26 06h00, ...); null for a name without a time. */
export function stampOf(name) {
  const m = STAMP.exec(stem(name));
  if (!m) return null;
  const [y, mo, d, h, mi] = m.slice(1).map(Number),
    x = new Date(Date.UTC(y, mo - 1, d, h, mi));
  return x.getUTCMonth() === mo - 1 && x.getUTCDate() === d && x.getUTCHours() === h && x.getUTCMinutes() === mi
    ? iso(x)
    : null;
}
/** How many minutes east of Greenwich a recorder's clock stands, as an AudioMoth writes it into its files; null when a file does not say. */
export function clockOf(head) {
  const m = /Recorded at [\d:]+ [\d/]+ \(UTC(?:([+-])(\d{1,2})(?::?(\d{2}))?)?\)/.exec(head);
  return m ? (m[1] === '-' ? -1 : 1) * (Number(m[2] || 0) * 60 + Number(m[3] || 0)) : null;
}

// ---------------------------------------------------------------- a long WAV file
/** Where the sound of a WAV file begins and how long it lasts, from its first bytes; null when it is not one. */
export function headOf(buffer, size) {
  const v = new DataView(buffer),
    tag = (o) => String.fromCharCode(v.getUint8(o), v.getUint8(o + 1), v.getUint8(o + 2), v.getUint8(o + 3));
  if (v.byteLength < 44 || tag(0) !== 'RIFF' || tag(8) !== 'WAVE') return null;
  let form = null;
  for (let at = 12; at + 8 <= v.byteLength;) {
    const id = tag(at),
      n = v.getUint32(at + 4, true),
      body = at + 8;
    if (id === 'fmt ' && n >= 16 && body + 16 <= v.byteLength) form = new Uint8Array(buffer.slice(body, body + n));
    if (id === 'data' && form) {
      const f = new DataView(form.buffer),
        rate = f.getUint32(4, true),
        frame = f.getUint16(12, true);
      if (rate < 8000 || rate > 400_000 || !frame) return null; // the engine says what is wrong with it, once and not for every hour it claims
      return { form, rate, frame, body, seconds: Math.floor(Math.min(n || Infinity, size - body) / frame) / rate };
    }
    at = body + n + (n % 2);
  }
  return null;
}
/** What a file says before its sound is opened: when it was recorded, how that is known, and the head of a WAV file. */
export async function aboutOf(file, { localTime }) {
  const named = stampOf(file.name),
    out = { t: named, how: named ? 'name' : 'file', head: null };
  if (WAV.test(file.name)) {
    const start = await file.slice(0, 65536).arrayBuffer(),
      east = named ? clockOf(new TextDecoder('latin1').decode(start.slice(0, 1024))) : null;
    if (east != null) out.t = localTime(Date.parse(`${named}:00Z`) - east * 60e3); // a recorder that keeps Greenwich time
    out.head = headOf(start, file.size);
  }
  return { ...out, long: (out.head?.seconds || 0) > LONG };
}
/** The pieces of a long file that are heard: where each begins, and its length, in seconds. */
export function piecesOf(seconds) {
  const out = [];
  for (let s = 0; s + LEAST <= seconds; s += 3600) out.push([s, Math.min(PIECE, seconds - s)]);
  return out;
}
/** ``seconds`` of a WAV file from ``from`` on, as a file of its own; the rest is never read. */
export function cut(file, head, from, seconds) {
  const a = head.body + Math.round(from * head.rate) * head.frame,
    n = Math.round(seconds * head.rate) * head.frame,
    top = new DataView(new ArrayBuffer(28 + head.form.length)),
    text = (o, s) => [...s].forEach((c, i) => top.setUint8(o + i, c.charCodeAt(0)));
  text(0, 'RIFF');
  top.setUint32(4, 20 + head.form.length + n, true);
  text(8, 'WAVEfmt ');
  top.setUint32(16, head.form.length, true);
  head.form.forEach((b, i) => top.setUint8(20 + i, b));
  text(20 + head.form.length, 'data');
  top.setUint32(24 + head.form.length, n, true);
  return new Blob([top, file.slice(a, a + n)], { type: 'audio/wav' });
}

// ---------------------------------------------------------------- whose
/** What a path on the card says: the zone and the hive its folders name ('' where they do not), and whether that hive was well. */
export function placeOf(path, hives, { keyOf, nice, sameName }, loose = false) {
  const folders = path.split('/').filter(Boolean),
    file = folders.pop(),
    [root = '', ...rest] = folders,
    below = rest.filter((f) => !NOISE.test(keyOf(f)));
  let mark = false;
  const well = (f) => WELL.test(keyOf(f ?? ''));
  if (well(below.at(-1))) {
    mark = true;
    below.pop();
  }
  const isHive = (f) =>
      !!f && !NOISE.test(keyOf(f)) && (/^Tổ \d+$/.test(nice(f)) || hives.some((h) => sameName(h.name, f))),
    isZone = (f) => /^Khu /.test(nice(f)) || hives.some((h) => h.zone && sameName(h.zone, f));
  let hive = below.at(-1) || '',
    zone = below.at(-2) || (hive && isZone(root) ? root : '');
  if (!hive) {
    // the files lie in the chosen folder itself: a hive's own one, by its name, or because several were dropped side by side
    if (well(root)) mark = true;
    else if (isHive(root) || (loose && root && !NOISE.test(keyOf(root)))) hive = root;
    else {
      const m = STAMP.exec(stem(file)),
        lead = m ? file.slice(0, m.index).replace(/[\s_.-]+$/, '') : ''; // 'To4_20261226_0600.wav'
      if (lead && lead.length <= 24 && !NOISE.test(keyOf(lead)) && (isHive(lead) || /[a-z]{3}/i.test(lead)))
        hive = lead;
      if (hive && isZone(root)) zone = root;
    }
  }
  return { hive: hive && nice(hive), zone: zone && nice(zone), mark };
}
/**
 * The files of a card hive by hive. ``items``: { path, name, size, t, how: 'name' | 'file' }. A hive the notebook knows keeps
 * its id; files whose hive cannot be told stand in groups of their own (``ask``). Recordings the notebook has are counted, not
 * listed; files whose clock only says when they were copied are set apart (``blurred``). ``to``: the hive all of them are of,
 * when the keeper has said so.
 */
const noteOf = (x) => `${x.t}|${x.name}|${x.size}`;
export function sortCard(items, hives, B, to = null) {
  const { keyOf, sameName } = B,
    roots = new Set(items.map((x) => x.path.split('/').filter(Boolean)).map((p) => (p.length > 1 ? p[0] : ''))),
    groups = new Map(),
    had = new Map(),
    of = (h) => {
      if (!had.has(h.id)) had.set(h.id, new Set(h.entries.map((e) => `${e.t}|${e.file || ''}`)));
      return had.get(h.id);
    };
  for (const x of items) {
    const { hive, zone, mark } = to
        ? { hive: to.name, zone: '', mark: false }
        : placeOf(x.path, hives, B, roots.size > 1),
      like = hive ? hives.filter((h) => sameName(h.name, hive)) : [],
      there = like.find((h) => sameName(h.zone || '', zone)),
      loose = like.filter((h) => !zone || !h.zone),
      known = to || there || (loose.length === 1 ? loose[0] : null),
      unsure = !known && !zone && like.length > 1, // 'Tổ 1' of which zone?
      ask = !hive || unsure,
      folder = x.path.split('/').filter(Boolean).slice(0, -1).join(' › '),
      key = known ? `=${known.id}` : ask ? `?${folder}` : `+${keyOf(zone)}/${keyOf(hive)}`;
    if (!groups.has(key))
      groups.set(key, {
        id: known?.id ?? null,
        name: known?.name ?? hive,
        zone: known?.zone || zone,
        ask,
        folder,
        twin: !known && !ask && like.length === 1 ? like[0].id : null, // it may only have been moved
        items: [],
        had: 0,
        bad: 0,
        blurred: [],
        seen: new Set(),
      });
    const g = groups.get(key),
      note = `${x.t}|${x.name}`;
    if (g.seen.has(note) || (known && of(known).has(note))) {
      g.had++;
      continue;
    }
    if (known?.bad?.includes(noteOf(x))) {
      g.bad++;
      continue;
    }
    g.seen.add(note);
    g.items.push({ ...x, mark });
  }
  const out = [...groups.values()];
  for (const g of out) {
    delete g.seen;
    const vague = g.items.filter((x) => x.how === 'file'),
      times = vague.map((x) => Date.parse(`${x.t}Z`));
    if (vague.length > 2 && Math.max(...times) - Math.min(...times) < vague.length * 90e3) {
      g.blurred = vague;
      g.items = g.items.filter((x) => x.how !== 'file');
    }
    g.items.sort((a, b) => (a.t < b.t ? -1 : a.t > b.t ? 1 : 0));
  }
  // zone after zone as the yard's own list has them, new ones after; what has to be asked comes last
  const order = (a, b) => a.localeCompare(b, 'vi', { numeric: true }),
    turn = [...new Set(hives.map((h) => keyOf(h.zone || '')))],
    at = (g) => (turn.indexOf(keyOf(g.zone)) + turn.length + 1) % (turn.length + 1);
  return out.sort((a, b) => a.ask - b.ask || at(a) - at(b) || order(a.zone, b.zone) || order(a.name, b.name));
}

/** The end of a card, hive by hive as the list of the day has them: [group, lamp, words]. */
const SUM = [
  ['hush', 'alarm', 'gần như im tiếng, ra xem ngay'],
  ['due', 'alarm', 'tới hẹn xem lại'],
  ['alarm', 'alarm', 'cần mở ra xem'],
  ['deaf', 'watch', 'máy không nghe được, ra xem'],
  ['watch', 'watch', 'cần ghi âm thêm'],
  ['wait', 'none', 'chờ ngày hẹn'],
  ['ok', 'ok', 'chưa cần mở'],
  ['rest', 'none', 'vừa bị xáo động, đèn nghỉ một ngày'],
  ['native', 'none', 'ong nội, mở theo lịch'],
  ['none', 'none', 'chưa sáng đèn: thiếu bản ghi hoặc thiếu tiếng lúc khỏe'],
];

// ---------------------------------------------------------------- the panel in the yard's card
export function start(app) {
  const { B, R, $, $$, esc, stamp, wall, pad2 } = app,
    local = B.localTime,
    today = $('[data-today]'),
    box = $('[data-card]');
  let stage = '',
    plan = null, // what the card holds, hive by hive
    going = null, // the hearing under way
    zones = [], // the lines of a yard about to be set up
    bee = ''; // and the kind of bee in it: 'noi', native bees
  const sum = (list, f) => list.reduce((n, x) => n + f(x), 0),
    first = (t) => t.charAt(0).toUpperCase() + t.slice(1),
    place = (g) => `<b>${esc(g.name)}</b>${g.zone ? ` · ${esc(g.zone)}` : ''}`,
    top = (title, back = '') =>
      `<div class="fd-card__head"><h3 tabindex="-1">${title}</h3>${back}<button type="button" class="hv-btn hv-btn--sm" data-card-close>Đóng</button></div>`;
  function show(next, html) {
    const same = stage === next;
    stage = next;
    box.hidden = !next;
    today.toggleAttribute('data-carding', !!next);
    box.innerHTML = html || '';
    if (!next || same) return;
    box.scrollTop = 0;
    $('h3', box).focus({ preventScroll: true });
    const b = today.querySelector('.fd-board').getBoundingClientRect();
    if (b.top < 0 || b.top > innerHeight - 200) today.querySelector('.fd-board').scrollIntoView({ block: 'start' });
  }
  const close = () => {
    if (going) going.stop = true;
    plan = null;
    show('');
    app.redraw();
  };

  // ---- a yard set up in one go
  const own = () => app.hives().filter((h) => !h.trial), // the yard to try things in does not count as his
    zonesOf = (hives) => [...new Set(hives.map((h) => h.zone))].filter(Boolean),
    zonesNow = () => zonesOf(own());
  function setup() {
    const here = zonesNow();
    bee = own().at(-1)?.bee || '';
    zones = here.length
      ? [[here.at(-1), 1]]
      : own().length
        ? [['', 1]]
        : [
            ['Khu A', 8],
            ['Khu B', 8],
          ];
    drawSetup();
  }
  /** What the button and the line above it say as the numbers change. */
  function countSetup() {
    const n = sum(zones, ([, k]) => k),
      from = B.lastNumber(own()) + 1;
    $('[data-setup-go]', box).textContent = `${own().length ? 'Thêm' : 'Lập trại'} ${n} tổ`;
    $('[data-setup-say]', box).textContent = `${n > 1 ? `Tổ ${from} đến Tổ ${from + n - 1}` : `Tổ ${from}`}.`;
  }
  function drawSetup() {
    show(
      'setup',
      `${top(own().length ? 'Thêm tổ' : 'Lập trại')}
      <form class="fd-setup" data-setup novalidate>
        <ul>${zones
          .map(
            ([z, k], i) =>
              `<li><label><span>Khu</span><input class="hv-in" type="text" value="${esc(z)}" maxlength="30" placeholder="không chia khu" autocomplete="off" data-setup-zone="${i}"></label><label><span>Số tổ</span><input class="hv-in" type="number" inputmode="numeric" min="1" max="300" value="${k}" data-setup-n="${i}"></label>${zones.length > 1 ? `<button type="button" class="hv-btn hv-btn--sm" data-setup-drop="${i}" aria-label="Bỏ ${esc(z || 'dòng này')}">Bỏ</button>` : ''}</li>`,
          )
          .join('')}</ul>
        <button type="button" class="fd-link" data-setup-more>Thêm một khu</button>
        <label class="fd-setup__bee"><span>Giống ong</span><select class="hv-in" data-setup-bee><option value="">Ong ngoại</option><option value="noi"${bee ? ' selected' : ''}>Ong nội</option></select></label>
        <p class="hv-hint" data-setup-native${bee ? '' : ' hidden'}><b>Ong nội:</b> trang không thắp đèn xanh, vàng, đỏ, vì máy học từ ong ngoại. Trang vẫn giữ sổ, nhắc lịch mở và báo khi tổ gần như im tiếng.</p>
        <p class="hv-hint">Tên khu là tên người ở trại vẫn gọi: Khu A, bờ ao, dãy trên. Tổ được đánh số nối tiếp: <b data-setup-say></b> Đổi tên từng tổ ở mục <a href="#so-to">Sổ tổ</a>.</p>
        <div class="fd-card__do"><button type="submit" class="hv-btn hv-btn--go" data-setup-go></button></div>
      </form>`,
    );
    countSetup();
  }
  function build() {
    const list = [];
    let k = B.lastNumber(own());
    for (const [z, n] of zones)
      for (let i = 0; i < n; i++) list.push({ name: `Tổ ${++k}`, zone: z.trim() ? B.nice(z) : '', bee });
    if (!list.length) return;
    const fresh = !own().length;
    app.dropTrial();
    app.addHives(list);
    show(
      'built',
      `${top(fresh ? `Trại đã có ${list.length} tổ` : `Đã thêm ${list.length} tổ`)}
      <ol class="fd-next"><li>Đặt máy ghi vào từng thùng. <a href="#dat-may">Xem ba bước</a></li><li>Ghi tiếng lúc tổ khỏe: vừa mở ra, thấy chúa và trứng mới.</li><li>Rút thẻ nhớ ở hộp ngoài vách, đưa cả thẻ vào đây một lần.</li></ol>
      <div class="fd-card__do"><button type="button" class="hv-btn hv-btn--go" data-card-open="pick">Đưa bản ghi vào</button><button type="button" class="hv-btn" data-card-close>Để sau</button></div>`,
    );
  }

  // ---- what was done to a hive, to a zone or to the whole yard: honey, medicine, a new queen, a move, a split (WORKS in src/beehive/keeper.py)
  let whose = '', // 'khu:<zone>', 'to:<id>', or '' for all of them
    what = '';
  const theirs = () =>
      app
        .hives()
        .filter(
          (h) => !whose || (whose.startsWith('khu:') ? (h.zone || '') === whose.slice(4) : h.id === whose.slice(3)),
        ),
    named = (h) => `${esc(h.name)}${h.zone ? `, ${esc(h.zone.replace(/^Khu /, 'khu '))}` : ''}`,
    inDays = (n) => {
      const d = new Date();
      d.setDate(d.getDate() + n);
      return `${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}`;
    };
  function work() {
    const all = app.hives(),
      zones_ = zonesOf(all),
      some = theirs(),
      w = app.works[what],
      option = (v, t) => `<option value="${esc(v)}"${v === whose ? ' selected' : ''}>${t}</option>`;
    show(
      'work',
      `${top('Vừa làm gì với tổ?')}
      <label class="fd-work"><span>Làm cho</span><select class="hv-in" data-work-who>${option('', all.length > 1 ? `Cả trại, ${all.length} tổ` : named(all[0]))}${
        zones_.length > 1
          ? zones_.map((z) => option(`khu:${z}`, `${esc(z)}, ${all.filter((h) => h.zone === z).length} tổ`)).join('')
          : ''
      }${all.length > 1 ? `<optgroup label="Một tổ">${all.map((h) => option(`to:${h.id}`, named(h))).join('')}</optgroup>` : ''}</select></label>
      <div class="fd-finds" role="group" aria-label="Việc vừa làm">${Object.entries(app.works)
        .map(
          ([k, x]) =>
            `<button type="button" class="hv-btn" data-work="${k}" aria-pressed="${k === what}">${x.button}</button>`,
        )
        .join('')}</div>
      ${
        w
          ? `<dl class="fd-means"><div><dt>Từ giờ</dt><dd>${w.lamp}</dd></div><div><dt>Để ý</dt><dd>${w.how}</dd></div>${w.days ? `<div><dt>Hẹn ${inDays(w.days)}</dt><dd>${w.ask}</dd></div>` : ''}</dl>
      <div class="fd-card__do"><button type="button" class="hv-btn hv-btn--go" data-work-go>${w.anew ? 'Thôi dùng tiếng khỏe cũ, ghi cho' : 'Ghi cho'} ${some.length > 1 ? `${some.length} tổ` : named(some[0])}</button></div>`
          : '<p class="hv-hint">Quay mật, dời trại, chia đàn đều làm tiếng của tổ đổi. Ghi vào đây thì đèn không báo nhầm, và tới ngày trang nhắc mở xem.</p>'
      }`,
    );
  }
  function worked() {
    const some = theirs(),
      w = app.works[what],
      until = new Date(Date.now() + app.rest * HOUR);
    app.did(some, what);
    show(
      'worked',
      `${top('Đã ghi vào sổ')}
      <p><b>${some.length > 1 ? `${some.length} tổ` : named(some[0])}</b> vừa ${w.told}.</p>
      <p>${
        w.days
          ? `Tới ngày <b>${inDays(w.days)}</b>, ${some.length > 1 ? 'các tổ này' : 'tổ này'} nằm trên cùng danh sách: ${w.ask}${w.anew ? ' Thấy chúa hoặc trứng mới thì bấm “Lưu, lấy tiếng khỏe từ giờ”, không phải chép tệp nào.' : ''}`
          : `Từ <b>${pad2(until.getHours())}:${pad2(until.getMinutes())} ngày ${pad2(until.getDate())}/${pad2(until.getMonth() + 1)}</b> đèn sáng lại. Tổ nào im tiếng thì vẫn báo ngay.`
      }</p>
      <div class="fd-card__do"><button type="button" class="hv-btn hv-btn--go" data-card-close>Xem trại hôm nay</button></div>`,
    );
  }

  // ---- the card: chosen, dropped, understood
  function pick() {
    show(
      'pick',
      `${top('Đưa bản ghi vào')}
      <div class="fd-drop"><p>Thả thư mục của thẻ nhớ vào đây, hoặc</p><div><button type="button" class="hv-btn hv-btn--go" data-card-folder>Chọn cả thư mục</button><button type="button" class="hv-btn" data-card-files>Chọn nhiều tệp</button></div></div>
      <dl class="fd-means"><div><dt>Tổ nào</dt><dd>Đọc từ tên thư mục: <b>Khu A › Tổ 1</b></dd></div><div><dt>Ghi lúc nào</dt><dd>Đọc từ tên tệp, như <b>20261226_060000.wav</b>. Tên không có giờ thì lấy giờ của tệp.</dd></div><div><dt>Tiếng lúc khỏe</dt><dd>Để trong thư mục con tên <b>khoe</b>, hoặc đánh dấu ở bước sau.</dd></div></dl>
      <p class="hv-hint">Tệp đã có trong sổ thì bỏ qua, nên lần nào cũng cứ đưa cả thẻ. ${app.server ? 'Tiếng được gửi tới máy chủ đang chạy trang này để nghe.' : 'Tiếng được nghe ngay trong máy này, không gửi đi đâu.'}</p>`,
    );
  }
  const inputs = {};
  /** The browser's own window for choosing files; ``f`` gets the list. */
  function ask(kind, f) {
    if (!inputs[kind]) {
      const i = (inputs[kind] = Object.assign(document.createElement('input'), {
        type: 'file',
        multiple: kind !== 'book',
        hidden: true,
      }));
      if (kind === 'folder') i.webkitdirectory = true;
      if (kind === 'files') i.accept = 'audio/*,.wav,.flac,.ogg,.oga,.opus,.mp3,.m4a,.aac,.mp4,.webm';
      if (kind === 'book') i.accept = '.json,application/json';
      i.setAttribute('aria-hidden', 'true');
      i.tabIndex = -1;
      document.body.append(i);
      i.addEventListener('change', () => {
        const got = [...i.files];
        i.value = '';
        if (got.length) i.then(got);
      });
    }
    inputs[kind].then = f;
    inputs[kind].click();
  }
  /** The files of folders that were dropped on the card, with their paths. */
  async function dropped(items) {
    const out = [],
      walk = async (e, path) => {
        if (out.length >= MOST) return;
        if (e.isFile) {
          const file = await new Promise((ok, no) => e.file(ok, no)).catch(() => null);
          if (file) out.push({ file, path: path + e.name });
          return;
        }
        const r = e.createReader();
        for (;;) {
          const some = await new Promise((ok, no) => r.readEntries(ok, no)).catch(() => []);
          if (!some.length) return;
          for (const x of some) await walk(x, `${path}${e.name}/`);
        }
      };
    for (const e of items) await walk(e, '');
    return out;
  }
  const withPath = (list) => list.map((file) => ({ file, path: file.webkitRelativePath || file.name }));

  /** Read what the names and the first bytes say; no sound is opened yet. ``to`` is the hive the keeper already named. */
  async function take(list, to = null) {
    app.own();
    show(
      'read',
      `${top('Đưa bản ghi vào')}<p class="hv-hint" role="status">Đang đọc tên tệp… <span data-read></span></p>`,
    );
    const every = list.filter((x) => SOUND.test(x.path) && !/(^|\/)\./.test(x.path)),
      sounds = every.slice(0, MOST),
      odd = list.length - every.length,
      items = [],
      fault = [];
    let k = 0;
    const read = async () => {
      while (k < sounds.length) {
        const { file, path } = sounds[k++],
          empty = !file.size;
        if (k % 1000 === 0 && stage === 'read')
          $('[data-read]', box).textContent = `${dots(k)} trên ${dots(sounds.length)}`;
        if (empty || (!WAV.test(file.name) && file.size > HEAVY)) {
          fault.push([path, empty ? 'tệp rỗng' : 'tệp nén dài quá, hãy cắt ngắn hơn 30 phút hoặc ghi bằng WAV']);
          continue;
        }
        const { t, how, head, long } = await aboutOf(file, B),
          // how long it sounds; of a file whose head does not say, a guess from its size
          seconds = head?.seconds ?? Math.min(LONG, file.size / (/\.flac$/i.test(file.name) ? 50e3 : 16e3)),
          x = { file, path, name: file.name, size: file.size, t: t ?? local(file.lastModified), how, seconds };
        if (!long) {
          items.push(x);
          continue;
        }
        // a recorder that never stops: a piece of every hour
        const begin = Date.parse(`${t ?? local(file.lastModified - head.seconds * 1000)}Z`);
        for (const [s, n] of piecesOf(head.seconds))
          items.push({
            ...x,
            t: iso(new Date(begin + s * 1000)),
            how: 'name',
            seconds: n,
            blob: () => cut(file, head, s, n),
          });
      }
    };
    await Promise.all([read(), read(), read(), read()]);
    if (stage !== 'read') return; // closed meanwhile
    if (!items.length) {
      show(
        'pick',
        `${top('Đưa bản ghi vào')}<p class="hv-msg" data-kind="warn" role="status">Không thấy bản ghi nào trong ${list.length} tệp đã chọn. Cần tệp WAV, FLAC, OGG, MP3 hoặc M4A.</p><div class="fd-card__do"><button type="button" class="hv-btn hv-btn--go" data-card-open="pick">Chọn lại</button></div>`,
      );
      return;
    }
    if (every.length > MOST)
      fault.push([`${dots(every.length - MOST)} bản ghi`, `một lần trang nhận ${dots(MOST)} bản; hãy chọn từng khu`]);
    plan = { groups: sortCard(items, own(), B, to), odd, fault };
    for (const g of plan.groups) begun(g);
    check();
  }

  /** Where the keeper has begun a hive's healthy sound from his phone, the first recordings after that are it (openings.counted). */
  function begun(g) {
    const h = hiveOf(g),
      { since: from, well } = B.renewed(h?.checks);
    if (!well) return;
    const left = R.mark_hours - h.entries.filter((e) => e.mark && e.t >= from).length;
    for (const x of g.items.filter((q) => q.t >= from).slice(0, Math.max(0, left))) x.mark = true;
  }

  // ---- what the page understood, before anything is heard
  const hiveOf = (g) => own().find((h) => h.id === (g.ask ? g.to : g.id)),
    /** The recordings of a group that its hive does not have yet. */
    news = (g) => {
      if (!(g.ask || g.moved) || !hiveOf(g)) return g.items;
      const had = new Set(hiveOf(g).entries.map((e) => `${e.t}|${e.file || ''}`));
      return g.items.filter((x) => !had.has(`${x.t}|${x.name}`));
    },
    marksOf = (g) => hiveOf(g)?.entries.filter((e) => e.mark).length || 0,
    lacks = (g) => (!g.ask || !!g.to) && marksOf(g) + news(g).filter((x) => x.mark).length < R.mark_min_recordings,
    canStart = (g) => lacks(g) && news(g).length >= R.mark_min_recordings,
    ready = () => plan.groups.filter((g) => (!g.ask || g.to) && news(g).length),
    span = (list) => {
      const t = list.map((x) => x.t).sort();
      return t.length ? `${stamp(t[0])}${t.length > 1 ? ` đến ${stamp(t.at(-1))}` : ''}` : '';
    },
    /** How long hearing them takes: so many seconds for every minute of sound. */
    takes = (some) => {
      const s = ((sum(some, (x) => x.seconds) / 60) * (app.touch ? 1.6 : 0.5)) / app.lanes();
      return s < 50
        ? 'chưa tới một phút'
        : s < 5400
          ? `chừng ${Math.max(1, Math.round(s / 60))} phút`
          : `chừng ${Math.round(s / 3600)} giờ`;
    },
    /** A hive's new recordings: the healthy ones marked, and ``now`` on those its lamp of today rests on, the healthy sound and the last day. */
    reckon = (g, some, entries) => {
      const every = [...some, ...entries].map((x) => wall(x.t)),
        // what the published numbers rest on too: the first hours of a hive known to be in order
        well = g.well ? every.reduce((a, b) => Math.min(a, b), Infinity) + R.mark_hours * HOUR : -Infinity,
        last = every.reduce((a, b) => Math.max(a, b), 0);
      return {
        well,
        last,
        mine: some.map((x) => {
          const mark = x.mark || wall(x.t) < well;
          return { ...x, mark, now: mark || wall(x.t) > last - 24 * HOUR };
        }),
      };
    };
  function check() {
    const list = ready(),
      n = sum(list, (g) => news(g).length),
      lost = sum(
        plan.groups.filter((g) => g.ask && !g.to),
        (g) => g.items.length,
      ),
      need = plan.groups.filter(canStart),
      known = sum(plan.groups, (g) => g.had + g.items.length - news(g).length),
      bad = sum(plan.groups, (g) => g.bad),
      blurred = plan.groups.flatMap((g) => g.blurred),
      filed = sum(list, (g) => news(g).filter((x) => x.how === 'file').length),
      late = list.flatMap(news).filter((x) => wall(x.t) > Date.now() + 26 * HOUR).length,
      skipped = [
        known && `${known} bản đã có trong sổ`,
        bad && `${bad} tệp hỏng, lần trước đã không nghe được`,
        plan.odd && `${plan.odd} tệp không phải tiếng`,
        ...plan.fault.map(([path, why]) => `${path}: ${why}`),
        blurred.length &&
          `${blurred.length} tệp không rõ ghi lúc nào: tên không có giờ, còn giờ của tệp là lúc chép. Đặt lại tên kiểu 20261226_060000.wav, hoặc đưa thẳng từ thẻ nhớ`,
      ].filter(Boolean);
    const mine = list.flatMap((g) => reckon(g, news(g), hiveOf(g)?.entries || []).mine),
      before = mine.filter((x) => !x.now),
      time =
        before.length && before.length < mine.length
          ? `Đèn hôm nay sáng sau ${takes(mine.filter((x) => x.now))}. Những ngày trước nghe sau, mất ${takes(before)}, dừng lúc nào cũng được.`
          : `Mất ${takes(mine)}, cứ để trang mở.`;
    const start_ = (g, i) =>
      !lacks(g)
        ? ''
        : canStart(g)
          ? `<label class="hv-check"><input type="checkbox" data-card-well="${i}"${g.well ? ' checked' : ''}><span>Tổ này khỏe lúc bắt đầu ghi</span></label>`
          : '<p class="fd-row__how">Chưa có tiếng lúc khỏe, đèn sẽ chưa sáng.</p>';
    const row = (g, i) => {
      const some = news(g),
        well = some.filter((x) => x.mark).length;
      if (!g.items.length) return '';
      if (g.ask)
        return `<li class="fd-card__row"><p class="fd-row__name"><b>Của tổ nào?</b></p><p class="fd-row__how">${g.items.length} bản${g.folder ? ` trong “${esc(g.folder)}”` : ''}, ${span(g.items)}</p><select class="hv-in" data-card-to="${i}" aria-label="Những bản này của tổ nào"><option value="">Chưa chọn thì bỏ qua</option>${own()
          .map(
            (h) =>
              `<option value="${esc(h.id)}"${g.to === h.id ? ' selected' : ''}>${esc(h.name)}${h.zone ? `, ${esc(h.zone)}` : ''}</option>`,
          )
          .join('')}<option value="+"${g.to === '+' ? ' selected' : ''}>Tổ mới</option></select>${start_(g, i)}</li>`;
      const twin = !g.id && own().find((h) => h.id === g.twin);
      return `<li class="fd-card__row"><p class="fd-row__name">${place(g)}${g.id ? '' : ' <em>tổ mới</em>'}${twin ? ` <button type="button" class="fd-link" data-card-twin="${i}">Là ${esc(twin.name)} ở ${esc(twin.zone || 'chỗ chưa chia khu')}, vừa dời?</button>` : ''}</p><p class="fd-row__how">${some.length} bản, ${span(some)}${well ? `; ${well} bản lúc khỏe` : marksOf(g) ? '; đã có tiếng lúc khỏe' : ''}</p>${start_(g, i)}</li>`;
    };
    show(
      'check',
      `${top(n ? `${dots(n)} bản ghi của ${list.length} tổ` : lost ? `${lost} bản ghi` : 'Không có bản ghi mới')}
      ${lost ? `<p class="fd-card__ask"><b>${lost} bản chưa rõ của tổ nào.</b> Tên thư mục và tên tệp không nói. Chọn tổ ở dưới.</p>` : ''}
      ${need.length ? `<p class="fd-card__ask"><b>Tổ nào khỏe lúc bắt đầu ghi?</b> Đánh dấu khi đủ hai điều: đã mở ra thấy chúa và trứng mới; suốt ${R.mark_hours} giờ đầu trời khô, không có máy nổ hay loa chạy gần. Máy lấy ${R.mark_hours} giờ ấy làm tiếng lúc khỏe để so. Chưa chắc thì để trống.${need.length > 2 ? ` <button type="button" class="fd-link" data-card-all>${need.every((g) => g.well) ? 'Bỏ hết dấu' : 'Đánh dấu cả trại'}</button>` : ''}</p>` : ''}
      ${late ? `<p class="hv-msg" data-kind="warn">${late} bản ghi có giờ ở tương lai. Xem lại đồng hồ của máy ghi.</p>` : ''}
      <ul>${plan.groups.map(row).join('')}</ul>
      ${filed ? `<p class="hv-hint">${filed} tệp không có giờ trong tên: lấy giờ của tệp.</p>` : ''}
      ${skipped.length ? `<details class="fd-card__skip"><summary>Bỏ qua ${known + bad + plan.odd + plan.fault.length + blurred.length} tệp</summary><ul>${skipped.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}
      <div class="fd-card__do">${n ? `<button type="button" class="hv-btn hv-btn--go" data-card-run>Nghe ${dots(n)} bản ghi</button>` : ''}<button type="button" class="hv-btn" data-card-open="pick">Chọn lại</button></div>
      ${n ? `<p class="hv-hint">${time}</p>` : ''}`,
    );
  }

  // ---- every recording heard: first what the lamps of today rest on, in every hive; then the days before, which tell since when
  async function run() {
    const list = ready();
    // a hive the notebook does not know yet gets its page first
    const fresh = list.filter((g) => (g.ask ? g.to === '+' : !g.id));
    app.dropTrial();
    let k = Math.max(B.lastNumber(app.hives()), ...fresh.map((g) => Number(/(\d+)$/.exec(g.name)?.[1] || 0)));
    const born = app.addHives(fresh.map((g) => ({ name: g.ask ? `Tổ ${++k}` : g.name, zone: g.zone }))),
      made = new Map(fresh.map((g, i) => [g, born[i]]));

    const jobs = [],
      touched = [];
    for (const g of list) {
      const h = made.get(g) || hiveOf(g),
        some = made.has(g) ? g.items : news(g);
      if (g.moved) h.zone = g.zone; // its notebook goes along, as at the station
      const { well, mine } = reckon(g, some, h.entries);
      for (const e of h.entries) if (wall(e.t) < well) e.mark = true;
      const turn = {
        h,
        left: mine.length,
        need: mine.filter((x) => x.now).length,
        marks: [],
        got: new Map(),
        heard: [],
      };
      touched.push(turn);
      for (const x of mine.filter((q) => q.mark).concat(mine.filter((q) => !q.mark))) jobs.push({ x, turn });
    }
    const past = jobs.filter(({ x }) => !x.now).sort((a, b) => (a.x.t < b.x.t ? 1 : -1)); // the nearest day first
    jobs.splice(0, jobs.length, ...jobs.filter(({ x }) => x.now), ...past);
    let need = jobs.length - past.length;
    const all = jobs.length,
      t0 = performance.now(),
      me = (going = { stop: false }),
      faults = [];
    let done = 0,
      next = 0,
      broken = false;
    show(
      'run',
      `<div class="fd-card__head"><h3 tabindex="-1">Đang nghe</h3><button type="button" class="hv-btn hv-btn--sm" data-card-stop>Dừng</button></div>
      <p class="fd-card__n"><b data-n>0</b> trên ${dots(all)} bản ghi</p>
      <div class="fd-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${all}" aria-valuenow="0" aria-label="Số bản ghi đã nghe"><i style="--w:0%"></i></div>
      <p class="hv-hint" data-now>Bản đầu tiên mất vài giây.</p>
      <ul class="fd-card__done" data-lamps aria-label="Đèn hôm nay của những tổ đã nghe xong"></ul>`,
    );
    const step = (turn) => {
      done++;
      if (stage !== 'run') return;
      $('[data-n]', box).textContent = dots(done);
      const bar = $('.fd-bar', box);
      bar.setAttribute('aria-valuenow', done);
      bar.firstElementChild.style.setProperty('--w', `${((done / all) * 100).toFixed(1)}%`);
      const left = ((performance.now() - t0) / done) * (all - done);
      if (!need && past.length && !box.querySelector('[data-past]')) {
        $('h3', box).textContent = 'Đèn hôm nay đã đủ';
        $('.fd-card__n', box).insertAdjacentHTML(
          'beforebegin',
          '<p data-past>Đang nghe tiếp những ngày trước, để biết tổ kêu lạ từ bao giờ. Không cần chờ: bấm Dừng lúc nào cũng được.</p>',
        );
      }
      $('[data-now]', box).textContent =
        `${turn.h.name}${turn.h.zone ? `, ${turn.h.zone}` : ''}. ${done < 6 ? '' : left < 50e3 ? 'Còn chưa tới một phút.' : `Còn chừng ${Math.round(left / 60e3)} phút.`}`;
    };
    const light = navigator.wakeLock?.request('screen').catch(() => null); // the phone stays awake meanwhile
    const lane = async () => {
      while (next < jobs.length && !me.stop && !broken) {
        const { x, turn } = jobs[next++];
        const work = (async () => {
          if (!x.mark) await Promise.all(turn.marks); // the healthy sound first: the rest is measured against it
          const { entry, sound } = await app.hear(turn.h, x.blob ? x.blob() : x.file, {
            t: x.t,
            mark: x.mark,
            file: x.name,
            size: x.size,
          });
          turn.h.entries.push(entry);
          turn.heard.push(entry);
          if (x.now) {
            turn.got.set(entry.id, sound); // the ear needs no other
            app.siftSounds(turn.h, turn.got);
          }
        })();
        if (x.mark) turn.marks.push(work.catch(() => {}));
        try {
          await work;
        } catch (e) {
          if (e.name === 'Down') broken = true;
          else {
            faults.push([x.path, e.message]);
            turn.h.bad = [...(turn.h.bad || []), noteOf(x)].slice(-200); // not offered again with the next card
          }
        }
        turn.left--;
        if (x.now) need--;
        step(turn);
        if (x.now && !--turn.need) {
          app.keepSounds(turn.h, turn.got);
          turn.got = null;
          await app.save(turn.h); // its lamp comes on in the yard
          const lamps = stage === 'run' && $('[data-lamps]', box);
          if (lamps)
            lamps.insertAdjacentHTML(
              'beforeend',
              `<li class="fd-chip" data-st="${app.stateOf(turn.h).state}"><i class="fd-lamp"></i>${esc(turn.h.name)}</li>`,
            );
        } else if (!turn.need && turn.left % 24 === 0) app.save(turn.h); // the days before, a day at a time
      }
    };
    await Promise.all(Array.from({ length: app.lanes() }, lane));
    light?.then((l) => l?.release());
    going = null;
    for (const turn of touched)
      if (turn.got) {
        if (turn.got.size) app.keepSounds(turn.h, turn.got);
        turn.got = null;
      }
    const kept = await app.save();
    app.settle(touched.map((t) => t.h));
    if (stage !== 'run') return; // closed on the way: what was heard stays in the notebook
    const groups = touched.map(({ h }) => app.groupOf(h)),
      heard = done - faults.length,
      words = [
        ...SUM.map(([group, lamp, told]) => {
          const n = groups.filter((g) => g === group).length;
          return n && `<li data-st="${lamp}"><i class="fd-lamp"></i><b>${n} tổ</b> ${told}</li>`;
        }),
      ].filter(Boolean);
    // what would make these lamps surer: longer recordings, and files that are not pressed so hard
    const got = touched.flatMap((t) => t.heard),
      length = got.map((e) => e.dur || 0).sort((a, b) => a - b)[got.length >> 1] || 0,
      hard = touched.filter((t) => t.heard.some(B.pressed)),
      surer = [
        length > 0 &&
          length < 110 &&
          `Bản ghi chỉ dài chừng ${Math.round(length)} giây. Đặt máy ghi năm phút mỗi giờ thì đèn chắc hơn.`,
        hard.length &&
          `Tệp của ${hard.length} tổ bị nén mạnh quá (${Math.round(B.rateOf(hard[0].heard.find(B.pressed)))} kbps), đèn kém chắc. ${B.KEEP_WHOLE}`,
      ].filter(Boolean);
    show(
      'done',
      `${top(broken ? 'Chưa nghe hết' : me.stop && need ? 'Đã dừng' : 'Xong')}
      <p>${broken ? 'Chưa tải được bộ phân tích. Kiểm tra mạng rồi đưa thẻ vào lại, bản nào nghe rồi sẽ được bỏ qua. ' : ''}<b>${dots(heard)} bản ghi</b> của ${touched.length} tổ đã vào sổ.${kept ? '' : ' Trình duyệt hết chỗ lưu: hãy bấm “Sao lưu sổ” ngay, trước khi đóng trang.'}${me.stop && !need ? ` Còn ${all - done} bản của những ngày trước chưa nghe; lần sau đưa lại cả thẻ thì trang nghe tiếp.` : ''}</p>
      <ul class="fd-card__lamps">${words.join('')}</ul>
      ${surer.map((x) => `<p class="hv-msg" data-kind="warn">${x}</p>`).join('')}
      ${
        faults.length
          ? `<details class="fd-card__skip"><summary>${faults.length} tệp không nghe được</summary><ul>${faults
              .slice(0, 50)
              .map(([p, w]) => `<li>${esc(p)}: ${esc(first(w))}</li>`)
              .join('')}</ul></details>`
          : ''
      }
      <div class="fd-card__do"><button type="button" class="hv-btn hv-btn--go" data-card-close>Xem trại hôm nay</button></div>`,
    );
  }

  // ---- the notebook in one file
  async function save() {
    if (!own().length) return 'Đây là trại thử, không cần sao lưu. Bấm “Bỏ trại thử” rồi lập trại của bạn.';
    const d = new Date(),
      day = local(+d).slice(0, 10),
      name = `so-trai-nghe-to-${day}.json`,
      hives = own(),
      file = new File([JSON.stringify(B.pack(hives, { made: local(+d), model: app.model }))], name, {
        type: 'application/json',
      });
    let sent = false;
    if (app.touch && navigator.canShare?.({ files: [file] })) {
      try {
        await navigator.share({ files: [file], title: 'Sổ trại Nghe Tổ' });
        sent = true;
      } catch (e) {
        if (e.name === 'AbortError') return '';
      }
    }
    if (!sent) {
      const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(file), download: name });
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }
    app.lent(day);
    return `Đã lưu ${hives.length} tổ, ${dots(sum(hives, (h) => h.entries.length))} bản ghi vào tệp ${name}. Cất tệp ở Zalo, Drive hay máy tính; cần thì bấm “Mở sổ đã lưu”. Tệp không có tiếng ong, chỉ có số đo và những lần đã mở tổ.`;
  }
  const unpack = (done) =>
    ask('book', async ([f]) => {
      try {
        if (f.size > 400e6) throw new Error('Tệp lớn quá, không giống sổ của Nghe Tổ.');
        const more = B.unpack(await f.text());
        app.dropTrial();
        const told = B.join(app.hives(), more);
        await app.save();
        app.settle(app.hives(), true);
        app.own();
        done(
          `Đã mở sổ: ${told.hives ? `thêm ${told.hives} tổ` : 'không có tổ mới'}${told.met ? `, gộp vào ${told.met} tổ đã có` : ''}; thêm ${dots(told.entries)} bản ghi${told.checks ? ` và ${told.checks} lần mở tổ` : ''}.`,
        );
      } catch (e) {
        done(e.message);
      }
    });

  // ---- the hands
  box.addEventListener('click', (ev) => {
    const b = ev.target.closest('button, a');
    if (!b) return;
    const k = b.dataset;
    if ('cardClose' in k) close();
    else if (k.cardOpen) panel.open(k.cardOpen);
    else if ('cardFolder' in k) ask('folder', (list) => take(withPath(list)));
    else if ('cardFiles' in k) ask('files', (list) => take(withPath(list)));
    else if ('cardRun' in k) run();
    else if (k.work) {
      what = k.work === what ? '' : k.work;
      work();
      $(`[data-work="${k.work}"]`, box)?.focus({ preventScroll: true });
      $('.fd-card__do', box)?.scrollIntoView({ block: 'nearest' }); // what it does to the lamp, and the button, are in sight at once
    } else if ('workGo' in k) worked();
    else if ('cardStop' in k) {
      going.stop = true;
      b.disabled = true;
      b.textContent = 'Đang dừng…';
    } else if (k.cardTwin) {
      const g = plan.groups[k.cardTwin];
      Object.assign(g, { id: g.twin, twin: null, moved: true });
      check();
    } else if ('cardAll' in k) {
      const need = plan.groups.filter(canStart),
        on = !need.every((g) => g.well);
      for (const g of need) g.well = on;
      check();
    } else if ('setupMore' in k) {
      const taken = [...zonesNow(), ...zones.map(([z]) => z)],
        letter = [...'ABCDEFGHIKLMNPQRSTUVXY'].find((c) => !taken.some((z) => B.sameName(z, `Khu ${c}`)));
      zones.push([letter ? `Khu ${letter}` : '', 8]);
      drawSetup();
      $$('[data-setup-zone]', box).at(-1).select();
    } else if (k.setupDrop) {
      zones.splice(Number(k.setupDrop), 1);
      drawSetup();
    }
  });
  box.addEventListener('change', (ev) => {
    const k = ev.target.dataset;
    if (k.cardWell) plan.groups[k.cardWell].well = ev.target.checked;
    else if ('setupBee' in k) {
      bee = ev.target.value;
      $('[data-setup-native]', box).hidden = !bee;
    } else if ('workWho' in k) {
      whose = ev.target.value;
      work();
      $('[data-work-who]', box).focus();
    } else if (k.cardTo) {
      plan.groups[k.cardTo].to = ev.target.value;
      begun(plan.groups[k.cardTo]);
      check();
      $(`[data-card-to="${k.cardTo}"]`, box)?.focus();
    }
  });
  box.addEventListener('input', (ev) => {
    const k = ev.target.dataset;
    if (k.setupZone) zones[k.setupZone][0] = ev.target.value.slice(0, 30);
    else if (k.setupN) {
      zones[k.setupN][1] = Math.max(0, Math.min(300, Math.round(Number(ev.target.value)) || 0));
      countSetup();
    }
  });
  box.addEventListener('submit', (ev) => {
    ev.preventDefault();
    build();
  });
  // a folder may be let go anywhere on the yard's card
  let over = 0;
  const files = (ev) => [...(ev.dataTransfer?.types || [])].includes('Files');
  today.addEventListener('dragenter', (ev) => {
    if (!files(ev) || going) return;
    ev.preventDefault();
    over++;
    today.dataset.drop = '';
  });
  today.addEventListener('dragover', (ev) => {
    if (files(ev) && !going) ev.preventDefault();
  });
  today.addEventListener('dragleave', () => {
    if (over && !--over) delete today.dataset.drop;
  });
  today.addEventListener('drop', async (ev) => {
    if (!files(ev) || going) return;
    ev.preventDefault();
    over = 0;
    delete today.dataset.drop;
    const entries = [...ev.dataTransfer.items].map((i) => i.webkitGetAsEntry?.()).filter(Boolean), // now, not after a wait
      plain = [...ev.dataTransfer.files];
    take(entries.length ? await dropped(entries) : withPath(plain));
  });
  addEventListener('beforeunload', (ev) => {
    if (going) ev.preventDefault();
  });

  const panel = {
    open(kind, id = '') {
      if (going) return;
      app.own();
      if (kind === 'setup') setup();
      else if (kind === 'work' && app.hives().length) {
        whose = id ? `to:${id}` : '';
        what = '';
        work();
      } else pick();
    },
    /** The yard behind the open card has changed: the hives it speaks of may be gone. */
    refresh() {
      if (stage !== 'work' || theirs().length) return;
      whose = '';
      if (app.hives().length) work();
      else show('');
    },
    take: (list, to) => take(withPath(list), to),
    save,
    unpack,
    close,
    get busy() {
      return !!going;
    },
    get stage() {
      return stage;
    },
  };
  return panel;
}
