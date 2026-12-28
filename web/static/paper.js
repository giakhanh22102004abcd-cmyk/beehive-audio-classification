// What the page puts on paper: the list of the day, a label for every hive, a sheet for the wall of the shed, and one for the day the
// recorders are put in.
// It is loaded when somebody prints, and works without a network like the rest of the page.

const pad2 = (n) => String(n).padStart(2, '0');

/** One thing on paper; the page itself steps aside while the browser prints. */
async function put(kind, inside) {
  document.querySelector('.fd-paper')?.remove();
  const el = document.createElement('div'),
    root = document.documentElement;
  el.className = `fd-paper fd-paper--${kind}`;
  el.innerHTML = inside;
  document.body.append(el);
  await Promise.all([...el.querySelectorAll('img')].map((i) => i.decode().catch(() => {})));
  root.classList.add('fd-print');
  addEventListener(
    'afterprint',
    () => {
      root.classList.remove('fd-print');
      el.remove();
    },
    { once: true },
  );
  print();
}

export function start({ esc, keyOf, LAMP, RANK, DO, day, whole, drawn, acts, picture, scene, door }) {
  /** The list of the day: first the hives to open, numbered in the order of the round, with boxes to tick beside each. */
  const list = (rows, round) => {
    const turn = (r) => (round.includes(r) ? round.indexOf(r) : 1e3 + RANK[r.state] * 100),
      told = (r) =>
        r.turn && round.includes(r)
          ? `<b>Tới lịch mở định kỳ.</b> ${r.idle} ngày chưa mở. Nhìn cả bệnh và ve.`
          : `<b>${esc(r.title)}.</b> ${esc(r.reason)} ${esc(r.how)}`,
      d = new Date();
    return put(
      'list',
      `<h1>Trại hôm nay, ${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}/${d.getFullYear()}</h1><p>Máy chỉ nhắc, có thể sai. Mở tổ xong, đánh dấu vào ô để so lại.</p><table><thead><tr><th>Lượt</th><th>Tổ</th><th>Khu</th><th>Đèn</th><th class="fd-reason">Vì sao, làm gì</th><th class="fd-tick">Thấy chúa, trứng mới</th><th class="fd-tick">Không thấy chúa</th><th class="fd-tick">Nghi bệnh</th></tr></thead><tbody>${rows
        .slice()
        .sort((a, b) => turn(a) - turn(b))
        .map(
          (r) =>
            `<tr><td>${round.includes(r) ? round.indexOf(r) + 1 : ''}</td><td><b>${esc(r.name)}</b></td><td>${esc(r.zone || '')}</td><td>${LAMP[r.state]}</td><td>${told(r)}</td><td></td><td></td><td></td></tr>`,
        )
        .join('')}</tbody></table>`,
    );
  };

  /** The address that opens one hive on any phone holding the yard's notebook: by its zone and name, not by a number of this machine. */
  const linkTo = (h) => {
    const page = new URL('./', own() ? `${door}/` : location.href),
      key = [h.zone, h.name].filter(Boolean).map(keyOf).join('/');
    return `${page.origin}${page.pathname}?to=${key || encodeURIComponent(h.id)}#mo-to`;
  };
  /** This machine's own name for itself leads another phone nowhere; ``door`` is the name a station gives to the phones of its Wi-Fi. */
  const own = () =>
    !/^https?:$/.test(location.protocol) || /^(localhost|127\.|0\.0\.0\.0|\[)|\.localhost$/.test(location.hostname);

  /** Two labels in a row, four rows on a sheet: the number to be read from ten steps away, the code to open that hive's notebook. */
  async function labels(hives) {
    const plain = own() && !door;
    await put(
      'labels',
      hives
        .map((h) => {
          const [, word, number] = /^(Tổ|Thùng|Đàn) (\S{1,4})$/.exec(h.name) || [null, '', h.name],
            to = plain ? '' : linkTo(h);
          return `<section class="fd-label"><div class="fd-label__name" data-long="${number.length > 4 ? 'yes' : number.length}"><span>${esc([h.zone, h.zone ? word.toLowerCase() : word].filter(Boolean).join(', '))}</span><b>${esc(number)}</b></div>${
            to
              ? `<div class="fd-label__code" data-to="${esc(to)}">${drawn(to, `Mã mở sổ của ${esc(h.name)}`)}<span>Quét để mở sổ của tổ này</span></div>`
              : ''
          }</section>`;
        })
        .join(''),
    );
    const sheets = Math.ceil(hives.length / 8);
    return `Đã xếp ${hives.length} nhãn lên ${sheets} tờ A4. Cắt theo nét đứt, ép nhựa rồi ghim ở vách, ngay dưới nắp.${
      plain
        ? ' Trang đang mở bằng địa chỉ riêng của máy này nên nhãn không có mã quét. Muốn có mã, mở trang bằng địa chỉ của trạm rồi in lại.'
        : ' Quét mã bằng máy ảnh của điện thoại đã có sổ là mở đúng tổ.'
    }`;
  }

  /** On every sheet that goes along to a hive that is opened. */
  const stung = `<p class="fd-sheet__stung"><b>${acts.STUNG.sheet[0]}</b> ${acts.STUNG.sheet[1]}</p>`;
  /** One page for the wall of the shed: what a lamp asks for, how a hive is opened, what to do with what is found. */
  const sheet = () => {
    const lamps = [
      ['alarm', '!', 'Đỏ', DO.alarm],
      ['watch', '…', 'Vàng', DO.watch],
      ['ok', '✓', 'Xanh', ['chưa cần mở', 'Vẫn mở theo lịch định kỳ, vì máy có thể bỏ sót.']],
      ['none', '–', 'Xám', ['chưa đủ tiếng để so', 'Xem pin, thẻ nhớ, dây micro.']],
    ];
    return put(
      'sheet',
      `<h1>Đèn báo gì, làm gì</h1><ul class="fd-sheet__lamps">${lamps
        .map(
          ([k, sign, name, [what, how]]) =>
            `<li data-st="${k}"><i>${sign}</i><p><b>${name}: ${esc(what)}.</b> ${esc(how)}</p></li>`,
        )
        .join(
          '',
        )}</ul><div class="fd-sheet__first"><p class="fd-sheet__rain"><b>Máy báo tổ gần như im tiếng?</b> Ra xem ngay: đàn có thể đã bỏ đi, hoặc micro bị rơi, bị bít.</p><p class="fd-sheet__rain"><b>Mưa to, gió lớn, máy nổ gần?</b> Chờ ${day} giờ khô ráo rồi hãy tin đèn. Mưa mãi thì mở theo lịch.</p></div><h2>Mở tổ: tám động tác</h2>${stung}<ol class="fd-sheet__moves">${acts.MOVES.map(
        (m, i) => `<li><img src="${picture(m.id)}" alt=""><p><b>${i + 1}. ${esc(m.name)}</b>${esc(m.act)}</p></li>`,
      ).join('')}</ol><h2>Thấy gì, làm ngay việc gì</h2><ol class="fd-sheet__finds">${Object.entries(acts.FINDINGS)
        .map(
          ([k, f]) =>
            `<li><img src="${scene(`find-${k}`)}" alt=""><p><b>${esc(f.say)}</b><i>${esc(f.means.split('. ')[0].replace(/\.$/, ''))}.</i> ${esc(f.now)}</p></li>`,
        )
        .join(
          '',
        )}</ol><p class="fd-sheet__foot">Máy chỉ nghe ra chuyện ong chúa và có thể nhầm: bệnh và ve phải nhìn bằng mắt.</p><p class="fd-sheet__who">Người trông trại, điện thoại:<u></u> Cán bộ thú y, điện thoại:<u></u></p>`,
    );
  };
  /** One page to carry along on the day the recorders are put in: everything else rests on the healthy sound, so it is asked for box by box. */
  const mount = (hives) => {
    const rows = [...hives, ...Array(Math.max(0, 11 - hives.length)).fill({ name: '', zone: '' })];
    return put(
      'sheet fd-paper--mount',
      `<h1>Ngày đặt máy</h1><ol class="fd-mount__where">${[
        [
          'fit-3',
          'Micro giữa thùng, hộp ngoài vách',
          'Gắn khung lưới có micro vào một cầu trống, hạ vào giữa thùng. Dây ra theo rãnh ở mép thùng, võng xuống rồi mới lên hộp.',
        ],
        [
          'place',
          'Chỗ yên',
          'Lúc máy nổ, loa hay xe đang chạy, ghi thử một phút rồi nghe lại. To ngang tiếng ong là quá gần: máy nổ dời xa gấp ba, loa và đường xe xa gấp mười.',
        ],
        ['step-2', 'Chỉnh máy ghi', 'Mỗi giờ năm phút, lưu tệp WAV. Xem lại ngày giờ, pin, chỗ trống trong thẻ.'],
      ]
        .map(([id, what, how], i) => `<li><img src="${scene(id)}" alt=""><p><b>${i + 1}. ${what}</b>${how}</p></li>`)
        .join('')}</ol>${stung}<h2>Trước khi ghi tiếng lúc khỏe: đủ năm điều</h2><ul class="fd-mount__ask">${[
        'Trời khô ráo, lặng gió, và còn khô ít nhất nửa ngày nữa.',
        'Đã tắt máy nổ, máy bơm, loa ở gần.',
        'Đã mở tổ, thấy ong chúa và trứng mới.',
        'Ong đã phủ kín cầu có micro; đã đậy nắp, ong đã yên.',
        'Máy đang ghi, giờ trên máy đúng.',
      ]
        .map((x) => `<li><i></i>${x}</li>`)
        .join(
          '',
        )}</ul><p class="fd-sheet__rain"><b>Rồi để yên cho máy ghi đủ ${whole} bản, mỗi giờ một bản.</b> Lẫn dù một giờ mưa to hay máy nổ thì ghi lại: mọi ngày sau đều đem so với tiếng này.</p><h2>Đánh dấu cho từng tổ</h2><table><thead><tr><th>Khu</th><th>Tổ</th><th>Ngày, giờ bắt đầu ghi</th><th class="fd-tick">Thấy chúa, trứng mới</th><th class="fd-tick">Trời khô, xung quanh yên</th><th class="fd-tick">Đủ ${whole} bản</th><th>Ghi chú</th></tr></thead><tbody>${rows
        .map(
          (h) =>
            `<tr><td>${esc(h.zone || '')}</td><td><b>${esc(h.name)}</b></td><td></td><td></td><td></td><td></td><td></td></tr>`,
        )
        .join(
          '',
        )}</tbody></table><p class="fd-sheet__foot">Về nhà: mở trang Nghe Tổ, bấm <b>Đưa bản ghi vào</b>, chọn cả thẻ nhớ, đánh dấu “Tổ này khỏe lúc bắt đầu ghi”.</p>`,
    );
  };
  return { list, labels, sheet, mount };
}
