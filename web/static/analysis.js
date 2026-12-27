// Nghe Tổ, one analysis as the technical part shows it: a recording of the notebook, or a sample. Its verdict, its windows, its picture, its sound.

export function start({
  $,
  $$,
  D,
  W,
  B,
  S,
  WS,
  esc,
  num,
  pct,
  KEY,
  LAMP,
  SHORT,
  STATE_VI,
  LIGHT,
  mmss,
  oneFlag,
  meter,
}) {
  const cellKey = (w) => (w.silent || w.label === 'nobee' ? 'none' : w.label === 'queenright' ? 'ok' : 'alarm');
  function analysisHTML(a, meta) {
    const v = a.verdict;
    const st = KEY[v.status] || 'none';
    const own = v.mode === 'own_mark';
    const ws = Math.round(a.window_seconds || WS);
    const counts = { ok: 0, alarm: 0, none: 0 };
    for (const w of a.windows) counts[cellKey(w)]++;
    const flags = [
      ...(v.close_call || []).map((k) => oneFlag(k, a)),
      ...(a.pressed ? [`Tệp nén ${Math.round(a.pressed)} kbps: điểm có thể lệch vì tệp. ${B.KEEP_WHOLE}`] : []),
    ]
      .map((x) => `<li>${esc(x)}</li>`)
      .join('');
    const scored = v.score != null && v.threshold != null;
    const scale = scored
      ? meter(v.score, [{ v: v.threshold, name: 'ngưỡng' }], own ? -1.5 : 0, own ? 2 : 1, 'điểm')
      : '';
    const cells = a.windows
      .map((w, i) => `<i data-i="${i}" data-st="${cellKey(w)}"${w.sure ? '' : ' data-unsure'}></i>`)
      .join('');
    const notes = (a.sensors?.notes || [])
      .map((n) => `<li data-lv="${esc(n.level)}"><i></i><span>${esc(n.text)}</span></li>`)
      .join('');
    const map = W.mapOf(a.why, a.windows, meta.band),
      spot = map.hot && a.windows[map.hot.i];
    return `<div class="hv-open"><div class="hv-open__a">
    <div><p class="hv-title">${esc(meta.title)}</p><p class="hv-meta">${esc(meta.sub)}</p>${meta.yard ? `<p class="hv-meta">Ở trại ví dụ: <b>${esc(meta.yard)}</b>. <a href="#mo-to" data-to-visit="${esc(meta.row)}">Xem tổ này trong 3D</a></p>` : ''}</div>
    ${meta.audio ? `<audio class="hv-audio" controls preload="none" src="${esc(meta.audio)}"></audio>` : ''}
    ${meta.audio && meta.well ? `<div class="hv-ab" role="group" aria-label="So với tiếng lúc tổ khỏe"><button type="button" class="hv-btn hv-btn--sm" data-ab="${esc(meta.audio)}" aria-pressed="true">Bản ghi này</button><button type="button" class="hv-btn hv-btn--sm" data-ab="${esc(meta.well)}" aria-pressed="false">Lúc tổ khỏe</button></div>` : ''}
    ${meta.day ? `<p class="hv-log hv-log--day" data-st="${meta.day.st}"><span>Đèn của tổ, tính cả 24 giờ</span><b><i class="fd-lamp"></i>${LIGHT[meta.day.st]}${meta.day.score != null ? `, điểm ngày ${num(meta.day.score)}` : ''}</b></p>` : ''}
    ${meta.log ? `<p class="hv-log"><span>Sổ nuôi ghi</span><b>${esc(meta.log)}</b></p><p class="hv-ref">Kết luận dưới đây chỉ của riêng phút này, do bản Nghe Tổ chưa từng nghe tổ ${esc(meta.hive)} đưa ra. Đèn của tổ dựa vào cả ngày, nên hai bên có lúc khác nhau.</p>` : ''}
    <div class="hv-verdict" data-st="${st}">
      <div class="hv-verdict__top"><span class="hv-chip" data-st="${st}">${LAMP[v.status] || SHORT[v.status] || esc(v.status)}</span>${v.confident && !a.pressed ? '' : '<span class="hv-chip hv-chip--plain">Chưa chắc</span>'}</div>
      <p class="hv-verdict__title">${esc(v.title)}</p>
      <p class="hv-verdict__why">${esc(v.meaning)}</p>
      <p class="hv-verdict__act">${esc(v.action)}</p>
      ${v.note ? `<p class="hv-verdict__note">${esc(v.note)}</p>` : ''}
    </div>
    </div><div class="hv-open__b">
    ${scored ? `<div class="hv-block"><p class="hv-block__t">${own ? `Điểm so với mốc của tổ (mốc ${num(v.mark)})` : 'Điểm khi tổ chưa có mốc'}</p>${scale}</div>` : ''}
    ${flags ? `<ul class="hv-flags">${flags}</ul>` : ''}
    ${
      a.windows.length
        ? `<div class="hv-block">
      <p class="hv-block__t">Từng đoạn ${ws} giây</p>
      <ul class="hv-legend"><li><i class="hv-key hv-key--st" data-st="ok"></i>Nghe như có chúa <b>${counts.ok}</b></li><li><i class="hv-key hv-key--st" data-st="alarm"></i>Nghe như có vấn đề <b>${counts.alarm}</b></li><li><i class="hv-key hv-key--st" data-st="none"></i>Vắng tiếng ong <b>${counts.none}</b></li></ul>
      ${a.picture ? `<div class="hv-spec"><img src="${esc(a.picture)}" alt="Ảnh phổ của bản ghi: tần số theo thời gian" loading="lazy" decoding="async">${map.html}</div>` : ''}
      <div class="hv-strip" data-strip${a.windows.length > 120 ? ' data-many' : ''}>${cells}</div>
      <div class="hv-axis"><span>0:00</span><span>${mmss((a.duration_s || 0) / 2)}</span><span>${mmss(a.duration_s || 0)}</span></div>
      <p class="hv-detail" data-detail>Rê chuột hoặc chạm vào dải màu để xem từng đoạn.</p>
      ${spot ? `<p class="hv-hot"><span>Chỗ đẩy điểm lên nhiều nhất${meta.band === map.hot.g ? ' trong dải làm đèn đổi màu' : ''}: <b>${mmss(spot.start)}–${mmss(spot.end)}</b>, <b>${D.bands[map.hot.g][0]}</b>.</span>${meta.audio ? `<button type="button" class="hv-btn hv-btn--sm" data-hear="${spot.start},${spot.end}" aria-pressed="false">Nghe chỗ này</button>` : ''}</p>` : ''}
    </div>`
        : ''
    }
    ${notes ? `<div class="hv-block"><p class="hv-block__t">Ghi chú từ cảm biến</p><ul class="hv-notes">${notes}</ul></div>` : ''}
    ${a.trace_id ? `<p class="hv-ref">Mã truy vết: <code>${esc(a.trace_id)}</code></p>` : ''}
  </div></div>`;
  }
  function wireStrip(host, a) {
    const strip = $('[data-strip]', host),
      detail = $('[data-detail]', host);
    if (!strip || !detail) return;
    const rest = detail.textContent;
    const show = (ev) => {
      const i = ev.target.dataset?.i;
      if (i == null) return;
      const w = a.windows[+i];
      detail.innerHTML = `<b>${mmss(w.start)}–${mmss(w.end)}</b> ${Object.entries(STATE_VI)
        .map(([k, name]) => `${name} ${pct(w.p[k])}`)
        .join(' · ')} · tiếng ong ${pct(w.p_bee)}${w.sure ? '' : ' · máy chưa chắc'}`;
    };
    strip.onpointermove = show;
    strip.onclick = show;
    strip.onpointerleave = (ev) => {
      if (ev.pointerType === 'mouse') detail.textContent = rest;
    };
  }
  /** The two buttons beside a recording's sound: that very place again and again, and the same hive when it was well. */
  function wireSound(host) {
    const audio = $('.hv-audio', host),
      hear = $('[data-hear]', host);
    if (!audio) return;
    S.playable(audio.src).then(
      (src) => {
        if (src !== audio.src) audio.src = src;
      },
      () => {}, // no line: the player itself says it has nothing to play
    );
    let piece = null;
    const calm = () => {
      piece = null;
      if (hear) {
        hear.setAttribute('aria-pressed', 'false');
        hear.textContent = 'Nghe chỗ này';
      }
    };
    audio.addEventListener('timeupdate', () => {
      if (piece && (audio.currentTime >= piece[1] || audio.currentTime < piece[0] - 0.6)) audio.currentTime = piece[0];
    });
    audio.addEventListener('ended', () => {
      if (piece) {
        audio.currentTime = piece[0];
        audio.play().catch(calm);
      }
    });
    audio.addEventListener('pause', () => {
      if (!audio.ended) calm();
    });
    if (hear)
      hear.onclick = () => {
        if (piece) {
          audio.pause();
          return;
        }
        piece = hear.dataset.hear.split(',').map(Number);
        hear.setAttribute('aria-pressed', 'true');
        hear.textContent = 'Dừng';
        const go = () => {
          audio.currentTime = piece ? piece[0] : 0;
        };
        if (audio.readyState) go();
        else audio.addEventListener('loadedmetadata', go, { once: true });
        audio.play().catch(calm);
      };
    $$('[data-ab]', host).forEach((b) => {
      b.onclick = async () => {
        if (b.getAttribute('aria-pressed') === 'true') return;
        $$('[data-ab]', host).forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
        const src = await S.playable(b.dataset.ab).catch(() => b.dataset.ab);
        if (b.getAttribute('aria-pressed') !== 'true') return; // the other one was pressed meanwhile
        const t = audio.currentTime,
          on = !audio.paused,
          keep = piece;
        audio.src = src;
        audio.addEventListener(
          'loadedmetadata',
          () => {
            audio.currentTime = Math.min(t, Math.max(0, (audio.duration || t) - 0.3));
          },
          { once: true },
        );
        if (on)
          audio
            .play()
            .then(() => {
              if (keep && hear) {
                piece = keep;
                hear.setAttribute('aria-pressed', 'true');
                hear.textContent = 'Dừng';
              }
            })
            .catch(calm);
        else audio.load();
      };
    });
  }
  return { analysisHTML, wireStrip, wireSound };
}
