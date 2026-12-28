// Nghe Tổ, served by a yard's own station: its hives come into the notebook by themselves, every minute, and what a keeper finds goes back.

export function start(app) {
  const { $ } = app;
  if (!app.server) return;
  let have = '', // the stamp of the notebook that this page has: the station answers 304 until it has written a newer one
    giving = false;
  const there = new Set(), // the openings that the station knows of
    mark = (id, c) => `${id}|${c.t}|${c.found}`;
  /** What was found in the station's hives goes to the station: the other phones of the yard and its morning message know it then.
   *  A phone that was out of reach tells it the next time. */
  const give = async () => {
    if (giving) return;
    giving = true;
    try {
      for (const h of app.hives().filter((x) => x.id.startsWith('tram:')))
        for (const c of (h.checks || []).filter((x) => !there.has(mark(h.id, x)))) {
          const r = await fetch(`api/mo/${encodeURIComponent(h.id.slice(5))}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(c),
          });
          if (r.status < 500 && r.status !== 401) there.add(mark(h.id, c)); // written down, or refused for good
        }
    } catch {
      /* out of reach: with the next minute */
    }
    giving = false;
  };
  app.tellStation = give;
  // ---- a yard with a code asks every new phone for it, once
  const lock = $('[data-lock]'),
    code = $('[data-lock-ma]'),
    say = $('[data-lock-say]');
  let tried = false; // the code that came with the address, from the square on the station's own screen
  const enter = async (ma) => {
    try {
      const r = await fetch('api/vao', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ma }),
      });
      if (r.ok) {
        lock.hidden = true;
        say.textContent = code.value = '';
        await pull();
        return;
      }
      say.textContent = (await r.json()).detail || 'Chưa vào được.';
    } catch {
      say.textContent = 'Không tới được máy trạm. Xem điện thoại có đang ở Wi-Fi của trại không.';
    }
    lock.hidden = false;
    code.select();
  };
  const shut = () => {
    const here = new URL(location.href),
      ma = here.searchParams.get('ma');
    if (ma && !tried) {
      tried = true;
      here.searchParams.delete('ma');
      history.replaceState(history.state, '', here); // not to be sent on with the address
      return enter(ma);
    }
    lock.hidden = false;
  };
  lock.addEventListener('submit', (ev) => {
    ev.preventDefault();
    if (code.value.trim()) enter(code.value);
    else code.focus();
  });
  // ---- lamps of this morning must not pass for lamps of now: a page left open says so when the station does not answer
  let heard = new Date(),
    missed = 0;
  const reach = (answered) => {
    if (answered) heard = new Date();
    missed = answered ? 0 : missed + 1;
    if (missed === 1) setTimeout(pull, 4e3); // a phone that has just woken up has no Wi-Fi yet
    const two = (n) => String(n).padStart(2, '0'),
      today = heard.toDateString() === new Date().toDateString(),
      since = `${two(heard.getHours())}:${two(heard.getMinutes())}${today ? '' : ` ngày ${two(heard.getDate())}/${two(heard.getMonth() + 1)}`}`;
    for (const p of document.querySelectorAll('[data-cut]')) {
      p.hidden = missed < 2;
      p.innerHTML = p.hidden
        ? ''
        : `<b>Chưa nối được với trạm từ ${since}.</b> Đèn trên trang là của lúc đó. Đứng xa Wi-Fi thì cứ dùng tiếp; đứng ngay gần trạm mà vẫn thấy dòng này thì xem máy trạm còn chạy không.`;
    }
  };
  const pull = async () => {
    try {
      const r = await fetch('api/yard', have ? { headers: { 'If-None-Match': have } } : {});
      reach(r.status < 500); // it answers, but cannot read its own notebook: a disk that is away
      if (r.status === 401) return await shut();
      if (r.status === 304) give();
      if (!r.ok) return;
      const got = await r.json();
      for (const s of got.hives) for (const c of s.checks || []) there.add(mark(s.id, c));
      // a phone has come through that door already; the station's own computer knows itself by another name
      app.door = /^(localhost|127\.|\[::1\])/.test(location.hostname) ? got.door || '' : '';
      app.doorCode = got.ma || ''; // told only on the station's own computer
      $('[data-door-go]').hidden = !app.door;
      app.fromStation(got.hives);
      have = r.headers.get('ETag') || '';
      give();
    } catch {
      reach(false); // the last hives stand
    }
  };
  pull();
  setInterval(() => {
    if (!document.hidden) pull();
  }, 60e3);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) pull();
  });
}
