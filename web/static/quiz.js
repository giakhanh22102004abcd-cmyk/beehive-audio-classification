// Listening against the machine: one minute of a real hive beside its own healthy sound, and the question that the lamp answers: in order,
// or trouble with the queen? The listener answers first; then come the keeper's log, the machine that heard this very minute, and the
// machine that heard the whole day. Every model that speaks here never heard the hive it judges.

const ROUNDS = 6,
  LAMP = { ok: 'đèn xanh', watch: 'đèn vàng', alarm: 'đèn đỏ' };

/** The moments that can come up: the lamp of that hour rested on enough recordings, and the hive has another healthy one to compare with. */
export function moments(D) {
  const by = new Map(D.samples.map((s) => [s.id, s]));
  return D.yard.hives.flatMap((y) => {
    const s = by.get(y.id),
      well = D.samples.find((w) => w.hive === s.hive && w.notes.status === 0 && w.id !== s.id);
    return y.st === 'none' || !well
      ? []
      : [{ s, well, lamp: y.st, bad: y.fact === 1 || y.fact === 2, minute: s.alarm, day: y.st !== 'ok' }];
  });
}
/** Six of them in any order, two to four with trouble: whoever always says the same is right three times on average. */
export function draw(all, dice = Math.random) {
  const mix = (list) =>
      list
        .map((x) => [dice(), x])
        .sort((a, b) => a[0] - b[0])
        .map(([, x]) => x),
    ill = 2 + Math.floor(dice() * 3);
  return mix([
    ...mix(all.filter((m) => m.bad)).slice(0, ill),
    ...mix(all.filter((m) => !m.bad)).slice(0, ROUNDS - ill),
  ]);
}

export function start(app, { PLAY, STOP }) {
  const { D, $, $$, esc, stamp, at, Ear, decode } = app,
    box = $('[data-quiz]'),
    stage = $('[data-quiz-stage]', box);
  let turns = [],
    n = 0, // the round on show
    score = [0, 0, 0], // the listener, the machine with one minute, the machine with the day
    said = null, // what the listener has answered
    seen = false, // the game is on the screen: only then are its sounds worth their bytes
    playing = null;
  const ear = new Ear(() => {
    playing = null;
    paint();
  });
  const load = (s) =>
    (s.wait ??= fetch(at(s.file))
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.arrayBuffer();
      })
      .then(decode)
      .catch((e) => {
        s.wait = null;
        throw e;
      }));
  function paint() {
    for (const el of $$('[data-ear]', stage)) {
      const on = playing === el.dataset.ear,
        b = $('button', el);
      b.setAttribute('aria-pressed', String(on));
      b.innerHTML = on ? STOP : PLAY;
      el.toggleAttribute('data-on', on);
      if (!on) $('.qz-run i', el).style.width = '0';
    }
  }
  function run() {
    const t = ear.at,
      line = playing && $(`[data-ear="${playing}"] .qz-run i`, stage);
    if (t == null || !line) return;
    line.style.width = `${((t / ear.now.length) * 100).toFixed(1)}%`;
    requestAnimationFrame(run);
  }
  async function listen(which) {
    if (playing === which) return ear.stop();
    ear.open(); // inside the tap, or a phone stays silent
    const mine = n;
    try {
      const x = await load(which === 'well' ? turns[n].well : turns[n].s);
      if (mine !== n) return;
      ear.play(x.buffer, { piece: [0, x.buffer.duration], level: x.level });
      playing = which;
      paint();
      run();
    } catch {
      $('small', $(`[data-ear="${which}"]`, stage)).textContent =
        'Chưa tải được tiếng này. Kiểm tra kết nối rồi bấm lại.';
    }
  }
  const voice = (key, title) =>
    `<div class="fd-voice" data-ear="${key}"><button type="button" aria-pressed="false" aria-label="Nghe ${title.toLowerCase()}">${PLAY}</button><div><p><b>${title}</b><span>một phút</span></p><div class="qz-run" aria-hidden="true"><i></i></div><small></small></div></div>`;
  const mark = (right) => `<b data-right="${right}">${right ? 'Đúng' : 'Sai'}</b>`,
    guess = (bad) => (bad ? 'có chuyện' : 'tổ khỏe');
  function ask() {
    const m = turns[n];
    stage.innerHTML = `<p class="qz-n" tabindex="-1">Lượt ${n + 1} trên ${ROUNDS}${n || said != null ? '' : '. Nên đeo tai nghe'}</p>
      <div class="qz-ears">${voice('well', 'Lúc tổ này khỏe')}${voice('now', 'Lúc cần đoán')}</div>
      ${
        said == null
          ? '<p class="qz-q">Lúc cần đoán, ong chúa của tổ này có chuyện không?</p><div class="qz-do"><button type="button" class="hv-btn" data-say="0">Tổ vẫn khỏe</button><button type="button" class="hv-btn" data-say="1">Có chuyện</button></div>'
          : `<div class="qz-out" role="status"><p class="qz-q">Sổ nuôi thật ghi: ${esc(m.s.notes.label.charAt(0).toLowerCase() + m.s.notes.label.slice(1))}. <span>Tổ ${esc(m.s.hive)}, ${stamp(m.s.time)}.</span></p>
        <dl><div><dt>Bạn đoán ${guess(said)}</dt><dd>${mark(said === m.bad)}</dd></div><div><dt>Máy nghe đúng một phút này: ${guess(m.minute)}</dt><dd>${mark(m.minute === m.bad)}</dd></div><div><dt>Máy nghe cả ngày: ${LAMP[m.lamp]}</dt><dd>${mark(m.day === m.bad)}</dd></div></dl></div>
        <div class="qz-do"><button type="button" class="hv-btn hv-btn--go" data-next>${n + 1 < ROUNDS ? 'Lượt tiếp' : 'Xem kết quả'}</button></div>`
      }`;
    paint();
    ahead();
  }
  /** The two sounds of the round, on their way while the listener reads. */
  function ahead() {
    if (!seen || n >= ROUNDS || navigator.connection?.saveData) return;
    for (const s of [turns[n].s, turns[n].well]) load(s).catch(() => {});
  }
  function end() {
    const names = ['Bạn, nghe một phút', 'Máy, nghe một phút', 'Máy, nghe cả ngày'];
    stage.innerHTML = `<p class="qz-n" tabindex="-1">Kết quả ${ROUNDS} lượt</p>
      <ol class="qz-bars" role="status">${score.map((k, i) => `<li><span>${names[i]}</span><b>${k} trên ${ROUNDS}</b><i style="--w:${(k / ROUNDS) * 100}%"></i></li>`).join('')}</ol>
      <p>Đoán bừa thì trung bình đúng ${ROUNDS / 2}. Sáu lượt thì may rủi còn nhiều, nên đừng vội buồn hay vui: con số đáng tin là con số cả ${box.dataset.n} lúc ở trên.</p>
      <div class="qz-do"><button type="button" class="hv-btn hv-btn--go" data-again>Thi lại, lượt khác</button></div>`;
  }
  function go(next) {
    ear.stop();
    said = null;
    n = next;
    if (n < ROUNDS) ask();
    else end();
  }
  function begin() {
    turns = draw(moments(D));
    score = [0, 0, 0];
    go(0);
  }
  const point = () => $('.qz-n', stage).focus({ preventScroll: true });
  box.addEventListener('click', (ev) => {
    const b = ev.target.closest('button');
    if (!b) return;
    const kind = b.closest('[data-ear]')?.dataset.ear;
    if (kind) listen(kind);
    else if ('again' in b.dataset) {
      begin();
      point();
    } else if (b.dataset.say) {
      const m = turns[n];
      said = b.dataset.say === '1';
      [said, m.minute, m.day].forEach((x, i) => {
        score[i] += x === m.bad;
      });
      ear.stop();
      ask();
      $('[data-next]', stage).focus({ preventScroll: true });
    } else if ('next' in b.dataset) {
      go(n + 1);
      point();
    }
  });
  begin();
  new IntersectionObserver((e) => {
    if (seen || !e.at(-1).isIntersecting) return;
    seen = true;
    ahead();
  }).observe(box);
}
