// Nghe Tổ, is this place too loud? Three sounds of one hive to hold a test recording against, by ear and on the same phone: its small
// loudspeaker swallows most of an engine. They are kept with the page, for this is done beside the hive, where there may be no network.

export function start(app) {
  const { $, $$, at } = app;
  const box = $('[data-loud]'),
    kept = new Map();
  let on = null, // the button whose sound is playing
    turn = 0;
  const press = (b) => {
    for (const x of $$('[data-near]', box)) {
      x.setAttribute('aria-pressed', String(x === b));
      x.closest('.fd-voice').toggleAttribute('data-on', x === b);
    }
    on = b;
  };
  const ear = new app.Ear(() => press(null));
  async function load(url) {
    if (!kept.has(url)) {
      const r = await fetch(at(url));
      if (!r.ok) throw new Error(String(r.status));
      kept.set(url, await app.decode(await r.arrayBuffer()));
    }
    return kept.get(url).buffer;
  }
  box.addEventListener('click', async (ev) => {
    const b = ev.target.closest('[data-near]'),
      say = $('[data-loud-msg]', box),
      mine = ++turn;
    if (!b) return;
    if (b === on) return ear.stop();
    ear.open(); // inside the tap, or a phone stays silent
    say.textContent = '';
    try {
      const buffer = await load(b.dataset.near);
      if (mine !== turn) return;
      ear.play(buffer, { piece: [0, buffer.duration] });
      press(b);
    } catch {
      say.textContent = 'Chưa tải được tiếng này. Kiểm tra kết nối rồi bấm lại.';
    }
  });
  const hush = () => {
    turn++;
    if (on) ear.stop();
  };
  new IntersectionObserver((e) => e.at(-1).isIntersecting || hush()).observe(box);
  document.addEventListener('visibilitychange', () => document.hidden && hush());
}
