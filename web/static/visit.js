// Nghe Tổ, opening a hive: why the lamp called, the two sounds to compare, how to open it one movement at a time, where to look on the comb,
// and for what was found, what to do step by step and when to look again. The words of the last two are in acts.js.
//
// This is the keeper's side of an alert, so it holds no measure of the model: bands, scores and lines are in the
// technical part of the page (why.js), which opens at the very same recording. The sounds, the lamp and the keeper's
// log are real; the comb is a drawing of what to look for. The signs of brood disease and of mites are for the eye:
// the model has never heard either, and the page says so.

const BARS = 48; // the strip of a voice message: one bar for every 1.25 s of a minute
const LOOP = 13; // seconds played round and round, with the marked place inside
const QUEENLESS = ['lost', 'laying', 'empty']; // the combs with no queen to point at

/** What to look at, in the order a keeper does it. Each text belongs to one look of the comb. */
export const PLACES = {
  eggs: {
    name: 'Trứng mới',
    where: 'Nghiêng cầu ra nắng, soi xuống đáy lỗ ở giữa cầu.',
    ok: 'Mỗi lỗ một que trắng nhỏ xíu: ba ngày nay vẫn có chúa đẻ.',
    lost: 'Lỗ trống, không que trắng nào: ít nhất ba ngày rồi không có chúa đẻ. Mới mất 1–2 ngày thì trứng cũ vẫn còn, ba ngày sau xem lại.',
    sick: 'Vẫn có trứng thì chúa vẫn còn. Bệnh nằm ở con non, xem chỗ số 4.',
    mite: 'Có ve thì chúa vẫn đẻ như thường, nhìn trứng không ra được.',
    empty: 'Lỗ trống trơn: không trứng, không con non, không con ong nào trông.',
  },
  queen: {
    name: 'Ong chúa',
    where: 'Xem đủ hai mặt từng cầu, rồi xem vách thùng.',
    ok: 'Con dài nhất, bụng dài quá cánh, ong thợ quay đầu về phía nó.',
    lost: 'Không thấy con nào như vậy, ong chạy lung tung, không quây quanh ai.',
    sick: 'Thường vẫn còn chúa.',
    mite: 'Nhìn mình ong thợ quanh chúa: ve là đốm nâu đỏ, dẹt và bóng, to gần bằng đầu tăm.',
    empty: 'Không còn chúa, cũng không còn ong thợ. Tìm quanh trại xem có chùm ong đậu gần đó không.',
  },
  cells: {
    name: 'Mũ chúa',
    where: 'Tìm ở mặt cầu và mép dưới cầu.',
    ok: 'Không có mũ nào là bình thường.',
    lost: 'Khối sáp như củ lạc, chúc đầu xuống: đàn đang tự nuôi chúa mới. Đừng làm gãy.',
    sick: 'Không phải chỗ cần nhìn khi nghi bệnh.',
    mite: 'Không phải chỗ cần nhìn khi nghi có ve.',
    empty: 'Không phải chỗ cần nhìn khi thùng đã trống.',
  },
  caps: {
    name: 'Nắp nhộng',
    where: 'Nhìn mảng nắp nâu ở giữa cầu.',
    ok: 'Nắp hơi phồng, nâu đều, liền một mảng: con non khỏe.',
    lost: 'Nắp vẫn đẹp, nhưng lỗ trống nhiều dần vì không có trứng mới.',
    sick: 'Nắp lõm, sẫm màu, có lỗ thủng; con non vàng hay nâu, nằm vặn trong lỗ.',
    mite: 'Mở vài nắp ra: ve nâu đỏ bám trên con non là đúng.',
    empty: 'Mật đã hết: đàn hút sạch rồi mới bay. Tơ trắng và hạt phân đen là sâu ăn sáp.',
  },
};

export const PLAY =
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.6v14.8L19.4 12z" fill="currentColor"/></svg>',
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
  const { D, $, $$, esc, stamp, at, lazy3d, Ear, decode, rowsNow, farWord, sinceWord, reader } = app,
    { MOVES, STUNG, FINDINGS, OTHER_TROUBLE, mitesPer100, MITE_LINE } = app.acts;
  const box = $('[data-visit]');
  if (!box) return { open() {}, refresh() {} };
  const host = $('[data-visit3d]', box),
    who = $('[data-visit-who]', box),
    pick = $('[data-visit-hive]', box),
    whyBox = $('[data-visit-why]', box),
    handBox = $('[data-visit-hands]', box),
    lookBox = $('[data-visit-look]', box),
    foundBox = $('[data-visit-found]', box),
    back = $('[data-visit-back]', box),
    sayOn = $('[data-visit-say]', box),
    pins = Object.fromEntries($$('[data-pin]', box).map((el) => [el.dataset.pin, el])),
    still = $('.fd-visit__still', box);
  // words on the picture while a hive is opened: one mark for every place that a movement names
  for (const k of new Set(MOVES.flatMap((m) => Object.keys(m.pins)))) {
    const el = Object.assign(document.createElement('div'), {
      className: 'fd-pin fd-pin--move',
      innerHTML: '<i></i><span></span>',
      hidden: true,
    });
    el.dataset.pin = k;
    el.dataset.want =
      {
        hat: 'top',
        smoker: 'left',
        bar: 'under',
        brush: 'under',
        left: 'top',
        right: 'top',
        topbar: 'left',
        cover: 'under',
        bars: 'top',
      }[k] || ''; // so that no two names meet
    host.append(el);
    pins[k] = el;
  }
  const LAMP = { alarm: 'đèn đỏ', watch: 'đèn vàng', ok: 'đèn xanh', none: 'chưa có đèn' };
  let row = null, // the hive being visited
    step = 1,
    move = 0, // which of the eight movements
    comb = 'lost',
    place = 'comb', // where the camera is on the comb
    chosen = null, // what the keeper says he saw
    way = 0, // which way on, where there are two
    ticks = {}, // the steps already done, by finding and way
    kept = null, // what has just been written into the notebook
    told = false, // whether the log of an example hive has been opened
    loud = false, // the phone reads every step aloud, until the keeper turns it off
    sounds = {},
    live = null;

  // ================================================================ the hive in 3D
  const scene = lazy3d(host, (S) =>
    S.mountHive(host, {
      ...app.kit,
      near: true,
      view: 'recorder',
      comb,
      queen: !QUEENLESS.includes(comb),
      state: row?.state || 'none',
      name: row?.name || '',
      marks: pins,
      // the name of the hive stands over the picture; under it, room for the words of a movement, or in the last two steps for four buttons
      safe: () => {
        const w = host.clientWidth,
          h = host.clientHeight,
          low = h < 500; // a phone, or a tablet held upright
        return [0, step > 1 && low ? (w < 560 ? 80 : 46) : 0, w, h - (step !== 2 ? 58 : low ? 48 : 14)];
      },
    }),
  );
  scene.with((s) => {
    live = s;
    s.on('lost', () => {
      live = null;
      putAway();
      show();
    });
    show();
  });
  /** The picture follows the words: which movement, which look of the comb, how close, which pins. */
  function show() {
    const near = place !== 'comb',
      act = step === 2 ? MOVES[move] : null,
      view = step === 1 ? 'recorder' : act ? act.id : near ? place : 'comb';
    for (const b of $$('[data-comb]', box)) b.setAttribute('aria-pressed', String(b.dataset.comb === comb));
    $('[data-visit-combs]', box).hidden = step < 3;
    back.hidden = !live || step < 3 || !near; // without 3D the picture is always the whole comb
    for (const [k, el] of Object.entries(pins)) {
      const word = act?.pins[k];
      if (el.classList.contains('fd-pin--move')) {
        el.hidden = !word;
        if (word) el.lastElementChild.textContent = word;
        continue;
      }
      el.hidden =
        k === 'recorder'
          ? step !== 1
          : step < 3 || near || (k === 'cells' && comb !== 'lost') || (k === 'queen' && QUEENLESS.includes(comb));
      if (k !== 'recorder') el.lastElementChild.textContent = pinWord(k);
      el.dataset.bad = String(bad(k));
    }
    if (live) {
      live.lamp(row?.state || 'none');
      live.name(row?.name || '');
      live.comb(comb);
      if (live.view !== view) live.go(view, act?.id === 'ready' && !MOVES.some((m) => m.id === live.view)); // the first movement begins with a closed hive: cut to it
    }
    for (const b of $$('[data-do]', foundBox)) b.disabled = !live; // without 3D the picture is all there is
    const src = at(`hive/${act ? `move-${act.id}` : `comb-${comb}`}.webp${app.kit.tag}`);
    if (!live && still.getAttribute('src') !== src && !still.src.endsWith(src)) still.src = src;
    for (const b of $$('[data-place]', lookBox)) {
      const on = b.dataset.place === place;
      b.setAttribute('aria-pressed', String(on));
      b.dataset.bad = String(bad(b.dataset.place));
      $('span', b).textContent = PLACES[b.dataset.place][comb] || PLACES[b.dataset.place].ok;
    }
  }
  const bad = (k) =>
    (comb === 'lost' && k !== 'caps') ||
    (comb === 'laying' && k !== 'cells') ||
    (comb === 'sick' && k === 'caps') ||
    (comb === 'mite' && k === 'queen') ||
    (comb === 'empty' && k !== 'cells');
  const pinWord = (k) =>
    ({
      eggs: {
        ok: 'Có trứng mới',
        lost: 'Hết trứng mới',
        laying: 'Một lỗ mấy trứng',
        sick: 'Trứng',
        mite: 'Trứng',
        empty: 'Lỗ trống trơn',
      },
      queen: { ok: 'Ong chúa', lost: '', sick: 'Ong chúa', mite: 'Ve bám mình ong' },
      cells: { lost: 'Mũ chúa' },
      caps: {
        ok: 'Nắp đều, đẹp',
        lost: 'Nắp nhộng',
        laying: 'Nắp nhô như đầu đạn',
        sick: 'Nắp lõm, thủng',
        mite: 'Nắp nhộng',
        empty: 'Tơ của sâu ăn sáp',
      },
    })[k]?.[comb === 'dead' ? 'ok' : comb] || ''; // poisoned bees leave a healthy comb behind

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
  /** The sounds weigh more than the page itself: they are fetched when the reader comes near them. */
  const close = new Promise((done) => {
    const eye = new IntersectionObserver(
      (e) => {
        if (!e.at(-1).isIntersecting) return;
        eye.disconnect();
        done();
      },
      { rootMargin: '700px 0px' },
    );
    eye.observe(box);
  });
  function drawStrip(kind) {
    const s = sounds[kind],
      host_ = $(`[data-voice="${kind}"] .fd-voice__bars`, whyBox);
    if (!s?.bars || !host_) return;
    const len = lengthOf(s),
      inside = (i) =>
        kind === 'now' &&
        row.state !== 'ok' &&
        s.at != null &&
        ((i + 0.5) / BARS) * len >= s.at &&
        ((i + 0.5) / BARS) * len < s.at + 5;
    host_.innerHTML = s.bars
      .map((v, i) => `<i style="--v:${v.toFixed(2)}"${inside(i) ? ' data-hot' : ''}></i>`)
      .join('');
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
    reader.stop(); // one voice at a time
    if (playing === kind) {
      ear.stop();
      return;
    }
    ear.open(); // inside the tap, or a phone stays silent
    const mine = sounds;
    try {
      const x = await load(kind),
        alike = row.hush && sounds.well ? await load('well').catch(() => x) : x; // both raised as much as the healthy one: how little is left is what the ear shall hear
      if (mine !== sounds) return;
      const s = sounds[kind],
        len = x.buffer.duration,
        from = Math.max(0, Math.min((s.at ?? 20) - 4, len - LOOP));
      ear.play(x.buffer, { piece: [from, Math.min(len, from + LOOP)], level: alike.level });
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
    live?.hear(
      Math.min(1, 0.25 + ear.loud * 2.2),
      hot,
      playing === 'well' ? 'ok' : row.state === 'none' ? 'ok' : row.state,
    );
    requestAnimationFrame(run);
  }

  // ================================================================ the words
  const voice = (kind, title, when) =>
    `<div class="fd-voice" data-voice="${kind}"><button type="button" aria-pressed="false" aria-label="Nghe tiếng ${title.toLowerCase()}">${PLAY}</button><div><p><b>${title}</b><span>${when}</span></p><div class="fd-voice__bars" aria-hidden="true"></div><small></small></div></div>`;
  function why() {
    const s = row.state,
      need = ['hush', 'native', 'rest', 'deaf'].find((k) => row[k]) || s,
      last = row.checked,
      // a day agreed at the last opening goes before what the lamp says: the list says so, and so does this panel
      agreed = (row.due || row.wait) && [
        ['Đã biết gì', `${app.B.isWork(last) ? '' : 'Mở lần cuối '}${stamp(last.t)}: ${app.FOUND[last.found]}.`],
        ['Làm gì', row.how],
      ],
      far = row.score != null ? farWord(row.score) : '',
      since = row.since != null ? sinceWord(Math.max(1, row.since)).replace(/^h/, 'H') : '';
    const lead = {
      hush: `<b>${since}</b> tiếng ong ở tổ này <b>chưa bằng một phần ${row.softer >= 20 ? 'trăm' : 'mười'}</b> so với lúc khỏe, dù máy vẫn ghi đều.`,
      alarm: `<b>${since}</b> đàn này kêu <b>${far}</b> so với lúc nó còn khỏe.`,
      watch: `<b>${since}</b> đàn này kêu <b>${far}</b> so với lúc nó còn khỏe.`,
      ok: 'Đàn này vẫn kêu gần như lúc còn khỏe.',
      none: 'Máy chưa có đủ bản ghi của tổ này để so.',
      rest: 'Đàn vừa bị xáo động, nên <b>đèn nghỉ một ngày</b>.',
      deaf: row.reason,
      native: 'Ong nội: máy <b>không thắp đèn</b> cho tổ này.',
    }[need];
    const rows =
      agreed ||
      {
        hush: [
          ['Nghi chuyện gì', 'Đàn đã bỏ đi hoặc đã chết. Cũng có thể micro bị rơi, bị bít keo, hay bị vặn nhỏ.'],
          [
            'Vì sao nghĩ vậy',
            `Thử trên bảy đàn còn đông ong, ${box.dataset.hush} ngày ghi âm: chưa lần nào tiếng ong nhỏ xuống tới mức này. Máy bắt trúng được bao nhiêu đàn bỏ đi thì chưa đo được, vì chưa có bản ghi nào của một thùng như vậy.`,
          ],
          ['Làm gì', D.keeper.hush[1]],
        ],
        alarm: [
          ['Nghi chuyện gì', 'Mất ong chúa, hoặc có chúa mới mà đàn chưa nhận.'],
          [
            'Vì sao nghĩ vậy',
            `Ong chúa có vấn đề thì tiếng rì thường kém đều, lúc to lúc nhỏ. Cứ 100 giờ đèn đỏ, ${box.dataset.right} giờ đúng là có vấn đề.`,
          ],
          ['Làm gì', D.keeper.alarm[1]],
        ],
        watch: [
          ['Nghi chuyện gì', 'Chưa đủ rõ để nói. Có thể ong chúa có vấn đề, cũng có thể máy nhầm.'],
          ['Làm gì', D.keeper.watch[1]],
        ],
        ok: [['Làm gì', 'Chưa cần mở. Vẫn giữ lịch mở định kỳ, vì có lúc máy để sót.']],
        native: [
          [
            'Vì sao',
            `Đèn học từ ong ngoại. Ong nội nhỏ hơn, đập cánh nhanh hơn. Nhóm kéo tiếng lên cao như ong nội để thử: đèn đổi màu ở ${box.dataset.native} trong 100 giờ, nên không tin được.`,
          ],
          ['Máy vẫn làm', 'So độ to với chính tổ này: tổ gần như im tiếng thì báo ngay.'],
          ['Làm gì', 'Mở theo lịch định kỳ. Lúc mở nhìn đủ bốn chỗ trên cầu.'],
        ],
        rest: [['Làm gì', row.need]],
        deaf: [
          [
            'Nghi chuyện gì',
            'Micro rơi, bị bít keo, hay máy ghi hết điện, hết chỗ. Cũng có khi đàn yếu hẳn đi hoặc đã bỏ đi.',
          ],
          ['Làm gì', D.keeper.deaf[1]],
        ],
        none: [['Làm gì', row.need || `Ghi ít nhất ${app.R.monitor_min_recordings} bản trong 24 giờ rồi xem lại.`]],
      }[need];
    const two = sounds.well && sounds.now,
      hint = !sounds.now
        ? row.own
          ? 'Tiếng của tổ này chưa được giữ trong máy. Thêm một bản ghi ở Sổ tổ là nghe được ở đây.'
          : ''
        : row.hush
          ? two
            ? 'Nghe lần lượt hai tiếng, để cùng một mức to: tiếng sau nhỏ hẳn.'
            : 'Bấm nghe: gần như không còn tiếng ong.'
          : row.deaf
            ? 'Nghe thử bản cuối xem lẫn tiếng gì.'
            : `${two ? 'Nghe lần lượt hai tiếng' : 'Bấm nghe'}${s === 'alarm' || s === 'watch' ? '. Chỗ tô đỏ là chỗ máy thấy lạ nhất.' : ' để quen tiếng của tổ.'}`;
    whyBox.innerHTML = `<p class="fd-lead">${lead}</p>
      ${sounds.well ? voice('well', 'Lúc tổ khỏe', sounds.well.when ? stamp(sounds.well.when) : 'hôm khác') : ''}${sounds.now ? voice('now', s === 'ok' || s === 'none' ? 'Lúc này' : 'Lúc máy báo', stamp(sounds.now.when)) : ''}
      <p class="hv-hint">${hint}</p>
      <dl class="fd-means">${rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
      <div class="fd-visit__do"><button type="button" class="hv-btn${row.wait ? '' : ' hv-btn--go'}" data-step-go="2">Mở tổ, từng động tác</button><button type="button" class="hv-btn" data-step-go="3">Đã mở rồi, nhìn đâu</button>${sounds.now && !row.station ? '<a class="fd-tech" href="#vi-du" data-visit-tech>Xem số đo của bản ghi này ở phần kỹ thuật</a>' : ''}</div>`;
    const mine = sounds;
    close.then(() => {
      if (mine !== sounds) return; // another hive has been opened before the reader came here
      for (const k of ['well', 'now'])
        if (sounds[k])
          load(k).then(
            () => drawStrip(k),
            () => {},
          );
    });
  }
  let stung = false; // is the part on stings open
  /** One movement: what to do, what helps, how to know it went well, what goes wrong; and beside each one what to do when stung. */
  function hands() {
    const m = MOVES[move],
      last = move === MOVES.length - 1;
    handBox.innerHTML = `<ol class="fd-moves" aria-label="Tám động tác">${MOVES.map(
      (x, i) =>
        `<li><button type="button" data-move="${i}" aria-label="Động tác ${i + 1}: ${x.name}"${i === move ? ' aria-current="step"' : ''}${i < move ? ' data-done' : ''}>${i + 1}</button></li>`,
    ).join('')}</ol>
      <div class="fd-act" aria-live="polite"><p class="fd-act__name">${m.name}</p><p class="fd-act__do">${m.act}</p>
      <ul class="fd-act__how">${m.how.map((x) => `<li>${x}</li>`).join('')}</ul>
      <dl class="fd-check"><div data-is="good"><dt>Đúng khi</dt><dd>${m.good}</dd></div><div data-is="bad"><dt>Hay sai</dt><dd>${m.bad}</dd></div></dl></div>
      <div class="fd-act__go"><button type="button" class="hv-btn" data-move="${move - 1}"${move ? '' : ' disabled'}>Trước</button>${
        last
          ? '<button type="button" class="hv-btn hv-btn--go" data-step-go="3">Xong, nhìn bốn chỗ</button>'
          : `<button type="button" class="hv-btn hv-btn--go" data-move="${move + 1}">Tiếp: ${MOVES[move + 1].name}</button>`
      }</div>
      <div class="fd-act__more"><button type="button" class="hv-btn hv-btn--sm" data-move-again${move ? '' : ' hidden'}>Xem lại động tác</button></div>
      <p class="hv-hint">Theo ${links(m.from)}.</p>
      <details class="fd-stung"${stung ? ' open' : ''}><summary><b>Bị ong đốt?</b> ${STUNG.signs}</summary><p>${STUNG.call}</p><a class="hv-btn" href="tel:115">Gọi 115</a>
      <dl>${STUNG.steps.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
      <p class="hv-hint">Lời dặn chung, không thay thầy thuốc. Theo ${links(STUNG.from)}.</p></details>`;
    $('.fd-stung', handBox).addEventListener('toggle', (ev) => {
      stung = ev.target.open; // stays as it was left, from one movement to the next
    });
  }
  const cap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
  const links = (list) => list.map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${n}</a>`).join(', ');
  function look() {
    lookBox.innerHTML = `<p>Bấm một chỗ để phóng to, bấm tên dưới hình để so.</p><ul class="fd-places">${Object.entries(
      PLACES,
    )
      .map(
        ([k, p], i) =>
          `<li><button type="button" data-place="${k}" aria-pressed="false"><i>${i + 1}</i><b>${p.name}</b><em>${p.where}</em><span></span></button></li>`,
      )
      .join(
        '',
      )}</ul><div class="fd-visit__do"><button type="button" class="hv-btn hv-btn--go" data-step-go="4">Đã nhìn xong</button></div>`;
  }
  const later = (days) =>
      ({ 1: 'Hôm sau', 7: 'Một tuần sau', 28: 'Bốn tuần sau', 30: 'Một tháng sau' })[days] || `${days} ngày sau`,
    dayAfter = (days) => {
      const d = new Date();
      d.setDate(d.getDate() + days);
      return d;
    },
    dayWord = (d) =>
      `${['Chủ nhật', 'thứ Hai', 'thứ Ba', 'thứ Tư', 'thứ Năm', 'thứ Sáu', 'thứ Bảy'][d.getDay()]} ${d.getDate()}/${d.getMonth() + 1}`,
    dayText = (d) =>
      `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  /** What was agreed at the last opening: a day to look again, and what to look for. After a work such as a move: is she still there? */
  function promised() {
    const c = row?.own && row.checked;
    if (c?.again && app.B.isWork(c))
      return {
        date: new Date(`${c.again}T00:00`),
        ask: c.ask,
        then: [
          [
            FINDINGS.queen.say,
            bare() ? 'Tốt. Lấy tiếng khỏe bằng nút ở cuối phiếu dưới đây.' : 'Tốt. Lưu vào sổ.',
            'queen',
          ],
          ['Chưa thấy', 'Làm theo phiếu dưới đây.', 'none'],
        ],
      };
    if (!c?.again || !FINDINGS[c.found]) return null;
    const w = FINDINGS[c.found].ways[c.way || 0] || FINDINGS[c.found].ways[0];
    return { date: new Date(`${c.again}T00:00`), ...w.again };
  }
  /** Has this hive of the keeper's no healthy sound that its lamp could be held against? Then the moment to take it is when the queen is seen. */
  const bare = () => !!row?.own && !row.hive.entries.some((e) => e.mark);
  /** The sheet of one finding: how to be sure, which way on, what is needed, the steps to tick, what to leave alone, when to look again. */
  const told_ = (k) => {
    const f = FINDINGS[k];
    return f.calm && !['alarm', 'watch'].includes(row.state) ? { ...f, ...f.calm } : f; // no lamp called him here
  };
  function sheet() {
    const f = told_(chosen),
      w = f.ways[way] || f.ways[0],
      begin = chosen === 'queen' && bare(),
      done = (ticks[`${chosen}:${way}`] ??= new Set()),
      a = w.again;
    return `<div class="fd-verdict" data-kind="${chosen === 'queen' ? 'ok' : OTHER_TROUBLE.includes(chosen) ? 'sick' : 'lost'}">
      <p class="fd-verdict__t">${f.means}</p><p><b>Cho chắc</b>${f.sure}</p>${shown(f.pic)}${row.bee && f.native ? `<p class="fd-native"><b>Ong nội</b>${f.native[0]} <small>Theo ${links(f.native[1])}.</small></p>` : ''}
      ${
        f.ways.length > 1
          ? `<div class="fd-choice" role="group" aria-label="Chọn cách làm">${f.ways
              .map(
                (x, i) =>
                  `<button type="button" class="hv-btn" data-way="${i}" aria-pressed="${i === way}">${x.name}</button>`,
              )
              .join('')}</div>`
          : ''
      }${w.when ? `<p>${w.when}</p>` : ''}${w.need ? `<p><b>Cần có</b>${cap(w.need.join('; '))}.</p>` : ''}
      ${shown(w.pic)}<ol class="fd-todo">${w.steps
        .map(
          (t, i) =>
            `<li><label><input type="checkbox" data-tick="${i}"${done.has(i) ? ' checked' : ''}><i>${i + 1}</i><span>${t}</span></label></li>`,
        )
        .join('')}</ol>
      ${
        f.count
          ? `<div class="fd-count"><label for="fd-mites">Số ve đếm được trong khay</label><input class="hv-in" id="fd-mites" type="number" inputmode="numeric" min="0" max="999" placeholder="0" data-mites><output for="fd-mites" data-mites-out>Chia ba là ra số ve trên 100 con ong.</output></div>`
          : ''
      }${w.not ? `<p><b>Nhớ</b>${w.not}</p>` : ''}
      ${a ? `<div class="fd-again"><p><b>${row.own ? `${later(a.days)}, ${dayWord(dayAfter(a.days))}` : later(a.days)}, mở xem lại:</b> ${a.ask}</p><dl>${a.then.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl></div>` : ''}
      <p class="hv-hint">Theo ${links(f.from)}.</p>${
        row.own
          ? begin
            ? `<div class="fd-begin1"><p><b>Tổ này chưa có tiếng lúc khỏe.</b> Đã thấy tận mắt ong chúa, trời khô, lặng gió, không máy nổ hay loa ở gần thì lấy luôn: ${app.R.mark_hours} bản ghi, từ một giờ sau khi đậy nắp. Thiếu một điều thì để hôm khác. Mới thấy trứng thì chưa chắc: chúa mất rồi, trứng còn đó ba ngày.</p><button type="button" class="hv-btn hv-btn--go" data-find-save data-well>Lưu, lấy tiếng khỏe từ giờ</button><button type="button" class="hv-btn" data-find-save>Lưu, để hôm khác lấy</button></div>`
            : `<button type="button" class="hv-btn hv-btn--go" data-find-save>Lưu vào sổ${a ? `, hẹn ${dayWord(dayAfter(a.days))}` : ''}</button>`
          : '<p class="hv-hint">Ở tổ của bạn, chỗ này có nút lưu vào sổ và hẹn ngày xem lại trên lịch điện thoại.</p>'
      }</div>`;
  }
  /** Hands at the work, where words alone leave a doubt: a picture, and the same in motion for who presses it. */
  const shown = (pic) =>
    pic
      ? `<button type="button" class="fd-do" data-do="${pic[0].slice(3)}" data-name="${pic[2]}"><img src="${at(`hive/${pic[0]}.webp${app.kit.tag}`)}" width="640" height="400" alt="${pic[1]}" loading="lazy" decoding="async"><span>${PLAY}Xem tay làm</span></button>`
      : '';
  let work = null; // the scene of one step, over the comb for as long as it is wanted
  function putAway() {
    if (!work) return;
    work.stage?.close();
    work.el.remove();
    work = null;
    live?.pause(false);
  }
  /** Closed by who watched it: whoever goes by the keyboard stands at the picture again, not at the top of the page. */
  function leaveWork() {
    if (!work) return;
    const { what } = work;
    putAway();
    $(`[data-do="${what}"]`, foundBox)?.focus({ preventScroll: true });
  }
  async function showWork(what, name) {
    putAway();
    const el = document.createElement('div'),
      mine = (work = { el, what, stage: null });
    el.className = 'fd-visit__work';
    el.innerHTML = `<p role="status">${name}</p><div class="fd-visit__comb"><button type="button" class="hv-btn" data-work-again>Xem lại</button><button type="button" class="hv-btn" data-work-shut>Về cầu ong</button></div>`;
    el.addEventListener('pointerdown', (ev) => ev.stopPropagation()); // the finger turns this scene, not the comb behind it
    host.append(el);
    live.pause(true); // one scene moves at a time
    if (host.getBoundingClientRect().bottom < 200) toTop(); // on most screens the picture stays in sight while the sheet is read
    const S = await import(at(app.D.files.scenes)),
      stage = await S.mountDoing(el, {
        ...app.kit,
        what,
        safe: () => [0, el.clientHeight < 500 ? 64 : 0, el.clientWidth, el.clientHeight - 62],
      });
    if (work !== mine) return stage.close(); // put away while it was being fetched
    mine.stage = stage;
    el.dataset.live = '';
  }
  /** A sign as it looks in the hand: the eye knows it before the words are read. */
  const seenAs = (k) =>
    `<img src="${at(`hive/find-${k}.webp${app.kit.tag}`)}" width="400" height="250" alt="" loading="lazy" decoding="async">`;
  function found() {
    const f = chosen && FINDINGS[chosen],
      p = promised();
    foundBox.innerHTML = `${
      p && !kept
        ? `<div class="fd-due"><p><b>Hẹn xem lại ${dayWord(p.date)}:</b> ${p.ask}</p><div>${p.then.map(([k, , to], i) => `<button type="button" class="hv-btn" data-answer="${i}" data-to="${to}">${k}</button>`).join('')}</div><p data-answer-out role="status"></p></div>`
        : ''
    }${
      f
        ? `<div class="fd-picked">${seenAs(chosen)}<p><span>Bạn thấy</span><b>${f.say}</b></p><button type="button" class="hv-btn hv-btn--sm" data-find="${chosen}">Đổi</button></div>`
        : `<div class="fd-finds" role="group" aria-label="Bạn thấy gì">${Object.entries(FINDINGS)
            .map(
              ([k, x]) =>
                `<button type="button" class="hv-btn" data-find="${k}">${seenAs(k)}<span>${x.say}</span></button>`,
            )
            .join('')}</div><p class="hv-hint">Hình vẽ để nhận ra, không phải ảnh chụp.</p>`
    }${kept ? `<div class="fd-kept" role="status">${kept}</div>` : f ? sheet() : ''}${
      row.own
        ? ''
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
          .map(
            (r) =>
              `<option value="${esc(r.id)}"${row?.id === r.id ? ' selected' : ''}>${esc(r.name)}: ${LAMP[r.state]}</option>`,
          )
          .join('');
        return z ? `<optgroup label="${esc(z)}">${list}</optgroup>` : list;
      })
      .join('');
  }
  /** Two combs are only shown with what was found; they have no button of their own under the picture. */
  const ordinary = () => {
    comb = { dead: 'ok', laying: 'lost' }[comb] || comb;
  };
  function go(n, quiet = false) {
    step = n;
    if (n !== 1 && playing) ear.stop();
    reader.stop();
    putAway();
    place = 'comb';
    if (n === 4 && chosen) ({ look: comb, at: place } = FINDINGS[chosen]);
    else ordinary();
    if (n === 2) hands();
    keepLight();
    box.dataset.step = n;
    for (const b of $$('h3 [data-step-go]', box))
      b.setAttribute('aria-expanded', String(Number(b.dataset.stepGo) === n));
    for (const s of $$('[data-visit-step]', box)) s.toggleAttribute('data-open', Number(s.dataset.visitStep) === n);
    show();
    if (quiet) return; // the list has changed, not the keeper's mind
    toTop();
    aloud();
  }
  /** On a phone the words stand under the picture: a new step starts at its first line. */
  function toTop() {
    if (innerWidth < 1024) box.scrollIntoView({ block: 'start', behavior: app.calm ? 'auto' : 'smooth' });
  }
  /** The screen stays on while the hands are in the hive; where the browser cannot do that, nothing is lost. */
  let light = null;
  async function keepLight() {
    const want = (step === 2 || step === 3) && !document.hidden && seen;
    try {
      if (want && !light) {
        light = await navigator.wakeLock?.request('screen');
        light?.addEventListener('release', () => {
          light = null;
        });
      } else if (!want && light) await light.release();
    } catch {
      light = null;
    }
  }
  let seen = false;
  function turnTo(i) {
    move = Math.max(0, Math.min(MOVES.length - 1, i));
    hands();
    show();
    toTop();
    aloud();
  }
  /** What the step on the screen says, for a keeper whose hands and eyes are in the hive. */
  function inWords() {
    if (step === 1)
      return [
        `${$('b', who).textContent}. ${row.title}.`,
        $('.fd-lead', whyBox).textContent,
        ...$$('.fd-means > div', whyBox).map((el) => [...el.children].map((x) => x.textContent).join(': ')),
      ].join(' ');
    if (step === 2) {
      const m = MOVES[move];
      return `${move ? '' : `${STUNG.call} `}Động tác ${move + 1}. ${m.name}. ${m.act} ${m.how.join(' ')} Đúng khi: ${m.good} Hay sai: ${m.bad}`;
    }
    if (step === 3) {
      const p = PLACES[place],
        seen = $(`[data-comb="${comb}"]`, box).textContent;
      return p
        ? `${p.name}. ${p.where} Tổ khỏe: ${p.ok}${comb === 'ok' ? '' : ` ${seen}: ${p[comb]}`}`
        : `Nhìn bốn chỗ. ${Object.values(PLACES)
            .map((x) => `${x.name}: ${x.where}`)
            .join(' ')}`;
    }
    const f = FINDINGS[chosen],
      w = f?.ways[way];
    if (step !== 4) return '';
    if (!f)
      return `Bạn thấy gì? ${Object.values(FINDINGS)
        .map((x) => `${x.say}.`)
        .join(' ')}`;
    return `${f.say}. ${f.means} Cho chắc: ${f.sure} ${row.bee && f.native ? `Ong nội: ${f.native[0]} ` : ''}${w.name ? `${w.name}. ` : ''}${w.need ? `Cần có: ${w.need.join('; ')}. ` : ''}${w.steps
      .map((x, i) => `Bước ${i + 1}: ${x}`)
      .join(' ')}${w.not ? ` Nhớ: ${w.not}` : ''} ${later(w.again.days)} mở xem lại: ${w.again.ask}`;
  }
  function aloud() {
    if (loud && !kept) reader.say(inWords());
  }
  /** Go and see one hive. */
  async function open(next, { scroll = false, quiet = false, step: to = 1 } = {}) {
    if (!next) return;
    const same = row?.id === next.id,
      heard = same && row.ver === next.ver; // its sounds are at hand already
    if (playing && !heard) ear.stop();
    row = next;
    if (!same) {
      chosen = kept = null;
      way = move = 0;
      ticks = {};
      told = false;
      comb = row.hush ? 'empty' : row.state === 'ok' || row.state === 'none' ? 'ok' : 'lost';
    }
    options();
    head();
    if (scroll) app.go($('#mo-to'), { block: 'start', behavior: app.calm ? 'auto' : 'smooth' });
    if (!heard) {
      sounds = {};
      const got = await app.soundsOf(row);
      if (row.id !== next.id || row.ver !== next.ver) return; // another hive has been opened meanwhile
      sounds = got;
    }
    why();
    hands();
    look();
    found();
    paintVoices();
    go(same && quiet ? step : to, true);
    if (!quiet) aloud();
  }

  /** A finding is chosen: the comb shows what it looks like, and its sheet opens. */
  function choose(what) {
    putAway();
    kept = null;
    way = 0;
    chosen = what;
    if (chosen) {
      comb = FINDINGS[chosen].look;
      place = FINDINGS[chosen].at;
    } else {
      place = 'comb';
      ordinary();
    }
    found();
    show();
    toTop();
    aloud();
  }

  // ================================================================ what the keeper presses
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') leaveWork(); // from anywhere: Safari does not take a pressed button for the one in use
  });
  box.addEventListener('change', (ev) => {
    const t = ev.target.closest('[data-tick]');
    if (!t) return;
    const done = ticks[`${chosen}:${way}`];
    if (t.checked) done.add(Number(t.dataset.tick));
    else done.delete(Number(t.dataset.tick));
  });
  box.addEventListener('input', (ev) => {
    if (!ev.target.matches('[data-mites]')) return;
    const n = mitesPer100(ev.target.value),
      out = $('[data-mites-out]', box);
    out.dataset.high = String(n >= MITE_LINE);
    out.textContent =
      ev.target.value === ''
        ? 'Chia ba là ra số ve trên 100 con ong.'
        : `${(Math.round(n * 10) / 10).toString().replace('.', ',')} con ve trên 100 con ong. ${n >= MITE_LINE ? 'Từ 3 trở lên: hỏi cán bộ thú y cách trị.' : 'Dưới 3: chưa phải trị, tháng sau đếm lại.'}`;
  });
  box.addEventListener('click', (ev) => {
    const b = ev.target.closest('button, a');
    if (!b) return;
    const d = b.dataset;
    if (d.stepGo) go(Number(d.stepGo));
    else if (d.move) turnTo(Number(d.move));
    else if ('moveAgain' in d) live?.again();
    else if (b === sayOn) {
      loud = !loud;
      b.setAttribute('aria-pressed', String(loud));
      box.toggleAttribute('data-loud', loud); // and the buttons grow, for a finger in a glove
      if (loud) aloud();
      else reader.stop();
    } else if (b.closest('[data-voice]')) listen(b.closest('[data-voice]').dataset.voice);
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
      aloud();
    } else if (b === back) {
      place = 'comb';
      show();
    } else if (d.find) {
      choose(chosen === d.find ? null : d.find);
    } else if (d.do) {
      showWork(d.do, d.name).catch(putAway);
    } else if ('workAgain' in d) {
      work?.stage?.again();
    } else if ('workShut' in d) {
      leaveWork();
    } else if (d.way) {
      way = Number(d.way);
      putAway();
      found();
      show();
      aloud();
    } else if (d.answer) {
      const [, text, to] = promised().then[Number(d.answer)];
      choose(to);
      $('[data-answer-out]', foundBox).textContent = text;
      $(`[data-answer="${d.answer}"]`, foundBox)?.setAttribute('aria-pressed', 'true');
    } else if ('findSave' in d) {
      const a = (told_(chosen).ways[way] || told_(chosen).ways[0]).again,
        day = dayAfter(a?.days || 0),
        well = 'well' in d,
        first = bare(); // nothing yet that the lamp was held against
      app.found(row, chosen, a ? { way, again: dayText(day), ask: a.ask, well } : { well });
      kept = `<p><b>Đã lưu.</b>${well ? ` Đậy nắp, để yên. Từ một giờ nữa máy lấy ${app.R.mark_hours} bản làm tiếng khỏe; mai đèn dùng được.${row.id.startsWith('tram:') ? '' : ' Đưa thẻ nhớ vào thì trang tự nhận ra những bản ấy.'}` : ''}${a ? ` Hẹn xem lại ${dayWord(day)}: ${a.ask} Tới ngày, tổ này sẽ nằm trên cùng ở “Trại hôm nay”.</p><div class="fd-visit__do"><button type="button" class="hv-btn hv-btn--go" data-find-cal="${dayText(day)}">Thêm vào lịch điện thoại</button></div><p>` : ' Lần mở tới theo lịch định kỳ.</p><p>'}Sổ sẽ đếm máy báo đúng mấy lần ở trại của bạn.${chosen === 'queen' && !first ? ' Đèn vẫn so với tiếng lúc khỏe ban đầu: thay tiếng mới sau mỗi lần mở tổ thì máy bỏ sót nhiều hơn.' : ''}</p>`;
      found();
    } else if (d.findCal) {
      const a = FINDINGS[chosen].ways[way].again;
      app.book(row, d.findCal, a.ask, a.then);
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
    seen = e.at(-1).isIntersecting;
    if (!seen && playing) ear.stop();
    if (!seen) reader.stop();
    keepLight();
  }).observe(box);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && playing) ear.stop();
    keepLight();
  });
  reader.ready(() => {
    sayOn.hidden = !reader.can();
  });

  return {
    open,
    get row() {
      return row;
    },
    /** The list has changed (another yard, a new recording): keep to the same hive when it is still there. */
    refresh() {
      const rows = rowsNow(),
        next =
          rows.find((r) => r.id === row?.id) ||
          rows.find((r) => r.due || (r.state === 'alarm' && !r.wait)) || // the first that is to be opened
          rows[0];
      if (!next) return;
      if (row && next.id === row.id && next.ver === row.ver) {
        const news = ['due', 'wait', 'checked'].some((k) => JSON.stringify(row[k]) !== JSON.stringify(next[k]));
        row = next; // nothing new to say: whoever is reading, listening or looking close is left alone
        options();
        if (!news) return;
        head(); // an opening has just been put down, or its day has come
        why();
        paintVoices();
      } else open(next, { quiet: true });
    },
  };
}
