// Nghe Tổ, the keeper's part: the hive in 3D driven by one real hive, today's list, the reminders, the score a keeper keeps at his own yard,
// and the hours saved. Each of them has a file of its own; this one fetches them, puts them up in order, and does what is left.
//
// app.js starts this file and hands over what it shares: the page's data, the notebook, the day's rule. What the pieces share among themselves
// is K, filled by one after the other. The numbers shown here come from there or from the page's own data attributes; none is written in this file.

// from the words that everything leans on to the list that leans on everything
const PIECES = [
  'keeper',
  'lazy3d',
  'alerts',
  'hero',
  'notebook',
  'rows',
  'round',
  'today',
  'loud',
  'labour',
  'station',
];

export async function start(app) {
  const { D, R, $, esc, at } = app,
    [first, ...others] = await Promise.all(PIECES.map((k) => import(at(D.files[k])))),
    K = first.start(app),
    { LAMP, RANK, DO, reduced, touch, thin, farWord, sinceWord, stateOf, reader, inZone } = K;
  /** What goes on paper (paper.js): the list of the day, the labels, the sheets for the shed and for the day of mounting. Fetched when somebody prints. */
  K.paper = async () => {
    const [m, { drawn }, acts] = await Promise.all(['paper', 'qr', 'acts'].map((k) => import(at(D.files[k]))));
    return m.start({
      ...{ esc, keyOf: app.B.keyOf, LAMP, RANK, DO, drawn, acts },
      least: R.monitor_min_recordings,
      day: R.monitor_hours,
      whole: R.mark_hours,
      picture: (id) => `${base}move-${id}.webp${tag}`,
      scene: (id) => `${base}${id}.webp${tag}`,
      door: app.door,
    });
  };
  for (const piece of others) Object.assign(K, piece.start(app, K));
  $('[data-print="mount"]')?.addEventListener('click', async () => (await K.paper()).mount(app.hives()));
  const { found, lazy3d, base, tag, calendar } = K;

  // ================================================================ opening a hive: the sound, the places to look at, what was found
  async function openHives() {
    const [m, acts] = await Promise.all([import(at(D.files.visit)), import(at(D.files.acts))]);
    K.visit = m.start({
      ...app,
      acts,
      reader,
      calm: reduced,
      kit: { base, tag },
      lazy3d,
      farWord,
      sinceWord,
      FOUND: K.FOUND,
      rowsNow: () => app.rowsNow(),
      /** The two sounds of a hive: healthy, and the one its lamp rests on, with the second of the marked place. */
      async soundsOf(r) {
        const trial = r.own && r.hive.trial;
        if (r.own && !trial) return app.soundsFor(r.hive);
        const s = trial ? D.samples.find((x) => x.id === trial.of) : r.sample,
          when = (t) => (trial ? new Date(app.wall(t) + trial.by).toISOString().slice(0, 16) : t), // a yard to try things in lives today
          other = D.samples.find((x) => x.hive === s.hive && x.notes.status === 0 && x.id !== s.id),
          after = other?.time > s.time, // healthy too, but of a later day: good for the ear, and no day to put under it
          well = after && r.state === 'none' ? null : other; // a hive that is still being learned has no healthy sound yet
        return {
          now: { url: at(s.file), when: when(s.time), at: trial ? D.yard.hives.find((y) => y.id === s.id).at : r.at },
          ...(well ? { well: { url: at(well.file), when: after ? '' : when(well.time), at: null } } : {}),
        };
      },
      /** What the keeper saw goes into the notebook. */
      found(r, what, next) {
        found(r.hive, what, next);
        app.redraw();
      },
      /** The day to look again, for the phone's own calendar: what to look for, and what each answer means. */
      book(r, day, ask, then) {
        const [h, m] = ($('[data-cal-time]')?.value || '06:30').split(':').map(Number),
          from = new Date(`${day}T00:00`);
        from.setHours(h, m);
        calendar(
          {
            title: `Xem lại ${inZone(r)}: ${ask}`,
            note: then.map(([k, v]) => `${k}: ${v}`).join(' '),
            at: [from, new Date(+from + 15 * 60e3)],
          },
          'nghe-to-xem-lai',
        );
      },
    });
    let wanted = new URLSearchParams(location.search).get('to'); // a tap on a reminder names its hive
    const byName = (h) => [h.zone, h.name].filter(Boolean).map(app.B.keyOf).join('/'); // as the label on its box writes it
    const seek = () => {
      const h =
        wanted && [...app.hives(), ...D.yard.hives].find((x) => x.id === wanted || (x.name && byName(x) === wanted));
      if (!h) return false;
      $('[data-visit-miss]').hidden = true;
      app.goVisit(h.id);
      wanted = null;
      return true;
    };
    // a label read by a phone that does not hold this yard's notebook: say so, rather than show the example as if it were that hive
    const missing = () =>
      setTimeout(() => {
        $('[data-visit-miss]').hidden = !wanted;
      }, 4000);
    if (!seek()) K.visit.refresh();
    if (wanted) missing();
    document.addEventListener('nghe-to:book', seek); // the station's own hives come in a moment later
    /** A tap on a reminder while the page is open: the hive it names, or the list of the day. */
    app.follow = (url) => {
      const to = new URL(url, location.href);
      wanted = to.searchParams.get('to');
      if (seek()) return;
      app.go($(to.hash || '#hom-nay') || $('#hom-nay'));
      if (wanted) missing();
    };
    navigator.serviceWorker?.addEventListener('message', (e) => {
      if (!e.data?.go) return;
      e.ports[0]?.postMessage('opened');
      app.follow(e.data.go);
    });
  }

  /** Twelve hives to try things on, for whoever has none (trial.js). Put up on another day, they are of today again. */
  K.tryOut = async () => {
    const [m, { FINDINGS }] = await Promise.all([import(at(D.files.trial)), import(at(D.files.acts))]);
    app.putTrial(m.yard(D, FINDINGS));
  };
  if (app.hives().some((h) => h.trial))
    import(at(D.files.trial)).then((m) => {
      if (m.renew(app.hives())) app.save();
    });

  /** A whole memory card at once, a yard set up in one go, the notebook put into a file (card.js). */
  async function openCard() {
    const m = await import(at(D.files.card));
    K.card = m.start({
      ...app,
      own: () => app.own(),
      stateOf,
      groupOf: K.groupOf,
      touch,
      did: K.did,
      works: K.WORKS,
      rest: D.keeper.rest,
    });
    app.aboutOf = (file) => m.aboutOf(file, app.B);
    app.takeCard = K.card.take;
    app.listening = () => K.card.busy;
  }

  // ================================================================ out in the sun, and out of reach of a network
  function light() {
    const b = $('button[data-sun]'),
      root = document.documentElement;
    if (!b) return;
    const set = (on) => {
      root.dataset.sun = on ? 'on' : 'off';
      b.setAttribute('aria-pressed', String(on));
      $('meta[name="theme-color"]').content = on ? '#ffffff' : '#111111';
    };
    b.addEventListener('click', () => {
      const on = root.dataset.sun !== 'on';
      set(on);
      try {
        localStorage.setItem('nghe-to:nang', on ? 'on' : 'off');
      } catch {
        /* the choice lasts for this visit */
      }
    });
    b.setAttribute('aria-pressed', String(root.dataset.sun === 'on'));
  }
  function offline() {
    if (
      app.server ||
      !('serviceWorker' in navigator) ||
      !/^(https:|http:\/\/(127\.0\.0\.1|localhost)[:/])/.test(location.href) ||
      window.top !== window
    )
      return;
    const go = () =>
      navigator.serviceWorker.register('sw.js').catch(() => {
        /* the page works without it, only not offline */
      });
    // on a metered line the copy waits until someone really keeps a notebook here
    if (thin && !app.hives().length) document.addEventListener('nghe-to:entry', go, { once: true });
    else if (document.readyState === 'complete') go();
    else addEventListener('load', go, { once: true });
  }

  openHives();
  openCard();
  light();
  offline();
}
