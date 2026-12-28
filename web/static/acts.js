// Nghe Tổ, what the keeper does with his hands: opening a hive in eight movements; and for everything he may find there,
// what to do now, step by step, what to leave alone, and on which day to look again.
//
// These are the rules of beekeeping guides, not findings of this project: the machine hears trouble with the queen and nothing else.
// Every number (puffs, centimetres, days, bees in the jar) stands in a guide named beside it; reports/chung_cat/tai_lieu.md, entry 25, says which.

const LS = [
    'Sở KHCN Lạng Sơn',
    'https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf',
  ],
  FAO = ['FAO', 'https://openknowledge.fao.org/items/73af12ee-b21b-4dd7-a0a5-6e9701cfbb2a'],
  WOAH = ['Tổ chức Thú y thế giới', 'https://www.woah.org/en/disease/diseases-of-bees/'],
  WSU = ['Đại học bang Washington', 'https://cahnrs.wsu.edu/descriptive-transcripts/?p=825'],
  MAAREC = ['Đại học Delaware', 'https://canr.udel.edu/maarec/?p=355'],
  GUELPH = ['Đại học Guelph', 'https://www.uoguelph.ca/oac/sites/uoguelph.ca.oac/files/Opening_Hives_HBRC_DT.txt'],
  UF = [
    'Đại học Florida',
    'https://entnemdept.ufl.edu/media/entnemdeptifasufledu/honeybee/pdfs/39,-July-2017,-Conducting-a-Hive-Inspection%5B1%5D.pdf',
  ],
  UF_ROT = ['Đại học Florida', 'https://ask.ifas.ufl.edu/publication/IN1272/pdf'],
  UF_MITE = ['Đại học Florida', 'https://ask.ifas.ufl.edu/publication/IN1257'],
  SRUC = [
    'Đơn vị Ong quốc gia Anh',
    'https://www.sruc.ac.uk/media/r4mpseo1/bpg_2_handling_and_examining_with_healthy_comb_v8_layout_1.pdf',
  ],
  BC = ['Bee Culture', 'https://beeculture.com/off-the-wahl-beekeeping-3/'],
  BC_SMOKE = ['Bee Culture', 'https://beeculture.com/?p=31708'],
  ABJ = [
    'American Bee Journal',
    'https://americanbeejournal.mydigitalpublication.com/articles/beekeeping-basics-the-queenless-conundrum',
  ],
  DAVIS = ['Đại học California, Davis', 'https://cambp.ucdavis.edu/knowledge-base/requeening'],
  EXT = ['Khuyến nông Hoa Kỳ', 'https://ask.extension.org/kb/faq.php?id=937304'],
  EXT_JOIN = ['Khuyến nông Hoa Kỳ', 'https://ask.extension.org/kb/faq.php?id=790722'],
  FAO_NATIVE = ['FAO, nuôi ong nội ở châu Á', 'https://www.fao.org/4/x0083e/x0083e05.htm'],
  LAYERS = ['Tan và cộng sự 2012', 'https://doi.org/10.1007/s00359-012-0710-9'],
  SAC = ['nghiên cứu ở Đài Loan, 2017', 'https://doi.org/10.1016/j.jip.2017.04.001'],
  HOST = ['Traynor và cộng sự 2020', 'https://doi.org/10.1016/j.pt.2020.04.004'],
  HORNET = ['Mattila và cộng sự 2020, làm ở Việt Nam', 'https://doi.org/10.1371/journal.pone.0242668'],
  USDA = [
    'Bộ Nông nghiệp Hoa Kỳ',
    'https://www.ars.usda.gov/pacific-west-area/tucson-az/carl-hayden-bee-research-center/research/varroa/how-to-monitor-sample-and-treat-for-varroa/sugar-shake/',
  ];

/**
 * Opening a hive, one movement at a time. The names are those of the 3D scene (web/scene/src/hive/opening.js), which shows each one.
 *   act   what to do, in one or two sentences            how   what helps while doing it
 *   good  how to know that it went well                  bad   what goes wrong most often
 *   pins  words on the picture, by the place they name
 */
export const MOVES = [
  {
    id: 'ready',
    name: 'Chọn giờ, soạn đồ',
    act: 'Chọn lúc nắng ấm, lặng gió, ong đang bay đi làm. Đội mũ lưới trước khi tới gần thùng.',
    how: [
      'Khói phải trắng và mát: thổi vào mu bàn tay không thấy nóng.',
      'Trời lạnh thì chọn giờ ấm nhất, làm nhanh; cầu có con non chỉ để ngoài một, hai phút.',
    ],
    good: 'Đồ nào cũng trong tầm tay, không phải bỏ thùng đang mở mà đi lấy.',
    bad: 'Mở lúc chiều muộn hay trời sắp giông; đứng chắn trước cửa tổ. Hãy đứng bên hông hoặc phía sau.',
    pins: { smoker: 'Bình khói', bar: 'Dao mở thùng', brush: 'Chổi ong', hat: 'Mũ lưới' },
    from: [MAAREC, BC_SMOKE, LS],
  },
  {
    id: 'smoke',
    name: 'Thổi khói cửa tổ',
    act: 'Thổi nhẹ 2 đến 5 hơi vào cửa tổ, rồi chờ nửa phút.',
    how: [
      'Đứng bên hông, để vòi bình cách cửa tổ chừng một gang tay.',
      'Đang làm mà ong bốc lên thì thổi thêm 2 đến 3 hơi, không hơn.',
    ],
    good: 'Ong ở cửa rút vào trong, tiếng ong dịu xuống.',
    bad: 'Khói nóng, có tàn lửa: ong cháy cánh.',
    pins: { entrance: 'Thổi vào đây' },
    from: [UF, BC, BC_SMOKE],
  },
  {
    id: 'lid',
    name: 'Mở hai lớp nắp',
    act: 'Nhấc nắp ngoài, đặt ngửa xuống đất. Lùa mũi dao vào khe, bẩy nắp trong lên từng góc một.',
    how: [
      'Hé được một góc thì thổi một hơi khói vào rồi mới nhấc hẳn.',
      'Nhìn mặt dưới nắp trong: có khi chúa bám ở đó. Để nắp trong cạnh thùng.',
    ],
    good: 'Nắp bong ra êm, thùng không rung.',
    bad: 'Giật mạnh: ong trét keo rất chắc, thùng rung là ong bốc lên.',
    pins: { corner: 'Bẩy từ góc này', cover: 'Nắp ngoài đặt ngửa' },
    from: [MAAREC, UF],
  },
  {
    id: 'first',
    name: 'Lấy một cầu ra trước',
    act: 'Tách cầu thứ hai tính từ phía bạn đứng, nhấc thẳng ra, dựng cạnh thùng. Có chỗ trống rồi mới đụng tới cầu giữa.',
    how: [
      'Dùng dao tách hai đầu cầu cho bong keo rồi mới nhấc.',
      'Dựng đứng trên một đầu, tựa vào hông thùng, xa cửa tổ: chỉ hai góc chạm vào đâu nên ít đè ong.',
      'Thùng có ván ngăn thì kéo ván ra 3-4 cm là đủ chỗ.',
    ],
    good: 'Trong thùng hở ra một khoảng rộng bằng một cầu.',
    bad: 'Nhấc cầu giữa khi thùng còn chật: hai mặt cầu quệt nhau, dập ong, có khi chết chúa.',
    pins: { second: 'Cầu thứ hai' },
    from: [MAAREC, GUELPH, LS],
  },
  {
    id: 'lift',
    name: 'Nhấc cầu giữa',
    act: 'Hai tay cầm hai đầu thanh trên, nhấc thẳng lên, thật chậm.',
    how: [
      'Ngón cái giữ mặt trước, mấy ngón kia giữ mặt sau, ngay đầu thanh: tay không đụng vào bánh tổ.',
      'Đẩy mấy cầu bên cạnh sang chỗ trống cho rộng rồi mới nhấc.',
      'Đây là cầu có gắn micro: để dây chùng, đừng kéo căng.',
    ],
    good: 'Cầu lên khỏi thùng mà hai mặt không chạm vào đâu.',
    bad: 'Nghiêng hay xoay khi cầu còn nằm trong thùng.',
    pins: { left: 'Tay trái', right: 'Tay phải' },
    from: [MAAREC, GUELPH],
  },
  {
    id: 'sun',
    name: 'Soi đáy lỗ tìm trứng',
    act: 'Giữ cầu ngay trên miệng thùng. Để nắng chiếu qua vai bạn, nghiêng cầu tới khi nắng rọi tới đáy lỗ.',
    how: [
      'Tìm ở giữa cầu trước. Trứng là que trắng nhỏ xíu, dài hơn 1 mm, dính ở đáy lỗ.',
      'Khó nhìn thì chụp ảnh rồi phóng to trên điện thoại.',
    ],
    good: 'Thấy rõ đáy lỗ, không còn bóng tối che.',
    bad: 'Đưa cầu ra ngoài miệng thùng: chúa rơi xuống cỏ là mất. Rơi vào thùng thì không sao.',
    pins: { nest: 'Tìm trứng ở đây' },
    from: [MAAREC, SRUC, UF],
  },
  {
    id: 'flip',
    name: 'Lật xem mặt kia',
    act: 'Dựng thanh trên thẳng đứng, xoay cầu như lật trang sách, rồi đưa thanh trên về ngang.',
    how: [
      'Hai tay giữ nguyên chỗ cầm, nên lật xong thì thanh trên nằm ở dưới. Xem xong thì lật ngược lại.',
      'Mỗi mặt nhìn bốn chỗ: trứng, ong chúa, mũ chúa, nắp nhộng. Bước 3 chỉ từng chỗ.',
      'Không thấy gì ở cầu này thì xem tiếp cầu bên, theo đúng thứ tự.',
    ],
    good: 'Từ đầu tới cuối mặt cầu vẫn đứng thẳng.',
    bad: 'Lật nằm ngang như bưng mâm: bánh tổ nặng mật dễ gãy.',
    pins: { topbar: 'Thanh trên' },
    from: [MAAREC, GUELPH, SRUC],
  },
  {
    id: 'back',
    name: 'Trả lại như cũ',
    act: 'Cạo sạch keo trên lưới micro, hạ từng cầu thật chậm về đúng chỗ, đúng chiều. Cầu lấy ra trước thì trả vào sau.',
    how: [
      'Keo bịt lưới làm đèn sai mà máy không tự biết, nên lần nào mở tổ cũng cạo.',
      'Đẩy các cầu sát lại, thổi một hơi khói nhẹ cho ong rút xuống, rồi đậy nắp.',
      'Ghi điều đã thấy trước khi rời tổ. Rửa dao bằng nước soda giặt nóng rồi mới sang tổ khác.',
    ],
    good: 'Không con nào kẹt dưới cầu hay ở mép nắp.',
    bad: 'Đổi chỗ khung có micro: tiếng sẽ khác đi, máy so không còn đúng.',
    pins: { bars: 'Thổi nhẹ ngang đầu cầu' },
    from: [GUELPH, UF, SRUC],
  },
];

/**
 * Bees sting. To be known before the first hive is opened: on the page beside every movement, read aloud before the first, on the sheet for the wall, in the guide.
 *   call    the signs for which nobody waits             signs, sheet   the same, shorter: beside a movement, on the wall
 *   steps   what everybody can do; from good sources, but it does not stand in for a doctor
 */
export const STUNG = {
  call: 'Ong đốt mà khó thở, nghẹn cổ, sưng môi lưỡi, choáng hay xỉu: gọi 115 ngay, dù chỉ một mũi.',
  signs: 'Khó thở, sưng môi lưỡi, choáng: gọi 115 ngay.',
  sheet: ['Ong đốt mà khó thở, sưng môi lưỡi, choáng: gọi 115 ngay.', 'Đốt thường: gỡ ngòi thật nhanh.'],
  steps: [
    [
      'Trước khi mở',
      'Ai từng khó thở, xỉu hay nổi mề đay khắp người vì ong đốt thì đừng mở, đi khám dị ứng trước. Đội mũ lưới, đeo găng, túm ống tay ống quần. Có người đi cùng thì hơn.',
    ],
    [
      'Bị một, hai mũi',
      'Lùi ra xa vài bước rồi gỡ ngòi ngay. Gạt hay nhổ đều được, nhanh mới là chính: ngòi còn trong da là nọc còn vào. Chườm mát chừng hai mươi phút.',
    ],
    [
      'Trong lúc chờ 115',
      'Cho nằm xuống; đang khó thở thì cho ngồi. Có bút tiêm adrenaline thì tiêm ngay vào mặt ngoài đùi. Thuốc dị ứng thường dùng không thay được.',
    ],
    [
      'Bị nhiều mũi một lúc',
      'Đi viện cả khi thấy vẫn khỏe: nọc nhiều có thể làm hỏng thận, một hai ngày sau mới lộ ra.',
    ],
  ],
  from: [
    ['Tổ chức Dị ứng Thế giới', 'https://doi.org/10.1016/j.waojou.2020.100472'],
    ['Hội Dị ứng Đức', 'https://doi.org/10.5414/ALX02430E'],
    ['Visscher 1996', 'https://doi.org/10.1016/s0140-6736%2896%2901367-0'],
    ['Silva 2017', 'https://doi.org/10.1590/S1678-9946201759025'],
  ],
};

/**
 * What the keeper may find.
 *   say    the words on the button                        look, at   the comb to show and the place on it
 *   now    the first thing to do, in one line, for the sheet on the wall of the shed (paper.js)
 *   means  what it points to                              sure       how to tell it from its neighbour, before anything is done
 *   calm   the same where no lamp had called him: what is said and done then instead; without ``again`` the regular opening is the next look
 *   ways   one or more ways on: { name, when, need, steps, not, again, pic }
 *   pic    [picture, what it shows, its name]: hands at the one step that words leave in doubt; beside ``sure`` it shows the test
 *   native what is different where native bees (Apis cerana) live in the box, and who says so: [words, sources]
 *   again  { days, ask, then: [[what is seen, what to do, the finding it leads to]] }: when to look again and what for
 */
export const FINDINGS = {
  queen: {
    say: 'Thấy chúa hoặc trứng mới',
    now: 'Đậy tổ lại như cũ, để yên.',
    look: 'ok',
    at: 'queen',
    means: 'Ong chúa còn. Lần này máy báo nhầm.',
    sure: 'Thấy trứng là chúa còn ở đó trong ba ngày qua. Không thấy tận mắt con chúa cũng không sao.',
    calm: {
      means: 'Ong chúa còn, tổ yên.',
      sure: 'Thấy trứng là chúa còn ở đó trong ba ngày qua.',
      ways: [{ steps: ['Đậy tổ lại như cũ, để yên.', 'Lưu điều vừa thấy vào sổ. Lần mở tới theo lịch định kỳ.'] }],
    },
    ways: [
      {
        steps: [
          'Đậy tổ lại như cũ, để yên.',
          'Lưu điều vừa thấy vào sổ, để máy đếm một lần báo nhầm.',
          'Đàn mới nhận chúa thì đèn còn đỏ thêm vài ngày, có tổ tới ngày thứ năm: cứ chờ.',
          'Đèn hay báo nhầm ở tổ này thì xem ba điều: lưới micro có bị keo bịt không, chỗ đặt có ồn không, tiếng lúc khỏe có ghi trong mưa hay lúc máy nổ chạy không. Không gặp điều nào thì đừng thay tiếng lúc khỏe: thay thì máy bỏ sót nhiều hơn.',
        ],
        again: {
          days: 3,
          ask: 'Còn trứng mới không?',
          then: [
            ['Còn trứng mới', 'Chúa vẫn đẻ. Xong.', 'queen'],
            ['Hết trứng', 'Lần trước là trứng cũ, chúa vừa mất.', 'none'],
          ],
        },
      },
    ],
    from: [UF, WSU],
  },
  none: {
    say: 'Không trứng, không thấy chúa',
    now: 'Cho một cầu có trứng, hoặc thả chúa mới trong lồng.',
    look: 'lost',
    at: 'eggs',
    means: 'Nghi đã mất chúa.',
    sure: 'Tìm lại một lượt: đủ các cầu, cả hai mặt, vách thùng và mặt dưới nắp trong.',
    native: ['Ở ong nội, số ong thợ biết đẻ nhiều khác thường, nên đừng để quá ngày hẹn.', [LAYERS]],
    ways: [
      {
        name: 'Cho một cầu có trứng',
        when: 'Có tổ khỏe để san cầu. Cách này vừa cứu, vừa thử xem có đúng là mất chúa.',
        need: ['một cầu có trứng và con non nhỏ lấy từ tổ khỏe', 'phấn hay bút để đánh dấu'],
        pic: [
          'do-eggs',
          'Hai tay hạ một cầu có con non vào giữa thùng; trên thanh trên có dấu chữ X',
          'Hạ cầu có trứng vào giữa tổ',
        ],
        steps: [
          'Ở tổ khỏe, chọn cầu có trứng và con non nhỏ. Giũ nhẹ cho ong rơi lại, nhìn kỹ để không mang nhầm chúa của nó sang.',
          'Đánh dấu lên thanh trên của cầu.',
          'Đặt cầu vào giữa tổ mất chúa, đậy nắp.',
        ],
        not: 'Không thả chúa mới cùng lúc với cách này.',
        again: {
          days: 3,
          ask: 'Trên cầu đã đánh dấu có mũ chúa mới không?',
          then: [
            ['Có mũ chúa', 'Đúng là mất chúa, và đàn đang tự nuôi chúa mới.', 'cells'],
            ['Không có mũ, vẫn không trứng', 'Cho thêm một cầu như vậy, ba ngày nữa xem lại; hoặc nhập đàn.', 'none'],
            ['Không có mũ, đã có trứng mới', 'Chúa vẫn còn, lần trước chưa tìm ra.', 'queen'],
          ],
        },
      },
      {
        name: 'Thả chúa mới trong lồng',
        when: 'Có sẵn chúa. Nhanh hơn, nhưng đàn có thể không nhận.',
        need: ['một con chúa trong lồng'],
        pic: [
          'do-cage',
          'Lồng gỗ nhỏ bọc lưới, ong chúa ở trong, đang được kẹp vào khe giữa hai cầu',
          'Kẹp lồng chúa giữa hai cầu',
        ],
        steps: [
          'Xem đủ các cầu, bỏ hết mũ chúa: còn mũ thì đàn giữ chúa của nó, bỏ chúa mới.',
          'Kẹp lồng vào giữa hai cầu, mặt lưới hở ra cho ong tới được.',
          'Đậy nắp, để yên tới hôm sau.',
        ],
        not: 'Không mở lồng khi ong còn bám chặt quanh lồng.',
        again: {
          days: 1,
          ask: 'Ong quanh lồng đang làm gì?',
          then: [
            ['Thò lưỡi mớm cho chúa', 'Đàn đã nhận. Mở lồng cho chúa ra, đậy nắp, để yên.', 'queen'],
            ['Bám chặt, cắn lưới', 'Chưa nhận. Để nguyên lồng, hôm sau xem lại.', 'none'],
          ],
        },
      },
    ],
    from: [LS, ABJ, DAVIS, WSU],
  },
  cells: {
    say: 'Có mũ chúa chúc xuống',
    now: 'Để nguyên các mũ, không giũ cầu. Nhiều mũ ở mép dưới mà chúa còn: thêm chỗ cho đàn.',
    look: 'lost',
    at: 'cells',
    means: 'Đàn đang nuôi chúa mới, hoặc sắp chia đàn.',
    sure: 'Vài mũ ở giữa mặt cầu, không thấy chúa: đang thay chúa. Nhiều mũ ở mép dưới cầu mà chúa còn: sắp chia đàn.',
    native: [
      'FAO khuyên mỗi tuần soi mũ chúa một lần. Chúa còn mà không muốn chia đàn thì gỡ hết mũ và thêm chỗ; mũ gỡ ra dùng để gây đàn mới.',
      [FAO_NATIVE],
    ],
    ways: [
      {
        name: 'Đang thay chúa',
        when: 'Vài mũ ở giữa mặt cầu, không thấy chúa.',
        steps: [
          'Để nguyên các mũ. Cầu có mũ thì không giũ, không lật ngược, không làm gãy.',
          'Đậy nắp, để tổ yên. Chúa non chưa đẻ mà bị động thì đàn có thể giết nó.',
          'Đèn đỏ trong mấy tuần này là chuyện dễ hiểu, không phải mở thêm.',
        ],
        not: 'Không thả thêm chúa vào tổ đang có mũ chúa.',
        again: {
          days: 28,
          ask: 'Đã có trứng mới chưa?',
          then: [
            ['Mỗi lỗ một trứng', 'Chúa mới đã đẻ. Đèn có thể còn sáng thêm vài ngày rồi mới xanh.', 'queen'],
            ['Chưa có trứng', 'Chờ thêm một tuần. Vẫn không có thì coi như mất chúa.', 'none'],
          ],
        },
      },
      {
        name: 'Sắp chia đàn',
        when: 'Nhiều mũ ở mép dưới cầu, chúa còn.',
        steps: [
          'Thêm chỗ cho đàn: thêm cầu hoặc thêm tầng.',
          'Hoặc tách đàn: chuyển chúa cũ cùng vài cầu ong sang thùng khác, để lại vài mũ đẹp cho thùng cũ.',
        ],
        not: 'Không chỉ bẻ mũ rồi thôi: đàn còn chật thì sẽ xây lại.',
        again: {
          days: 7,
          ask: 'Có thêm mũ chúa mới không?',
          then: [
            ['Không', 'Đàn đã yên.', 'queen'],
            ['Có', 'Vẫn muốn chia: tách đàn.', 'cells'],
          ],
        },
      },
    ],
    from: [WSU, DAVIS, ABJ],
  },
  laying: {
    say: 'Một lỗ có mấy trứng',
    now: 'Nhập vào đàn có chúa, làm lúc chiều tối.',
    look: 'laying',
    at: 'eggs',
    means: 'Nghi ong thợ đẻ: đàn mất chúa đã lâu.',
    sure: 'Ong thợ đẻ: mỗi lỗ 2 đến 8 trứng, nằm nghiêng, nhiều nắp nhô cao như đầu đạn. Chúa mới tập đẻ cũng có khi đẻ mấy trứng một lỗ: chưa chắc thì ba ngày sau xem lại rồi hãy nhập.',
    native: ['Ong nội mất chúa thì số ong thợ biết đẻ nhiều khác thường, nên cảnh này dễ gặp.', [LAYERS]],
    ways: [
      {
        name: 'Nhập vào đàn có chúa',
        when: 'Đàn đã có ong thợ đẻ thường không nhận chúa mới.',
        need: ['một đàn mạnh đang có chúa', 'một tờ báo (thùng chồng tầng), hoặc ván ngăn (thùng một tầng)'],
        pic: [
          'do-paper',
          'Thùng chồng tầng: tờ báo có mấy khe rạch phủ kín mặt cầu thùng dưới, hai tay đang đặt thùng kia lên trên',
          'Nhập đàn qua tờ báo',
        ],
        steps: [
          'Chờ chiều tối, ong về đủ.',
          'Thùng chồng tầng: phủ một tờ báo lên mặt cầu của đàn có chúa, rạch vài khe nhỏ, đặt thùng của đàn mất chúa lên trên, đậy nắp.',
          'Thùng một tầng: đặt các cầu của đàn mất chúa sang bên kia ván ngăn của đàn có chúa. Sáng hôm sau rút ván, dồn cầu sát lại.',
        ],
        not: 'Không nhập đàn có chúa vào đàn không chúa, đàn mạnh vào đàn yếu.',
        again: {
          days: 7,
          ask: 'Hai đàn đã ở chung yên chưa?',
          then: [
            ['Yên, có trứng mới', 'Xong. Dồn về một thùng, rồi ghi tiếng lúc khỏe như một tổ mới.', 'queen'],
            ['Không thấy trứng', 'Chúa của đàn kia có thể đã chết.', 'none'],
          ],
        },
      },
    ],
    from: [LS, EXT, EXT_JOIN, WSU],
  },
  brood: {
    say: 'Nắp lõm, thủng; con non vàng, nâu',
    now: 'Chụp ảnh, gọi cán bộ thú y. Không chuyển cầu, không dùng chung dao và chổi.',
    look: 'sick',
    at: 'caps',
    means: 'Nghi thối ấu trùng hoặc ấu trùng túi. Máy không nghe ra các bệnh này.',
    pic: ['do-rope', 'Que nhỏ kéo ra khỏi lỗ, kéo theo một sợi nhớt nâu dài', 'Khuấy rồi kéo que ra thật chậm'],
    sure: 'Chọc que nhỏ vào một con chết, khuấy rồi kéo ra thật chậm. Kéo thành sợi dai từ 2,5 cm trở lên: nghi loại nặng (thối ấu trùng châu Mỹ). Con chết đầu nhọn, gắp lên như cái túi nước: nghi ấu trùng túi.',
    native: [
      'Nghĩ tới ấu trùng túi trước: đây là bệnh nặng nhất của ong nội, và chưa có thuốc chữa. Cách làm: bỏ cầu bệnh, thay chúa trẻ, cho ăn thêm, giữ thùng khô và ấm.',
      [SAC, FAO_NATIVE, LS],
    ],
    ways: [
      {
        need: ['que nhỏ', 'điện thoại để chụp ảnh', 'số của cán bộ thú y'],
        steps: [
          'Chụp rõ ba chỗ: nắp lõm hay thủng, con chết trong lỗ, và cái que lúc kéo ra.',
          'Gọi cán bộ thú y, gửi ảnh, trước khi dùng thuốc hay bỏ cầu.',
          'Khoanh tổ này lại: mở sau cùng, không chuyển cầu sang tổ khác, không dùng chung dao và chổi.',
          'Rửa dao và găng bằng nước xà phòng, rồi ngâm nước tẩy pha 1 phần tẩy với 5 phần nước.',
        ],
        not: 'Không tự cho kháng sinh. Không san cầu của tổ này cho tổ nào.',
        again: {
          days: 3,
          ask: 'Số lỗ bệnh nhiều lên hay bớt đi?',
          then: [
            ['Bớt đi', 'Làm tiếp theo lời thú y, một tuần sau xem lại.', 'brood'],
            ['Nhiều lên', 'Gọi lại thú y ngay trong ngày.', 'brood'],
          ],
        },
      },
    ],
    from: [LS, UF_ROT, FAO, WOAH],
  },
  mite: {
    say: 'Ve (chí) nâu đỏ bám mình ong, ong cụt cánh',
    now: 'Đếm ve bằng đường bột. Từ 3 con trên 100 con ong: hỏi cán bộ thú y.',
    look: 'mite',
    at: 'queen',
    means: 'Nghi ve ký sinh. Máy không nghe ra bệnh này.',
    sure: 'Đếm mới biết nhiều hay ít. Cách dễ làm: lắc ong với đường bột, ong không chết. Mức 3 con ở dưới là của Hoa Kỳ, cho ong ngoại; nuôi ong nội thì hỏi cán bộ thú y.',
    native: [
      'Ve này vốn sống trên ong nội từ xưa. Mức 3 con trên 100 lấy từ ong ngoại; thấy nhiều thì hỏi cán bộ thú y.',
      [HOST],
    ],
    count: true, // the page offers a small sum: mites in the tray, divided by three
    ways: [
      {
        name: 'Đếm ve bằng đường bột',
        need: ['lọ có nắp lưới', 'nửa chén ong (chừng 300 con)', 'một thìa canh đường bột', 'khay trắng có ít nước'],
        pic: [
          'do-jar',
          'Lọ úp ngược trên khay trắng, ong phủ đường nằm sau nắp lưới, mấy con ve nâu đỏ đã rơi xuống nước',
          'Lắc lọ trên khay trắng',
        ],
        steps: [
          'Chọn một cầu có con non, nhìn thật kỹ để chắc chắn chúa không ở trên đó.',
          'Gạt chừng nửa chén ong vào lọ, đậy nắp lưới, rắc một thìa canh đường bột qua lưới.',
          'Lăn lọ cho ong phủ trắng đường, để chỗ râm một phút.',
          'Úp lọ, lắc trên khay trắng có nước từ nửa phút tới một phút.',
          'Đếm ve trong khay rồi chia ba: ra số ve trên 100 con ong. Đổ ong về lại tổ.',
        ],
        not: 'Không tự dùng thuốc khi đang mùa lấy mật.',
        again: {
          days: 30,
          ask: 'Đếm lại được bao nhiêu ve trên 100 con ong?',
          then: [
            ['Dưới 3 con', 'Chưa phải trị. Tháng sau đếm lại.', 'mite'],
            ['Từ 3 con trở lên', 'Hỏi cán bộ thú y cách trị, xem luôn các tổ cùng khu.', 'mite'],
          ],
        },
      },
    ],
    from: [USDA, UF_MITE, FAO],
  },
  dead: {
    say: 'Ong chết nhiều trước cửa, lưỡi thè ra',
    now: 'Giữ đàn ở chỗ mát và tối, cho ăn nước đường loãng, hỏi xem ai vừa phun thuốc.',
    look: 'dead',
    at: 'porch',
    means: 'Nghi trúng thuốc trừ sâu. Máy không nghe ra chuyện này.',
    sure: 'Xem luôn các tổ bên cạnh: nhiều tổ cùng bị một lúc thì càng giống trúng thuốc. Có ong bắp cày to rình trước cửa thì nghĩ tới chúng trước: thu cửa tổ nhỏ lại.',
    native: [
      'Quanh cửa tổ có nhiều chấm phân: đàn đang chống ong bắp cày lớn, hay gặp vào cuối tháng 8. Thu cửa tổ nhỏ lại, không quá 5 cm².',
      [HORNET, FAO_NATIVE],
    ],
    ways: [
      {
        need: ['nước sạch', 'đường: 1 phần đường pha 2 phần nước'],
        steps: [
          'Giữ đàn ở chỗ mát và tối, tưới nước quanh thùng.',
          'Cho ăn nước đường loãng, mỗi cầu chừng 100 ml.',
          'Hỏi quanh vùng xem ai vừa phun thuốc, phun gì, còn phun tiếp không. Còn phun thì dời tổ đi.',
        ],
        not: 'Không lấy mật của tổ này để ăn hay bán khi chưa hỏi cán bộ thú y.',
        again: {
          days: 3,
          ask: 'Còn ong chết mới không?',
          then: [
            ['Hết', 'Mở xem chúa và trứng còn không.', 'queen'],
            ['Vẫn còn', 'Dời tổ và gọi cán bộ thú y.', 'dead'],
          ],
        },
      },
    ],
    from: [LS, FAO_NATIVE],
  },
  empty: {
    say: 'Thùng trống, hay chỉ còn vài con ong',
    now: 'Tìm chùm ong đậu gần trại để bắt về. Không thấy thì bịt cửa thùng rồi tìm lý do.',
    look: 'empty',
    at: 'caps',
    means: 'Đàn đã bỏ đi (bốc bay), hoặc đã chết.',
    sure: 'Mật hết sạch mà không có xác ong: đàn bốc bay. Nhiều xác ong trong thùng: đàn chết, chụp ảnh lại trước khi dọn.',
    native: [
      'Bỏ đi là cách ong nội tránh lúc thiếu ăn và tránh kẻ thù; ở Lạng Sơn hay gặp tháng 1–4 và 6–9. Giữ các tổ còn lại: đủ mật vít nắp, một hai cầu phấn, cho ăn thêm khi hết hoa.',
      [FAO_NATIVE, LS],
    ],
    ways: [
      {
        name: 'Đàn còn đậu gần đó',
        when: 'Thấy một chùm ong treo ở cành cây hay mái nhà gần trại.',
        need: ['bình phun nước', 'nón hay thùng không để hứng', 'một cầu có nhộng và nhiều mật lấy từ tổ khỏe'],
        pic: [
          'do-swarm',
          'Chùm ong treo ở cành cây, hai tay đưa thùng không vào ngay bên dưới để hứng',
          'Hứng cả chùm vào thùng',
        ],
        steps: [
          'Phun nước lên chùm ong cho chúng khỏi bay tiếp.',
          'Đưa nón hay thùng không vào dưới, hứng cả chùm.',
          'Chờ chiều tối cho ong vào thùng sạch, thêm một cầu có nhộng và nhiều mật.',
          'Cần thì đặt thùng sang chỗ khác.',
        ],
        not: 'Không trả đàn về thùng còn sâu, còn kiến hay cầu bệnh.',
        again: {
          days: 3,
          ask: 'Đàn có ở lại không?',
          then: [
            ['Ở lại, có trứng mới', 'Xong. Ghi tiếng lúc khỏe như một tổ mới.', 'queen'],
            ['Lại bỏ đi', 'Đổi cả thùng lẫn chỗ đặt.', 'empty'],
          ],
        },
      },
      {
        name: 'Đàn đã đi hẳn, hoặc đã chết',
        when: 'Tìm quanh trại không thấy.',
        need: ['điện thoại để chụp ảnh', 'đồ nấu sáp'],
        steps: [
          'Tìm lý do: hết mật và phấn; tơ trắng, phân đen trên cầu (sâu ăn sáp); kiến; nắp lõm, con non chết (bệnh); ong chết thè lưỡi (thuốc trừ sâu).',
          'Nghi bệnh hay nghi thuốc: chụp ảnh, gọi cán bộ thú y trước khi dọn.',
          'Không phải bệnh: bịt cửa thùng, dọn sạch đáy, cầu có sâu thì nấu sáp ngay.',
          'Mở các tổ bên cạnh: còn mật vít nắp, còn phấn, còn con non không? Thiếu thì cho ăn thêm.',
        ],
        not: 'Không đem cầu của thùng này sang tổ khác khi chưa biết vì sao đàn đi.',
        again: {
          days: 7,
          ask: 'Thùng đã có đàn mới chưa?',
          then: [
            ['Đã có đàn mới', 'Bỏ tiếng cũ, ghi tiếng lúc khỏe như một tổ mới.', 'queen'],
            ['Chưa', 'Cất thùng và máy ghi, xóa tổ này khỏi sổ.', 'empty'],
          ],
        },
      },
    ],
    from: [LS],
  },
};
/** Findings that make a call about the queen right, and those that are a trouble the machine does not listen for. */
export const QUEEN_TROUBLE = ['none', 'cells', 'laying'],
  OTHER_TROUBLE = ['brood', 'mite', 'dead'];

/** Mites for every hundred bees, from a sample of about three hundred; three or more is the level at which the American guides treat. */
export const mitesPer100 = (counted) => Math.max(0, Number(counted) || 0) / 3;
export const MITE_LINE = 3;
