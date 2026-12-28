// Nghe Tổ, what every piece of the keeper's part leans on: the words of a lamp, the line of lamps, and the state of one hive.
// The words are those of src/beehive/keeper.py, so that the page, the message and the station say the same.

const DAY = 24 * 3600e3,
  HOUR = 3600e3;
const RANK = { hush: -1, alarm: 0, deaf: 0.5, watch: 1, none: 2, native: 2, rest: 2, ok: 3 }; // hush: the lamp is red as well, for another reason (src/beehive/hush.py)
const LAMP = { alarm: 'Đỏ', watch: 'Vàng', ok: 'Xanh', none: 'Chưa sáng' };
const FACT = {
  0: 'chúa còn trong tổ',
  1: 'đã mất chúa',
  2: 'đã thả chúa mới, đàn chưa nhận',
  3: 'đàn đã nhận chúa mới',
};
const trouble = (status) => status === 1 || status === 2;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const touch = matchMedia('(pointer: coarse)').matches;
/** A tab on an iPhone or iPad: no notices there, and Safari may clear the notebook. Opened from the home screen, neither holds. */
const iosTab =
  (/iP(hone|ad|od)/.test(navigator.userAgent) ||
    (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1)) &&
  !navigator.standalone &&
  !matchMedia('(display-mode: standalone)').matches;
const thin =
  !!navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));

export function start(app) {
  const { D, R, $$, wall, KEY, demos, monitorLocal } = app;
  // what a lamp means and what to do about it, in words without a measure (src/beehive/keeper.py, as the station says it)
  const DO = D.keeper;
  const first = (t) => t.charAt(0).toUpperCase() + t.slice(1);
  /** How different the colony sounds from its healthy days: the day's score against the red line. */
  const farWord = (score) => D.keeper.far.find(([times]) => score >= times * R.monitor_threshold)?.[1] || '';
  const sinceWord = (h) => (h < 2 ? 'hôm nay' : h < 48 ? `${h} giờ nay` : `${Math.floor(h / 24)} ngày nay`);
  /** For how many hours the lamp has not been green, from the day's replay up to its last recording. */
  function sinceOf(line, ok) {
    let k = line.length - 1;
    if (k < 0 || !ok(line[k])) return null;
    while (k > 0 && ok(line[k - 1])) k--;
    return Math.round((line.at(-1).ms - line[k].ms) / HOUR);
  }
  const reasonOf = (score, since) =>
    `${first(sinceWord(Math.max(1, since ?? 1)))} đàn kêu ${farWord(score)} so với lúc khỏe.`;
  /** Why a hive is called silent, as the station says it (keeper.silence): ten decibels are a tenth of the power. */
  const silenceOf = (softer, since) =>
    `${first(sinceWord(since))} tiếng ong chưa bằng một phần ${softer >= 20 ? 'trăm' : 'mười'} lúc khỏe, dù máy vẫn ghi đều.`;
  /** What a hive asks for: the colour of its lamp, or that it has fallen silent, that its lamp rests for a day, that the machine does not hear it. */
  const needOf = (s) => ['hush', 'native', 'rest', 'deaf'].find((k) => s[k]) || s.state;
  const html = (el, s) => {
    if (el && el.dataset.was !== s) {
      el.innerHTML = s;
      el.dataset.was = s;
    }
  }; // touch the page only when something changed

  // ================================================================ the four real hives, hour by hour
  for (const d of demos) {
    d.line = (d.whole ??= monitorLocal(d.entries).series).map((s) => ({
      ...s,
      ms: wall(s.t),
      state: s.recordings < R.monitor_min_recordings ? 'none' : KEY[s.level],
    }));
    d.marks = d.entries.filter((e) => e.mark).length;
    d.log = d.demo.t.map((t, i) => [wall(t), d.demo.status[i]]);
    d.lost = wall(d.demo.events.find((e) => e.kind === 'queen_removed').t);
  }
  /** What the lamp showed at a moment, and what the keeper's log says was true. */
  function readAt(d, ms) {
    let s = null;
    for (const x of d.line) {
      if (x.ms > ms) break;
      s = x;
    }
    let fact = null;
    for (const [t, v] of d.log) {
      if (t > ms) break;
      fact = v;
    }
    if (fact != null && ms >= d.lost && fact === 0) fact = 1;
    const fresh = s && ms - s.ms < 6 * HOUR;
    return {
      state: fresh ? s.state : 'none',
      day: fresh ? s.day : null,
      recordings: fresh ? s.recordings : 0,
      fact,
      ms: fresh ? s.ms : null,
    };
  }
  const lit = (s) => s.state === 'alarm' || s.state === 'watch';
  /** The lamp over a stretch of time as coloured pieces; ``state`` says the colour at a moment. */
  function bars(t0, t1, state) {
    let out = '',
      from = t0,
      was = state(t0);
    for (let t = t0 + HOUR; t - HOUR < t1; t += HOUR) {
      const end = t >= t1,
        s = end ? null : state(t);
      if (s === was) continue;
      const to = Math.min(t, t1);
      out += `<i data-st="${was}" style="left:${(((from - t0) / (t1 - t0)) * 100).toFixed(2)}%;width:${(((to - from) / (t1 - t0)) * 100).toFixed(2)}%"></i>`;
      from = to;
      was = s;
    }
    return out;
  }
  const EVENT = {
    queen_removed: ['Bắt chúa', 'Bắt chúa'],
    queen_introduced: ['Thả chúa mới', 'Thả mới'],
    queen_accepted: ['Đàn nhận chúa', 'Đàn nhận'],
  };
  /** What the keeper did to a sample hive, as lines over its bar of lamps. */
  const deeds = (d, t0, t1) =>
    d.demo.events
      .map((e) => [wall(e.t), EVENT[e.kind]])
      .filter(([t]) => t > t0 && t < t1)
      .map(
        ([t, [long, short]]) =>
          `<b style="left:${(((t - t0) / (t1 - t0)) * 100).toFixed(2)}%" data-t="${long}" data-s="${short}"${t > t0 + 0.72 * (t1 - t0) ? ' data-edge="r"' : ''}></b>`,
      )
      .join('');
  /** The names over the bar: whole while they fit, then short, then short with the second one a row higher. */
  let ruler;
  function squeeze(track) {
    ruler ??= document.createElement('canvas').getContext('2d');
    const marks = $$('b', track).map((b) => ({ b, f: getComputedStyle(b, '::before') })),
      meet = (key) => {
        let end = -Infinity;
        return marks.some(({ b, f }) => {
          ruler.font = `${f.fontWeight} ${f.fontSize} ${f.fontFamily}`;
          const x = (parseFloat(b.style.left) / 100) * track.clientWidth,
            wide = ruler.measureText(b.dataset[key]).width + 6,
            from = b.dataset.edge === 'r' ? x - wide : x,
            hit = from < end + 5;
          end = Math.max(x, from + wide);
          return hit;
        });
      };
    track.dataset.names = !meet('t') ? 'whole' : !meet('s') ? 'short' : 'rows';
    track.parentElement.toggleAttribute('data-rows', track.dataset.names === 'rows'); // the line makes room for the second row
  }
  /** Why the lamp of a sample hive is not green at a moment, in the keeper's words; '' when it is. */
  function reasonAt(d, r) {
    if (r.day == null || !lit(r)) return '';
    return reasonOf(
      r.day,
      sinceOf(
        d.line.filter((s) => s.ms <= r.ms),
        lit,
      ),
    );
  }

  const WORKS = D.keeper.works, // what else is done to a hive in a year, and what its lamp does then
    FOUND = {
      ...D.keeper.found,
      ...Object.fromEntries(Object.entries(WORKS).map(([k, w]) => [k, `vừa ${w.told}`])),
    };
  /** 'lúc 08:00 ngày 28/12', as the station writes a moment into a sentence. */
  const momentOf = (t) => `${t.slice(11, 16)} ngày ${t.slice(8, 10)}/${t.slice(5, 7)}`;
  const lostQueen = (c) => ['none', 'cells', 'laying'].includes(c.found);
  const today = () => app.B.localTime(Date.now()).slice(0, 10);

  // ================================================================ a hive of one's own: its lamp, its appointments, its last opening
  const heard = new WeakMap(); // a hive -> what its recordings say, kept until they change
  /** The day of one hive, worked out once: a hundred hives over three months are 216,000 recordings, and the list is drawn anew
   *  every minute and at every recording that comes in. */
  function hearing(h) {
    const own = app.B.counting(h);
    let marks = 0,
      scores = 0;
    own.forEach((e, i) => {
      if (e.mark) marks += i + 1;
      scores += ((Number(e.score_raw) || 0) + (Number(e.loud) || 0) / 7) * ((i % 89) + 1); // two recordings that change places change the sum
    });
    const key = `${own.length} ${marks} ${scores} ${own.at(-1)?.t}`;
    let d = heard.get(h);
    if (d?.key !== key) {
      const { series, ...mon } = monitorLocal(own), // the line of all its days is heavy, and only the opened hive shows it
        line = series.map((x) => ({
          ms: wall(x.t),
          state: x.recordings < R.monitor_min_recordings ? 'none' : KEY[x.level],
        }));
      d = {
        key,
        mon,
        since: sinceOf(line, lit),
        last: own.reduce((a, e) => Math.max(a, wall(e.t) || 0), 0),
        clear: own.reduce((a, e) => (e.score_raw == null ? a : Math.max(a, wall(e.t) || 0)), 0), // the last one in which bees were heard
        hush: app.hushed(own),
        well: own.reduce((a, e) => (e.mark && e.t > a ? e.t : a), ''), // when its healthy sound was taken
        pressed: !!app.pressedOf(h),
      };
      heard.set(h, d);
    }
    return d;
  }
  function stateOf(h, now = Date.now()) {
    // a hive of the keeper's own notebook, in words he can act on
    const { mon, since, last, clear, hush, pressed } = hearing(h),
      local = now - new Date(now).getTimezoneOffset() * 60e3,
      old = (local - last) / DAY;
    const checked = app.B.agreed(h.checks),
      { since: from, well } = app.B.renewed(h.checks),
      rest = app.B.resting(h.checks, D.keeper.rest, new Date(local).toISOString().slice(0, 16));
    if (
      well &&
      mon.mark_recordings < R.mark_hours &&
      !(mon.mark_recordings && (old > 1.5 || h.bee === 'noi')) // no lamp for native bees: their healthy sound only tells when they fall silent
    )
      return {
        state: 'none',
        mon,
        checked,
        words: [
          'Đang lấy tiếng lúc khỏe',
          `Từ ${momentOf(from)}, mỗi giờ một bản: đã có ${mon.mark_recordings} trong ${R.mark_hours} bản. Đủ rồi thì mọi ngày sau so với tiếng này.`,
        ],
      };
    if (mon.status === 'need_mark')
      return {
        state: 'none',
        mon,
        checked,
        words: [
          'Lấy tiếng lúc khỏe',
          `Chọn ngày khô ráo, tắt máy nổ và loa ở gần. Mở tổ, thấy chúa hoặc trứng mới thì ghi vào sổ rồi bấm “Lưu, lấy tiếng khỏe từ giờ”: ${R.mark_hours} bản ghi sau đó là tiếng để so.`,
        ],
      };
    if (old > 1.5 && h.id.startsWith('tram:')) {
      // at a station recordings come by themselves: none for so long, and the recorder has stopped. A card is simply not here yet
      return {
        state: 'none',
        deaf: true,
        mon,
        checked,
        reason: `Không có bản ghi mới từ ${momentOf(new Date(last).toISOString())}.`,
        words: ['Không có bản ghi mới', DO.deaf[1]],
      };
    }
    if (hush && old <= 1.5) {
      const hours = Math.round((last - wall(hush.since)) / HOUR);
      return {
        state: 'alarm',
        hush: true,
        mon,
        checked,
        since: hours,
        softer: hush.softer,
        reason: silenceOf(hush.softer, hours),
        words: [first(DO.hush[0]), DO.hush[1]],
      };
    }
    if (rest && old <= 1.5 && h.bee !== 'noi')
      return {
        state: 'none',
        rest: true,
        mon,
        checked,
        words: [
          'Đèn nghỉ một ngày',
          `${first(FOUND[rest.found])} lúc ${momentOf(rest.t)}, đàn còn xáo động: để yên. Từ ${momentOf(rest.until)} đèn mới đáng tin.`,
        ],
      };
    if (old <= 1.5 && last - clear > 1.5 * DAY)
      return {
        state: 'none',
        deaf: true,
        mon,
        checked,
        reason: `Máy vẫn ghi, mà từ ${momentOf(new Date(clear).toISOString())} không bản nào nghe rõ tiếng ong.`,
        words: ['Không nghe rõ ong', DO.deaf[1]],
      };
    if (h.bee === 'noi')
      return {
        state: 'none',
        native: true, // no lamp: the model has only heard the western bee (reports/tables/round31_higher_hum.csv)
        mon,
        checked,
        words: [
          first(DO.native[0]),
          old > 1.5
            ? `${DO.native[1]} Bản cuối đã ${Math.round(old)} ngày trước: có ghi đều thì máy mới biết tổ im tiếng.`
            : DO.native[1],
        ],
      };
    if (mon.status === 'need_recordings')
      return {
        state: 'none',
        mon,
        words: ['Ghi tiếng hôm nay', `Đã có tiếng lúc khỏe. Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.`],
      };
    if (old > 1.5)
      return {
        state: 'none',
        mon,
        words: ['Ghi lại hôm nay', `Bản cuối đã ${Math.round(old)} ngày trước, đèn cũ không còn đúng.`],
      };
    if (mon.recordings < R.monitor_min_recordings)
      return {
        state: 'none',
        mon,
        words: ['Ghi cho đủ', `24 giờ qua mới có ${mon.recordings} bản, cần ${R.monitor_min_recordings}.`],
      };
    const state = KEY[mon.status],
      doubt = pressed
        ? `tệp ghi bị nén mạnh quá. ${app.B.KEEP_WHOLE}`
        : mon.mark_recordings * 2 < R.mark_hours // round 36: two healthy sounds of three recordings disagree in 48 of 100 hours, of twelve in 36
          ? `tiếng lúc khỏe mới có ${mon.mark_recordings} trong ${R.mark_hours} bản.`
          : mon.confident
            ? ''
            : 'mới lệch vừa tới mức báo.';
    return {
      state,
      mon,
      checked,
      since,
      reason: lit({ state }) ? reasonOf(mon.score, since) : '',
      words: [first(DO[state][0]), doubt ? `${DO[state][1]} Chưa chắc lắm: ${doubt}` : DO[state][1]],
    };
  }
  /** Words as they are said: "3-4 cm" is "3 đến 4 xăng ti mét", "24/01 08:30" is "ngày 24 tháng 1, 8 giờ 30". */
  const said = (t) =>
    t
      .replace(/<[^>]+>/g, '')
      .replace(
        /(?:ngày )?\b(\d{1,2})\/(\d{1,2})\b( (?=\d))?/g,
        (_, d, m, on) => `ngày ${+d} tháng ${+m}${on ? ', ' : ''}`,
      )
      .replace(/\b(\d{1,2}):(\d\d)\b/g, (_, h, m) => `${+h} giờ${+m ? ` ${+m}` : ''}`)
      .replace(/(\d) ?[-–] ?(?=\d)/g, '$1 đến ')
      .replace(/(\d) (cm|mm|ml)\b/g, (_, n, u) => `${n} ${{ cm: 'xăng ti mét', mm: 'mi li mét', ml: 'mi li lít' }[u]}`);
  /** The phone reads aloud where it has a Vietnamese voice: for wet hands and tired eyes. */
  const reader = (() => {
    const on = 'speechSynthesis' in window,
      find = () => (on ? speechSynthesis.getVoices().find((v) => /^vi/i.test(v.lang)) : null);
    return {
      can: () => !!find(),
      talking: () => on && speechSynthesis.speaking,
      stop() {
        if (on) speechSynthesis.cancel();
      },
      say(text) {
        speechSynthesis.cancel();
        // one sentence at a time: a long text in one piece is cut off after some seconds in Chrome
        for (const part of said(text).match(/[^.?!]+[.?!]*/g) || []) {
          const u = new SpeechSynthesisUtterance(part.trim());
          u.voice = find();
          u.lang = 'vi-VN';
          u.rate = 0.95;
          speechSynthesis.speak(u);
        }
      },
      /** Now, and again whenever the list of voices has come in. */
      ready(f) {
        f();
        if (on) speechSynthesis.addEventListener?.('voiceschanged', f);
      },
    };
  })();
  // an appointment with a hive: what its button says, and what the calendar will say
  const BOOK = {
    hush: ['Hẹn giờ ra xem', (n) => `Ra xem ${n}: còn ong không, micro có rơi không`],
    alarm: ['Hẹn giờ mở', (n) => `Mở ${n}: tìm ong chúa, trứng mới, mũ chúa`],
    watch: ['Hẹn giờ ghi', (n) => `Ghi âm thêm ${n}`],
    deaf: ['Hẹn giờ ra xem', (n) => `Ra xem ${n}: ong còn ra vào không, micro và máy ghi còn tốt không`],
  };
  /** A day agreed at the last opening: due once it has come. */
  const dueOf = (c) => {
    if (!c?.again) return null;
    const left = Math.round((new Date(`${c.again}T00:00`) - new Date(new Date().toDateString())) / DAY);
    return left <= 0 ? { ask: c.ask, late: -left } : null;
  };
  /** Opened for this very lamp, and a day agreed for the next look: until then nobody is sent there again. A lamp that has turned worse since that
   *  opening is news, and calls. After a new queen, a move or another such work only silence does. The same rule: ``waits`` in src/beehive/openings.py. */
  const waits = (last, s) =>
    !!last?.again &&
    ((s.hush && last.st !== 'hush') || !dueOf(last)) &&
    (app.B.isWork(last) ? !s.hush : lit(s) && RANK[last.st] <= RANK[needOf(s)]);
  const dayOf = (date) => `${date.slice(8)}/${date.slice(5, 7)}`;
  /** What to do with a hive of one's own now, in words: a day agreed at its last opening goes before what the lamp says, wherever the hive is spoken of. */
  function askOf(h, s = stateOf(h)) {
    const last = app.B.agreed(h.checks),
      due = s.hush && last?.st !== 'hush' ? null : dueOf(last), // silent since that opening: the day agreed then can wait
      wait = waits(last, s);
    return {
      last,
      due,
      wait,
      title: due ? 'Tới hẹn xem lại' : wait ? 'Chờ ngày hẹn' : s.words[0],
      how: due
        ? `${due.late ? `Quá hẹn ${due.late} ngày` : 'Hẹn hôm nay'}, mở ra xem: ${due.ask}`
        : wait
          ? `Khoan mở lại. Hẹn ${dayOf(last.again)}: ${last.ask}`
          : s.words[1],
    };
  }
  /** The group of the day's list in which a hive of one's own stands: one, and the same wherever hives are counted. */
  const groupOf = (h, s = stateOf(h)) => {
    const { due, wait } = askOf(h, s);
    return due ? 'due' : wait ? 'wait' : needOf(s);
  };
  // ---- the regular opening, which a green lamp does not replace: the page counts the days, so that nobody has to
  const EVERY = [7, 10, 14, 21, 30, 45, 60],
    SAVED = 'nghe-to:lich';
  let every = null; // days, as the keeper has set them
  // until he does: the month in which mites want to be counted once; for native bees, which have no lamp, the week of FAO's look for queen cells
  const everyOf = (r) => every ?? (r.bee ? 7 : 30);
  try {
    every = EVERY.find((d) => d === Number(localStorage.getItem(SAVED))) || null;
  } catch {
    /* a browser that keeps nothing: a month, then */
  }
  /** Days since somebody looked into a hive: its last opening in the notebook, or its healthy sound, for which it was opened too. Taking honey is no look. */
  const idleOf = (h) => {
    const t = [(h.checks || []).filter((c) => !app.B.isWork(c)).at(-1)?.t || '', hearing(h).well].sort().at(-1),
      noon = (date) => new Date(`${date}T12:00`);
    return t ? Math.round((noon(today()) - noon(t.slice(0, 10))) / DAY) : null;
  };
  const lower = (z) => z.replace(/^Khu /, 'khu ');
  const inZone = (r) => `${r.name}${r.zone ? `, ${lower(r.zone)}` : ''}`;
  return {
    DAY,
    HOUR,
    RANK,
    LAMP,
    FACT,
    trouble,
    reduced,
    touch,
    iosTab,
    thin,
    DO,
    first,
    farWord,
    sinceWord,
    reasonOf,
    needOf,
    html,
    readAt,
    lit,
    bars,
    deeds,
    squeeze,
    reasonAt,
    FOUND,
    WORKS,
    lostQueen,
    today,
    hearing,
    stateOf,
    reader,
    BOOK,
    dueOf,
    waits,
    askOf,
    groupOf,
    EVERY,
    everyOf,
    idleOf,
    dayOf,
    inZone,
    /** How often the whole yard is opened, in days; null until the keeper has said so. */
    get every() {
      return every;
    },
    setEvery(days) {
      every = days;
      try {
        localStorage.setItem(SAVED, String(days));
      } catch {
        /* then it holds until the page is closed */
      }
    },
    visit: null, // opening a hive (visit.js), once it is here
    card: null, // a memory card, a new yard, the notebook in a file (card.js), once it is here
  };
}
