// Nghe Tổ, opening a hive: why the lamp called, the two sounds to compare, where to look on the comb, and what each finding means.
//
// This is the keeper's side of an alert, so it holds no measure of the model: bands, scores and lines are in the
// technical part of the page (why.js), which opens at the very same recording. The sounds, the lamp and the keeper's
// log are real; the comb is a drawing of what to look for. The signs of brood disease and of mites are for the eye:
// the model has never heard either, and the page says so.

const BARS = 48; // the strip of a voice message: one bar for every 1.25 s of a minute
const LOOP = 13; // seconds played round and round, with the marked place inside

/** What to look at, in the order a keeper does it. Each text belongs to one look of the comb. */
export const PLACES = {
  eggs: {
    name: 'Trứng mới',
    where: 'Nghiêng cầu ra nắng, soi xuống đáy lỗ ở giữa cầu.',
    ok: 'Mỗi lỗ một que trắng nhỏ xíu: ba ngày nay vẫn có chúa đẻ.',
    lost: 'Lỗ trống, không que trắng nào: ít nhất ba ngày rồi không có chúa đẻ. Mới mất 1-2 ngày thì trứng cũ vẫn còn, ba ngày sau xem lại.',
    sick: 'Vẫn có trứng thì chúa vẫn còn. Bệnh nằm ở con non, xem chỗ số 4.',
    mite: 'Có ve thì chúa vẫn đẻ như thường, nhìn trứng không ra được.',
  },
  queen: {
    name: 'Ong chúa',
    where: 'Xem đủ hai mặt từng cầu, rồi xem vách thùng.',
    ok: 'Con dài nhất, bụng dài quá cánh, ong thợ quay đầu về phía nó.',
    lost: 'Không thấy con nào như vậy, ong chạy lung tung, không quây quanh ai.',
    sick: 'Thường vẫn còn chúa.',
    mite: 'Nhìn mình ong thợ quanh chúa: ve là đốm nâu đỏ, dẹt và bóng, to gần bằng đầu tăm.',
  },
  cells: {
    name: 'Mũ chúa',
    where: 'Tìm ở mặt cầu và mép dưới cầu.',
    ok: 'Không có mũ nào là bình thường.',
    lost: 'Khối sáp như củ lạc, chúc đầu xuống: đàn đang tự nuôi chúa mới. Đừng làm gãy.',
    sick: 'Không phải chỗ cần nhìn khi nghi bệnh.',
    mite: 'Không phải chỗ cần nhìn khi nghi có ve.',
  },
  caps: {
    name: 'Nắp nhộng',
    where: 'Nhìn mảng nắp nâu ở giữa cầu.',
    ok: 'Nắp hơi phồng, nâu đều, liền một mảng: con non khỏe.',
    lost: 'Nắp vẫn đẹp, nhưng lỗ trống nhiều dần vì không có trứng mới.',
    sick: 'Nắp lõm, sẫm màu, có lỗ thủng; con non vàng hay nâu, nằm vặn trong lỗ.',
    mite: 'Mở vài nắp ra: ve nâu đỏ bám trên con non là đúng.',
  },
};

const FAO = ['FAO', 'https://openknowledge.fao.org/items/73af12ee-b21b-4dd7-a0a5-6e9701cfbb2a'],
  LS = ['Sở KHCN Lạng Sơn', 'https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf'],
  WSU = ['Đại học bang Washington', 'https://cahnrs.wsu.edu/descriptive-transcripts/?p=825'],
  WOAH = ['Tổ chức Thú y thế giới', 'https://www.woah.org/en/disease/diseases-of-bees/'],
  EXT = ['Khuyến nông Hoa Kỳ', 'https://ask.extension.org/kb/faq.php?id=937304'];
/** What the keeper may find: its picture (look and place), what it means, what to do now, and who says so. */
export const FINDINGS = {
  queen: {
    say: 'Thấy chúa hoặc trứng mới',
    look: 'ok',
    at: 'queen',
    means: 'Ong chúa còn. Lần này máy báo nhầm.',
    todo: [
      'Đậy tổ lại, chờ ong yên rồi ghi lại tiếng lúc khỏe.',
      'Chỉ thấy trứng mà không thấy chúa thì ba ngày sau xem lại, vì trứng cũ nở sau ba ngày.',
    ],
    from: [WSU],
  },
  none: {
    say: 'Không trứng, không thấy chúa',
    look: 'lost',
    at: 'eggs',
    means: 'Nghi đã mất chúa.',
    todo: [
      'Tìm lại một lượt cho chắc: đủ các cầu, cả vách thùng.',
      'Giới thiệu chúa mới trong lồng, hoặc cho đàn một cầu có trứng và ấu trùng nhỏ từ tổ khỏe để đàn tự nuôi chúa.',
      'Cho ăn đủ, ít ngày sau mở xem đàn đã nhận chúa chưa.',
    ],
    from: [LS, WSU],
  },
  cells: {
    say: 'Có mũ chúa chúc xuống',
    look: 'lost',
    at: 'cells',
    means: 'Đàn đang nuôi chúa mới, hoặc sắp chia đàn.',
    todo: [
      'Không thấy chúa, vài mũ nằm giữa mặt cầu (mũ cấp tạo): đàn đang thay chúa. Để yên, đừng làm gãy mũ.',
      'Còn chúa, nhiều mũ ở mép cầu: sắp chia đàn. Thêm chỗ hoặc tách đàn.',
    ],
    from: [WSU],
  },
  laying: {
    say: 'Một lỗ có mấy trứng',
    look: 'lost',
    at: 'eggs',
    means: 'Nghi ong thợ đẻ: đàn mất chúa đã lâu.',
    todo: [
      'Nhìn kỹ: mỗi lỗ 2 đến 8 trứng nằm nghiêng, nhiều lỗ ong đực vít nắp cao là ong thợ đẻ.',
      'Đàn như vậy khó nhận chúa mới; cách hay dùng là nhập vào một đàn có chúa.',
      'Chúa mới tập đẻ cũng có khi đẻ mấy trứng một lỗ: xem lại sau ít ngày trước khi nhập.',
    ],
    from: [LS, WSU, EXT],
  },
  brood: {
    say: 'Nắp lõm, thủng; con non vàng, nâu',
    look: 'sick',
    at: 'caps',
    means: 'Nghi thối ấu trùng hoặc ấu trùng túi. Máy không nghe ra các bệnh này.',
    todo: [
      'Khoanh tổ này lại: mở sau cùng, không chuyển cầu, không dùng chung dụng cụ với tổ khác.',
      'Chọc que vào con non chết rồi kéo ra: kéo thành sợi dai là dấu hiệu loại nặng.',
      'Gọi cán bộ thú y trước khi dùng thuốc hay bỏ cầu.',
    ],
    from: [LS, FAO, WOAH],
  },
  mite: {
    say: 'Ve (chí) nâu đỏ bám mình ong, ong cụt cánh',
    look: 'mite',
    at: 'queen',
    means: 'Nghi ve ký sinh. Máy không nghe ra bệnh này.',
    todo: [
      'Mở vài nắp nhộng xem có ve nâu đỏ bám con non không.',
      'Xem luôn các tổ cùng khu, nhất là tổ yếu và tổ bị ong khác vào cướp mật.',
      'Hỏi cán bộ thú y cách trị; đang mùa lấy mật thì đừng tự dùng thuốc.',
    ],
    from: [FAO],
  },
};
/** Findings that make a call about the queen right, and those that are a trouble the machine does not listen for. */
export const QUEEN_TROUBLE = ['none', 'cells', 'laying'],
  OTHER_TROUBLE = ['brood', 'mite'];

const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.6v14.8L19.4 12z" fill="currentColor"/></svg>',
  STOP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6h12v12H6z" fill="currentColor"/></svg>';

/** The strip of a sound: how strongly the band the machine leans on stands out at every moment, 0 to 1. */
export function strip(y, rate, bars = BARS) {
  // two passes of a band filter (300 to 600 Hz), then the loudness of each piece against the middle one
  const w = (2 * Math.PI * 425) / rate,
    q = 425 / 300,
    alpha = Math.sin(w) / (2 * q),
    a0 = 1 + alpha,
    b0 = alpha / a0,
    a1 = (-2 * Math.cos(w)) / a0,
    a2 = (1 - alpha) / a0;
  let x = y;
  for (let pass = 0; pass < 2; pass++) {
    const out = new Float32Array(x.length);
    let x1 = 0,
      x2 = 0,
      y1 = 0,
      y2 = 0;
    for (let i = 0; i < x.length; i++) {
      const v = b0 * x[i] - b0 * x2 - a1 * y1 - a2 * y2;
      x2 = x1;
      x1 = x[i];
      y2 = y1;
      y1 = v;
      out[i] = v;
    }
    x = out;
  }
  const n = Math.floor(x.length / bars),
    rms = Array.from({ length: bars }, (_, k) => {
      let s = 0;
      for (let i = k * n; i < (k + 1) * n; i++) s += x[i] * x[i];
      return Math.sqrt(s / Math.max(n, 1));
    }),
    mid = rms.slice().sort((a, b) => a - b)[bars >> 1] || 1e-9;
  return rms.map((v) => Math.max(0.12, Math.min(1, 0.42 + 0.62 * Math.log2(v / mid + 1e-9))));
}

export function start(app) {
  const { D, $, $$, esc, stamp, at, lazy3d, Ear, decode, rowsNow, farWord, sinceWord } = app;
  const box = $('[data-visit]');
  if (!box) return { open() {}, refresh() {} };
  const host = $('[data-visit3d]', box),
    who = $('[data-visit-who]', box),
    pick = $('[data-visit-hive]', box),
    whyBox = $('[data-visit-why]', box),
    lookBox = $('[data-visit-look]', box),
    foundBox = $('[data-visit-found]', box),
    back = $('[data-visit-back]', box),
    pins = Object.fromEntries($$('[data-pin]', box).map((el) => [el.dataset.pin, el])),
    still = $('.fd-visit__still', box);
  const LAMP = { alarm: 'đèn đỏ', watch: 'đèn vàng', ok: 'đèn xanh', none: 'chưa có đèn' };
  let row = null, // the hive being visited
    step = 1,
    comb = 'lost',
    place = 'comb', // where the camera is on the comb
    chosen = null, // what the keeper says he saw
    told = false, // whether the log of an example hive has been opened
    sounds = {},
    live = null;

  // ================================================================ the hive in 3D
  const scene = lazy3d(host, (S) =>
    S.mountHive(host, {
      ...app.kit,
      near: true,
      view: 'recorder',
      comb,
      queen: comb !== 'lost',
      state: row?.state || 'none',
      marks: pins,
      safe: () => [0, 0, host.clientWidth, host.clientHeight - (innerWidth < 640 ? 100 : 60)],
    }),
  );
  scene.with((s) => {
    live = s;
    s.on('lost', () => {
      live = null;
    });
    show();
  });
  /** The picture follows the words: which look of the comb, how close, which pins. */
  function show() {
    const near = place !== 'comb',
      view = step === 1 ? 'recorder' : near ? place : 'comb';
    for (const b of $$('[data-comb]', box)) b.setAttribute('aria-pressed', String(b.dataset.comb === comb));
    $('[data-visit-combs]', box).hidden = step === 1;
    back.hidden = step === 1 || !near;
    for (const [k, el] of Object.entries(pins)) {
      el.hidden = k === 'recorder' ? step !== 1 : step === 1 || near || (k === 'cells' && comb !== 'lost') || (k === 'queen' && comb === 'lost');
      if (k !== 'recorder') el.lastElementChild.textContent = pinWord(k);
      el.dataset.bad = String(bad(k));
    }
    if (live) {
      live.lamp(row?.state || 'none');
      live.comb(comb);
      if (live.view !== view) live.go(view);
    }
    const src = at(`hive/comb-${comb}.webp`);
    if (still.getAttribute('src') !== src && !still.src.endsWith(src)) still.src = src;
    for (const b of $$('[data-place]', lookBox)) {
      const on = b.dataset.place === place;
      b.setAttribute('aria-pressed', String(on));
      b.dataset.bad = String(bad(b.dataset.place));
      $('span', b).textContent = PLACES[b.dataset.place][comb];
    }
  }
  const bad = (k) => (comb === 'lost' && k !== 'caps') || (comb === 'sick' && k === 'caps') || (comb === 'mite' && k === 'queen');
  const pinWord = (k) =>
    ({
      eggs: { ok: 'Có trứng mới', lost: 'Hết trứng mới', sick: 'Trứng', mite: 'Trứng' },
      queen: { ok: 'Ong chúa', lost: '', sick: 'Ong chúa', mite: 'Ve bám mình ong' },
      cells: { lost: 'Mũ chúa' },
      caps: { ok: 'Nắp đều, đẹp', lost: 'Nắp nhộng', sick: 'Nắp lõm, thủng', mite: 'Nắp nhộng' },
    })[k]?.[comb] || '';

  // ================================================================ two sounds, side by side
  let playing = null; // 'well' or 'now'
  const ear = new Ear(() => {
    playing = null;
    paintVoices();
    live?.hear(0);
  });
  async function load(kind) {
    const s = sounds[kind];
    if (!s) throw new Error('no sound');
    s.wait ??= fetch(s.url)
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.arrayBuffer();
      })
      .then(decode)
      .then((x) => {
        s.x = x;
        s.bars = strip(x.y, x.rate);
        return x;
      })
      .catch((e) => {
        s.wait = null;
        throw e;
      });
    return s.wait;
  }
  const lengthOf = (s) => s.x?.buffer.duration || 60;
  function drawStrip(kind) {
    const s = sounds[kind],
      host_ = $(`[data-voice="${kind}"] .fd-voice__bars`, whyBox);
    if (!s?.bars || !host_) return;
    const len = lengthOf(s),
      inside = (i) => kind === 'now' && row.state !== 'ok' && s.at != null && ((i + 0.5) / BARS) * len >= s.at && ((i + 0.5) / BARS) * len < s.at + 5;
    host_.innerHTML = s.bars.map((v, i) => `<i style="--v:${v.toFixed(2)}"${inside(i) ? ' data-hot' : ''}></i>`).join('');
  }
  function paintVoices() {
    for (const el of $$('[data-voice]', whyBox)) {
      const on = playing === el.dataset.voice,
        b = $('button', el);
      b.setAttribute('aria-pressed', String(on));
      b.innerHTML = on ? STOP : PLAY;
      el.toggleAttribute('data-on', on);
      if (!on) for (const i of $$('i', el)) i.removeAttribute('data-now');
    }
  }
  async function listen(kind) {
    if (playing === kind) {
      ear.stop();
      return;
    }
    ear.open(); // inside the tap, or a phone stays silent
    const mine = sounds;
    try {
      const x = await load(kind);
      if (mine !== sounds) return;
      const s = sounds[kind],
        len = x.buffer.duration,
        from = Math.max(0, Math.min((s.at ?? 20) - 4, len - LOOP));
      ear.play(x.buffer, { piece: [from, Math.min(len, from + LOOP)], level: x.level });
      playing = kind;
      paintVoices();
      run();
    } catch {
      const p = $(`[data-voice="${kind}"] small`, whyBox);
      if (p) p.textContent = 'Chưa tải được tiếng này. Kiểm tra kết nối rồi bấm lại.';
    }
  }
  function run() {
    const t = ear.at;
    if (t == null || !playing) return;
    const s = sounds[playing],
      k = Math.floor((t / lengthOf(s)) * BARS),
      hot = playing === 'now' && row.state !== 'ok' && s.at != null && t >= s.at && t < s.at + 5;
    $$(`[data-voice="${playing}"] i`, whyBox).forEach((el, i) => el.toggleAttribute('data-now', i === k));
    live?.hear(Math.min(1, 0.25 + ear.loud * 2.2), hot, playing === 'well' ? 'ok' : row.state === 'none' ? 'ok' : row.state);
    requestAnimationFrame(run);
  }

  // ================================================================ the words
  const voice = (kind, title, when) =>
    `<div class="fd-voice" data-voice="${kind}"><button type="button" aria-pressed="false" aria-label="Nghe tiếng ${title.toLowerCase()}">${PLAY}</button><div><p><b>${title}</b><span>${when}</span></p><div class="fd-voice__bars" aria-hidden="true"></div><small></small></div></div>`;
  function why() {
    const s = row.state,
      far = row.score != null ? farWord(row.score) : '',
      since = row.since != null ? sinceWord(Math.max(1, row.since)).replace(/^h/, 'H') : '';
    const lead = {
      alarm: `<b>${since}</b> đàn này kêu <b>${far}</b> so với lúc nó còn khỏe.`,
      watch: `<b>${since}</b> đàn này kêu <b>${far}</b> so với lúc nó còn khỏe.`,
      ok: 'Đàn này vẫn kêu gần như lúc còn khỏe.',
      none: 'Máy chưa có đủ bản ghi của tổ này để so.',
    }[s];
    const rows = {
      alarm: [
        ['Nghi chuyện gì', 'Mất ong chúa, hoặc có chúa mới mà đàn chưa nhận.'],
        [
          'Vì sao nghĩ vậy',
          `Ong chúa có chuyện thì tiếng rì thường kém đều, lúc to lúc nhỏ. Cứ 100 giờ đèn đỏ, ${box.dataset.right} giờ đúng là có chuyện.`,
        ],
        ['Làm gì', D.keeper.alarm[1]],
      ],
      watch: [
        ['Nghi chuyện gì', 'Chưa đủ rõ để nói. Có thể ong chúa có chuyện, cũng có thể máy nhầm.'],
        ['Làm gì', D.keeper.watch[1]],
      ],
      ok: [['Làm gì', 'Chưa cần mở. Vẫn giữ lịch mở định kỳ, vì có lúc máy để sót.']],
      none: [['Làm gì', row.need || `Ghi ít nhất ${app.R.monitor_min_recordings} bản trong 24 giờ rồi xem lại.`]],
    }[s];
    whyBox.innerHTML = `<p class="fd-visit__say">${lead}</p>
      ${sounds.well ? voice('well', 'Lúc tổ khỏe', stamp(sounds.well.when)) : ''}${sounds.now ? voice('now', s === 'ok' || s === 'none' ? 'Lúc này' : 'Lúc máy báo', stamp(sounds.now.when)) : ''}
      ${sounds.now ? `<p class="hv-hint">${s === 'alarm' || s === 'watch' ? 'Nghe lần lượt hai tiếng. Chỗ tô đỏ là chỗ máy thấy lạ nhất.' : 'Nghe lần lượt hai tiếng để quen tiếng của tổ.'}</p>` : `<p class="hv-hint">${row.own ? 'Tiếng của tổ này chưa được giữ trong máy. Thêm một bản ghi ở Sổ tổ là nghe được ở đây.' : ''}</p>`}
      <dl class="fd-means">${rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
      <div class="fd-visit__do"><button type="button" class="hv-btn hv-btn--go" data-step-go="2">Mở tổ, nhìn chỗ nào</button>${sounds.now && !row.station ? '<a class="fd-tech" href="#vi-du" data-visit-tech>Dân kỹ thuật: xem phổ của bản ghi này</a>' : ''}</div>`;
    for (const k of ['well', 'now'])
      if (sounds[k])
        load(k).then(
          () => drawStrip(k),
          () => {},
        );
  }
  function look() {
    lookBox.innerHTML = `<p>Bấm một chỗ để phóng to, bấm tên dưới hình để so.</p><ul class="fd-places">${Object.entries(PLACES)
      .map(
        ([k, p], i) =>
          `<li><button type="button" data-place="${k}" aria-pressed="false"><i>${i + 1}</i><b>${p.name}</b><em>${p.where}</em><span></span></button></li>`,
      )
      .join('')}</ul><div class="fd-visit__do"><button type="button" class="hv-btn hv-btn--go" data-step-go="3">Đã nhìn xong</button></div>`;
  }
  function found() {
    const f = chosen && FINDINGS[chosen];
    foundBox.innerHTML = `<div class="fd-finds" role="group" aria-label="Bạn thấy gì">${Object.entries(FINDINGS)
      .map(([k, x]) => `<button type="button" class="hv-btn" data-find="${k}" aria-pressed="${k === chosen}">${x.say}</button>`)
      .join('')}</div>${
      f
        ? `<div class="fd-verdict" data-kind="${chosen === 'queen' ? 'ok' : OTHER_TROUBLE.includes(chosen) ? 'sick' : 'lost'}"><p><b>${f.means}</b></p><ol>${f.todo
            .map((t) => `<li>${t}</li>`)
            .join(
              '',
            )}</ol><p class="hv-hint">Theo ${f.from.map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${n}</a>`).join(', ')}.</p>${
            row.own ? '<button type="button" class="hv-btn hv-btn--go" data-find-save>Lưu vào sổ của tổ</button>' : ''
          }</div>`
        : ''
    }${
      row.own
        ? '<p class="hv-hint" data-find-msg role="status"></p>'
        : told
          ? `<p class="fd-truth" data-right="${row.right}">Sổ nuôi thật của tổ này ghi: <b>${row.truth}</b>. ${row.verdict}</p>`
          : '<button type="button" class="hv-btn" data-tell>Người nuôi thật đã thấy gì?</button>'
    }`;
  }
  function head() {
    who.innerHTML = `<i class="fd-lamp" data-st="${row.state}"></i><b>${esc(row.name)}${row.zone ? `, ${esc(row.zone.replace(/^Khu /, 'khu '))}` : ''}</b><span>${row.title}</span>`;
    who.dataset.st = row.state;
  }
  function options() {
    const rows = rowsNow(),
      zones = [...new Set(rows.map((r) => r.zone || ''))];
    pick.innerHTML = zones
      .map((z) => {
        const list = rows
          .filter((r) => (r.zone || '') === z)
          .map((r) => `<option value="${esc(r.id)}"${row?.id === r.id ? ' selected' : ''}>${esc(r.name)}: ${LAMP[r.state]}</option>`)
          .join('');
        return z ? `<optgroup label="${esc(z)}">${list}</optgroup>` : list;
      })
      .join('');
  }
  function go(n, quiet = false) {
    step = n;
    if (n !== 1 && playing) ear.stop();
    place = 'comb';
    box.dataset.step = n;
    for (const b of $$('h3 [data-step-go]', box)) b.setAttribute('aria-expanded', String(Number(b.dataset.stepGo) === n));
    for (const s of $$('[data-visit-step]', box)) s.toggleAttribute('data-open', Number(s.dataset.visitStep) === n);
    show();
    if (!quiet && innerWidth < 1024) box.scrollIntoView({ block: 'start', behavior: app.calm ? 'auto' : 'smooth' });
  }
  /** Go and see one hive. */
  async function open(next, { scroll = false, quiet = false, step: to = 1 } = {}) {
    if (!next) return;
    const same = row?.id === next.id,
      heard = same && row.ver === next.ver; // its sounds are at hand already
    if (playing && !heard) ear.stop();
    row = next;
    if (!same) {
      chosen = null;
      told = false;
      comb = row.state === 'ok' || row.state === 'none' ? 'ok' : 'lost';
    }
    options();
    head();
    if (scroll) $('#mo-to').scrollIntoView({ block: 'start', behavior: app.calm ? 'auto' : 'smooth' });
    if (!heard) {
      sounds = {};
      const got = await app.soundsOf(row);
      if (row.id !== next.id || row.ver !== next.ver) return; // another hive has been opened meanwhile
      sounds = got;
    }
    why();
    look();
    found();
    paintVoices();
    go(same && quiet ? step : to, true);
  }

  // ================================================================ what the keeper presses
  box.addEventListener('click', (ev) => {
    const b = ev.target.closest('button, a');
    if (!b) return;
    const d = b.dataset;
    if (d.stepGo) go(Number(d.stepGo));
    else if (b.closest('[data-voice]')) listen(b.closest('[data-voice]').dataset.voice);
    else if (d.comb) {
      comb = d.comb;
      if (place === 'cells' && comb !== 'lost') place = 'comb';
      show();
    } else if (d.pin || d.place) {
      const p = d.pin || d.place;
      if (p === 'recorder') return;
      place = place === p ? 'comb' : p;
      if (place === 'cells' && comb !== 'lost') comb = 'lost';
      show();
    } else if (b === back) {
      place = 'comb';
      show();
    } else if (d.find) {
      chosen = chosen === d.find ? null : d.find;
      if (chosen) {
        comb = FINDINGS[chosen].look;
        place = FINDINGS[chosen].at;
      } else place = 'comb';
      found();
      show();
    } else if ('findSave' in d) {
      const fresh = app.found(row, chosen),
        p = $('[data-find-msg]', foundBox);
      b.remove();
      p.innerHTML = fresh
        ? 'Đã lưu. Tổ đang khỏe: dùng tiếng trong 24 giờ qua làm tiếng lúc khỏe mới? <button type="button" class="hv-btn hv-btn--sm" data-renew="yes">Dùng</button> <button type="button" class="hv-btn hv-btn--sm" data-renew="no">Giữ tiếng cũ</button>'
        : 'Đã lưu. Sổ sẽ đếm máy báo đúng mấy lần ở trại của bạn.';
    } else if (d.renew) {
      const p = $('[data-find-msg]', foundBox);
      if (d.renew === 'yes') app.renew(row);
      p.textContent = d.renew === 'yes' ? 'Đã đổi tiếng lúc khỏe. Đèn sáng lại khi có đủ bản ghi mới.' : 'Giữ tiếng lúc khỏe cũ.';
    } else if ('tell' in d) {
      told = true;
      found();
    } else if ('visitTech' in d) {
      ev.preventDefault();
      app.toTechnical(row);
    }
  });
  pick.addEventListener('change', () => open(rowsNow().find((r) => r.id === pick.value)));
  new IntersectionObserver((e) => {
    if (!e.at(-1).isIntersecting && playing) ear.stop();
  }).observe(box);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && playing) ear.stop();
  });

  return {
    open,
    get row() {
      return row;
    },
    /** The list has changed (another yard, a new recording): keep to the same hive when it is still there. */
    refresh() {
      const rows = rowsNow(),
        next = rows.find((r) => r.id === row?.id) || rows.find((r) => r.state === 'alarm') || rows[0];
      if (!next) return;
      if (row && next.id === row.id && next.ver === row.ver) {
        row = next; // nothing new to say: whoever is reading, listening or looking close is left alone
        options();
      } else open(next, { quiet: true });
    },
  };
}
