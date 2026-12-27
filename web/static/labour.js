// Nghe Tổ, the hours a yard saves and what they are worth, counted with the keeper's own numbers. web/build_page.py writes the same answers
// into the page before anything is moved; tests/test_page.py holds the two together.

/** The answer of the hours: what a month takes now, what it takes with the reminders, and what is left over. */
export function saved({ n, r, c, full, best, worst, h, span }) {
  const w = (x) => `${Math.min(100, Math.max(1, (x / full) * 100)).toFixed(1)}%`,
    left = (x) => Math.max(0, full - x);
  return `<p class="fd-save"><b>${r > 1 ? `${span(left(worst), left(best))} giờ` : '0 giờ'}</b><span>đỡ được mỗi tháng cho trại ${n} tổ</span></p><ul class="fd-bars"><li><p><span>Mở cả trại mọi lượt</span><b>${h(full)} giờ</b></p><div class="fd-bar"><i style="--w:100%"></i></div></li><li><p><span>Một lượt cả trại, còn lại mở theo lời nhắc${c ? ', cộng công lấy thẻ' : ''}</span><b>${span(best, worst)} giờ</b></p><div class="fd-bar fd-bar--with"><u style="--w:${w(worst)}"></u><i style="--w:${w(best)}"></i></div></li></ul>`;
}

/** Money given in thousands of dong, as the page rounds it: to ten thousand below a million, then to a hundred thousand. */
export function dong(low, high = low) {
  const one = (k) =>
      k < 995
        ? [k >= 5 ? `${Math.floor(k / 10 + 0.5) * 10}.000` : '0', 'đồng']
        : [String(Math.floor(k / 100 + 0.5) / 10).replace('.', ','), 'triệu đồng'],
    [a, unit] = one(low),
    [b, last] = one(high);
  return a === b && unit === last
    ? `${b} ${last}`
    : unit === last
      ? `${a} đến ${b} ${last}`
      : `${a} ${unit} đến ${b} ${last}`;
}

/** What the hours saved at one hive are worth after two years, against the price of each recorder. A box that serves k hives (`share`) is
 *  carried to the next one every day, a minute each time, instead of the walk for the cards (`card`, minutes a month at one hive). */
export function worth({ n, full, best, worst, wage, kits, share = [], card = 0 }) {
  const minutes = [worst, best].map((x) => ((full - x) / n) * 60),
    money = (list) => list.map((x) => (Math.max(0, x) / 60) * 12 * 2 * wage),
    w = (x, price) => `${Math.min(100, (x / price) * 100).toFixed(1)}%`,
    bar = (name, price, has) => {
      const [a, b] = has.map((x) => Math.min(100, Math.floor((x / price) * 100 + 0.5)));
      return `<li><p><span>${name}</span><b>${a === 100 ? 'trả hết' : a === b ? `${b}%` : `${a} đến ${b}%`}</b></p><div class="fd-bar fd-bar--with"><u style="--w:${w(has[1], price)}"></u><i style="--w:${w(has[0], price)}"></i></div></li>`;
    };
  return {
    sum: dong(...money(minutes)),
    bars: kits.map(([name, price]) => bar(name, price, money(minutes))).join(''),
    share: share
      .map(([name, late, price, k]) =>
        bar(`${name}<small>${late}</small>`, price, money(minutes.map((x) => x + card - 30 / k))),
      )
      .join(''),
  };
}

export function start(app, K) {
  const { $ } = app,
    { touch, html, lazy3d, base, tag } = K;
  const box = $('[data-lab]');
  if (!box) return;
  const lo = Number(box.dataset.lo) / 100,
    hi = Number(box.dataset.hi) / 100,
    red = Number(box.dataset.red) / 100,
    get = (k) => $(`[data-lab-${k}]`),
    out = $('[data-lab-out]'),
    key = $('[data-lab-key]'),
    cap = $('[data-lab-cap]'),
    host = $('[data-lab3d]'),
    kits = JSON.parse($('[data-pay]').dataset.kits),
    share = JSON.parse($('[data-share]').dataset.share),
    most = touch ? 60 : 150;
  let hives = [];
  const yard = lazy3d(host, (S) => S.mountYard(host, { base, tag, hives, max: most, el: 0.62, az: 0.5, bees: 0 })),
    put = (s) => s.set(hives);
  const h = (x) =>
      x >= 10
        ? String(Math.round(x)).replace(/\B(?=(\d{3})+$)/g, '.')
        : String(Math.round(x * 2) / 2).replace('.', ','),
    span = (a, b) => (h(a) === h(b) ? h(a) : `${h(a)} đến ${h(b)}`);
  function draw() {
    const n = Number(get('n').value),
      m = Number(get('m').value),
      r = Number(get('r').value),
      c = Number(get('c').value),
      wage = Number(get('w').value);
    $('[data-lab-n-out]').textContent = n;
    $('[data-lab-m-out]').textContent = `${m} phút`;
    $('[data-lab-r-out]').textContent = `${r} lượt`;
    $('[data-lab-c-out]').textContent = c ? `${h(c)} phút` : '0, có trạm';
    $('[data-lab-w-out]').textContent = dong(wage);
    const full = (n * m * r) / 60,
      some = (f) => (n * (m * (1 + (r - 1) * f) + c * r)) / 60,
      a = Math.round(n * lo),
      b = Math.round(n * hi);
    html(out, saved({ n, r, c, full, best: some(lo), worst: some(hi), a, b, h, span }));
    const pay = worth({ n, full, best: some(lo), worst: some(hi), wage, kits, share, card: c * r });
    $('[data-pay-sum]').textContent = pay.sum;
    html($('[data-pay-bars]'), pay.bars);
    html($('[data-share-bars]'), pay.share);
    key.textContent =
      r < 2
        ? 'Mỗi tháng chỉ mở một lượt thì không đỡ giờ nào; cái được là biết sớm hơn giữa hai lần mở.'
        : full <= some(lo)
          ? 'Công lấy thẻ ăn hết phần đỡ được. Để trạm ở trại tự lấy tiếng thì mới lợi.'
          : `Trại ${n} tổ, mở ${r} lượt mỗi tháng: đỡ khoảng ${span(Math.max(0, full - some(hi)), full - some(lo))} giờ mỗi tháng.`;
    const each = Math.ceil(n / most),
      shown = Math.round(n / each),
      flagged = Math.round(shown * lo),
      alarmed = Math.round(shown * red),
      pick = Array.from({ length: shown }, (_, i) => [(i * 0.754877666 + 0.31) % 1, i])
        .sort((p, q) => p[0] - q[0])
        .map((p) => p[1]),
      turn = new Map(pick.map((i, k) => [i, k]));
    hives = Array.from({ length: shown }, (_, i) => ({
      state: turn.get(i) < alarmed ? 'alarm' : turn.get(i) < flagged ? 'watch' : 'ok',
    }));
    yard.with(put);
    cap.innerHTML = `Một lượt: máy nhắc <b>${a === b ? a : `${a} đến ${b}`} tổ</b>, không phải mở cả ${n} tổ.${each > 1 ? ` Mỗi thùng trong hình là ${each} tổ.` : ''}`;
  }
  for (const k of ['n', 'm', 'r', 'c', 'w']) get(k).addEventListener('input', draw);
  draw();
}
