// Nghe Tổ, the hives of a yard as its list sees them: the example yard, the keeper's own, and the whole day in one sentence.

export function start(app, K) {
  const { D, R } = app,
    { RANK, FACT, trouble, DO, first, reasonOf, needOf, lit, stateOf, dueOf, everyOf, idleOf, today } = K;
  /** The example yard: every sample recording is one hive, with the lamp its real hive showed at that hour. */
  function sampleRows() {
    return D.yard.hives.map((y) => {
      const s = D.samples.find((x) => x.id === y.id),
        bad = trouble(y.fact),
        lamp = lit({ state: y.st });
      return {
        id: y.id,
        name: `Tổ ${y.n}`,
        zone: D.yard.zones[y.zone],
        state: y.st,
        score: y.score ?? null,
        since: y.since ?? null,
        reason: lamp ? reasonOf(y.score, y.since) : '',
        title: y.st === 'none' ? 'Mới lắp máy, chưa đủ bản ghi' : first(DO[y.st][0]),
        how: y.st === 'none' ? `Cần ít nhất ${R.monitor_min_recordings} bản trong 24 giờ.` : DO[y.st][1],
        sample: s,
        at: y.at,
        truth: FACT[y.fact],
        right: String(lamp === bad),
        verdict:
          y.st === 'none'
            ? 'Lúc này máy chưa đủ bản ghi để nói gì.'
            : lamp
              ? bad
                ? 'Máy báo đúng.'
                : 'Máy báo nhầm.'
              : bad
                ? 'Máy để sót.'
                : 'Máy đúng.',
      };
    });
  }
  /** The keeper's own hives, zone after zone as they came into the notebook, by number inside a zone. */
  function ownRows() {
    const turn = [...new Set(app.hives().map((h) => h.zone || ''))],
      inOrder = [...app.hives()].sort(
        (a, b) =>
          turn.indexOf(a.zone || '') - turn.indexOf(b.zone || '') ||
          a.name.localeCompare(b.name, 'vi', { numeric: true }),
      );
    return inOrder.map((h) => {
      const s = stateOf(h),
        last = app.B.agreed(h.checks),
        due = s.hush && last?.st !== 'hush' ? null : dueOf(last), // silent since that opening: the day agreed then can wait
        idle = idleOf(h);
      return {
        id: h.id,
        name: h.name,
        zone: h.zone || '',
        state: s.state,
        hush: !!s.hush,
        native: !!s.native,
        rest: !!s.rest,
        bee: h.bee || '',
        softer: s.softer,
        score: s.mon.score,
        since: s.since ?? null,
        reason: s.reason || '',
        title: s.words[0],
        how: s.words[1],
        need: s.words[1],
        own: true,
        station: h.id.startsWith('tram:'),
        hive: h,
        ver: `${h.entries.length}:${h.entries.at(-1)?.id}:${needOf(s)}`, // changes when a recording comes in or the lamp turns: the opened hive is then told anew
        checked: last,
        due,
        // opened for this very lamp, and a day agreed for the next look: until then nobody is sent there again. A lamp
        // that has turned worse since that opening is news, and calls. After a new queen, a move or another such work only silence does.
        wait: !due && !!last?.again && (app.B.isWork(last) ? !s.hush : lit(s) && RANK[last.st] <= RANK[needOf(s)]),
        idle,
        turn: !due && s.state !== 'alarm' && idle >= everyOf(h), // not opened for longer than the keeper's own schedule
        lot: h.lot === today(),
      };
    });
  }
  /** What stands first wherever hives are named: the silent, red before amber, then the sound that has moved furthest. */
  const byNeed = (a, b) => RANK[needOf(a)] - RANK[needOf(b)] || (b.score ?? -9) - (a.score ?? -9);
  /** The day of a yard in one sentence: the list opens with it, and so does the page of a keeper with hives of his own. */
  function dayOfYard(rows) {
    const n = (s) => rows.filter((r) => r.state === s && !r.wait).length,
      due = rows.filter((r) => r.due).length,
      late = rows.filter((r) => r.turn).length,
      wait = rows.filter((r) => r.wait).length,
      some = (hush) => rows.filter((r) => r.state === 'alarm' && !!r.hush === hush && !r.due && !r.wait).length, // a hive that is due stands in its own group
      still = some(true),
      red = some(false),
      native = rows.filter((r) => r.native && !r.wait).length,
      rest = rows.filter((r) => r.rest && !r.wait && !r.due).length, // disturbed within the last day
      dark = n('none') - native - rows.filter((r) => r.rest && !r.wait).length; // too few recordings
    if (!rows.length) return 'Trại của bạn chưa có tổ nào.';
    return [
      still ? `${still} tổ gần như im tiếng, ra xem ngay.` : '',
      due ? `${due} tổ tới hẹn xem lại.` : '',
      red
        ? `${red} tổ kêu khác lúc khỏe, cần mở ra xem.`
        : due || still
          ? ''
          : native && native === rows.filter((r) => !r.wait).length
            ? `Ong nội: không tổ nào im tiếng${late ? '' : ', chưa tổ nào tới lịch mở'}.`
            : (rest || wait) && rest + wait === rows.length
              ? ''
              : dark === rows.length
                ? 'Chưa tổ nào sáng đèn.' // an unlit lamp is not a calm hive
                : n('watch')
                  ? `Chưa tổ nào phải mở. ${n('watch')} tổ cần ghi âm thêm.`
                  : `${late ? 'Hôm nay không tổ nào kêu lạ' : 'Hôm nay chưa tổ nào phải mở'}${dark ? `; ${dark} tổ chưa biết, vì chưa đủ bản ghi` : ''}.`,
      late && !red && !due && !still ? `${late} tổ tới lịch mở định kỳ.` : '',
      rest ? `${rest} tổ vừa bị xáo động, đèn nghỉ một ngày.` : '',
      wait ? `${wait} tổ chờ ngày hẹn.` : '',
    ]
      .filter(Boolean)
      .join(' ');
  }
  return { sampleRows, ownRows, byNeed, dayOfYard };
}
