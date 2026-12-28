# Trạm ở trại: máy tự nghe, tự nhắn

> **Mục tiêu:** đặt micro ở mọi tổ, rồi không ai phải bấm gì nữa; điện thoại tự nhận lời nhắc.\
> **Điểm nhấn:** một máy tính nhỏ và một thư mục là đủ. Tin nhắn nói tổ nào ở khu nào, nghi chuyện gì, vì sao, phải làm gì; bấm vào tin là mở đúng tổ đó.

```mermaid
flowchart LR
  A["Micro ở tổ 1"] --> G["Máy tính nhỏ cạnh thùng<br/>scripts/ghi_tieng.py"]
  B["Micro ở tổ 2"] --> G
  C["Máy ghi tự đồng bộ<br/>ở tổ n"] --> F
  G --> F["Thư mục của trại<br/>mỗi khu, mỗi tổ một thư mục"]
  F --> S["Trạm<br/>scripts/tram.py"]
  S --> P["Điện thoại<br/>ntfy hoặc Telegram"]
  S --> W["Trang Nghe Tổ<br/>trong mạng Wi-Fi của trại"]
```

## 1. Cần những gì

> **Mục tiêu:** chuẩn bị đủ trước khi ra trại.\
> **Điểm nhấn:** không cần máy ghi riêng của Nghe Tổ. Micro USB cắm vào một máy tính nhỏ là được; máy nào lưu được tệp âm thanh có ngày giờ trong tên cũng được.

| Thứ | Yêu cầu | Ghi chú |
| --- | --- | --- |
| Micro hoặc máy ghi ở mỗi tổ | Mỗi giờ ghi 5 phút; lưu WAV hoặc FLAC, không có thì MP3 từ 128 kbps; tên tệp có ngày giờ | Ví dụ `20261226_060000.wav`. Tên không có ngày giờ thì trạm lấy giờ của tệp. AudioMoth: *Sample rate* 16 kHz, *Sleep duration* 3300, *Recording duration* 300. Micro trong tổ, máy ngoài vách: [hướng dẫn, mục 1](huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi) |
| Đường đưa tiếng về | Ba cách ở [mục 3](#3-đưa-tiếng-từ-tổ-về-trạm) | Trạm chỉ cần thấy tệp nằm đúng thư mục |
| Một máy tính cho trạm | Python từ 3.11 đến 3.15 và [`requirements-tram.txt`](../requirements-tram.txt): 71 MB thư viện, không cần card đồ họa | Đo trên một nhân của máy Linux: nghe một bản năm phút hết 0,6 giây, dùng nhiều nhất 204 MB bộ nhớ. GitHub chạy lại trạm trên chip ARM64, cùng họ với chip của Raspberry Pi, ở mỗi lần đẩy lên. Chưa chạy trên Raspberry Pi thật |
| Điện thoại | Zalo đang có sẵn, hoặc ứng dụng ntfy, Telegram | Đều miễn phí. Khi chính máy trạm tắt thì chỉ ntfy báo được ([mục 4](#4-chạy-trạm)) |

## 2. Xếp thư mục

> **Mục tiêu:** trạm biết bản ghi nào của tổ nào, ở khu nào.\
> **Điểm nhấn:** thư mục con `khoe` chứa tiếng lúc tổ khỏe; thiếu nó thì đèn không sáng.

```text
trai/
  Khu A/                          mỗi khu một thư mục
    To 1/                         trong đó mỗi tổ một thư mục
      khoe/                       ngày khô ráo, tắt máy nổ và loa ở gần, mở tổ thấy chúa và trứng mới, chờ ong yên lại rồi ghi (mỗi giờ một bản, đủ 12 bản)
        20261216_090000.wav
      20261226_060000.wav         mọi bản ghi sau đó
    To 2/
      khoe/
      ...
  Khu B/
    ...
  so-tram.json                    sổ của trạm, tự tạo
  so-tram.du-phong.json           sổ của ngày hôm trước, tự tạo, phòng khi tệp trên bị hỏng
  so-mo-to.json                   các lần mở tổ mà điện thoại ghi về, tự tạo
  so-khoa.json                    mã vào trang, tự tạo; xóa đi thì trạm đặt mã mới
  so-ghi-<tên máy>.json           ghi chú của máy thu tiếng: micro nào không ghi được, vì sao
```

- Tin nhắn gọi tổ theo tên thư mục: thư mục `To 1` thì tin viết *Tổ 1, khu A*; tên riêng như `thùng vàng` giữ nguyên. Trang cũng đọc tên theo đúng cách đó.
- Trại nhỏ không chia khu thì bỏ bớt một tầng: để thẳng `trai/To 1/`.
- **Nuôi ong nội** thì đặt chữ “ong nội” vào tên khu, như `Khu ong nội/To 3`, hoặc chạy trạm với `--ong-noi` nếu cả trại một giống. Trạm không thắp đèn cho các tổ đó, vì mô hình chỉ học ong ngoại ([câu 34 phần phản biện](phan_bien.md#34-nuôi-ong-nội-thì-dùng-được-không)); tổ gần như im tiếng, micro hỏng hay máy ghi dừng thì vẫn nhắn.
- Dời tổ sang khu khác thì kéo cả thư mục của tổ sang khu mới. Sổ của tổ đi theo, không phải nghe lại từ đầu.
- Bán tổ hay bỏ tổ thì xóa thư mục của tổ. Trạm nhắn một tin là thôi theo dõi tổ đó.
- Đổi sang micro loại khác hay dời chỗ micro thì tiếng lúc khỏe cũ không còn dùng được: xóa các tệp trong `khoe` của tổ, cất bản ghi mới lúc tổ khỏe vào đó. Thay bằng micro cùng loại, đúng chỗ cũ thì để nguyên ([câu 42 phần phản biện](phan_bien.md#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)). Trạm chỉ tính những tệp đang nằm trong `khoe`. Còn khi mở tổ thấy khỏe thì **đừng** thay: thay thì máy bỏ sót nhiều hơn ([câu 28 phần phản biện](phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)).
- **Không muốn đụng tới thư mục `khoe`** thì dùng điện thoại: mở trang của trạm, vào **Mở tổ**, bấm **Thấy chúa hoặc trứng mới** rồi **Lưu, lấy tiếng khỏe từ giờ**. Trạm lấy mười hai bản kế tiếp, tính từ một giờ sau đó, tệp nằm yên chỗ cũ. Sau này ai bỏ tệp mới vào `khoe` thì trạm dùng tệp mới ấy.
- Máy ghi một mạch nhiều giờ vào một tệp: tệp dài hơn 30 phút thì trạm nghe năm phút đầu của mỗi giờ, cỡ bằng dữ liệu nhóm đã đo.
- Máy AudioMoth thường ghi giờ quốc tế (UTC) và để lại ghi chú trong tệp WAV. Trạm đọc ghi chú đó rồi đổi sang giờ của máy tính; tên tệp giữ nguyên. Phần này mới thử trên tệp dựng theo đúng kiểu ghi chú ấy, chưa có máy thật để thử.

## 3. Đưa tiếng từ tổ về trạm

> **Mục tiêu:** tiếng tự về đúng thư mục của tổ, không ai phải đi lấy thẻ nhớ.\
> **Điểm nhấn:** đừng bao giờ để lẫn micro của hai tổ. Máy so mỗi tổ với chính nó, nên lẫn micro là đèn sai mà không ai hay.

| Cách | Cần gì | Công mỗi lượt | Đã thử tới đâu |
| --- | --- | --- | --- |
| **Micro cắm vào máy tính nhỏ** | Một máy tính có điện và Wi-Fi cho vài thùng kê gần nhau, mỗi thùng một micro USB | Không | Chương trình đã ghi trọn năm phút từ hai micro ảo phát lại tiếng ong thật. Chưa có micro thật, chưa ở trại |
| **[Máy ghi tự ráp](may_ghi_tu_rap.md) gửi qua Wi-Fi** | Mỗi thùng một máy 307.000 đồng, chưa có thẻ, nguồn và hộp; Wi-Fi của trại phủ tới thùng | Không | Trọn đường, từ micro tới tin nhắn, bằng máy giả lập, mạng thật và mô hình thật. Chưa ráp máy thật |
| **Máy ghi khác hay điện thoại cũ tự đồng bộ** | Máy ghi theo lịch và cất vào thư mục chia sẻ của trại | Không | Chưa thử |
| **Thẻ nhớ** | Hai thẻ mỗi tổ, đổi cho nhau; máy ghi nào cũng được, kể cả [bộ tự ráp](may_ghi_tu_rap.md) | Chừng một phút mỗi tổ | Không cần trạm: đưa thẻ [thẳng vào trang](huong_dan_nguoi_nuoi.md#4-lập-trại-đưa-cả-thẻ-nhớ-vào-một-lần). Trạm coi 36 giờ không có tệp mới là máy hỏng nên sẽ nhắn thừa |

**Muốn xem trước khi mua gì:** `python scripts/thu_tron_duong.py`. Bốn máy ghi giả lập nghe tiếng ong thật, gửi về trạm, trạm nghe rồi nhắn, trang hiện trại bốn tổ; chừng một phút, không cần phần cứng nào. Trong đó có một tổ mất chúa mà máy bỏ sót, để thấy đúng sức của nó.

**Lắp cách thứ nhất, bốn bước**

1. Cài: `pip install sounddevice`; trên Linux thêm `sudo apt install libportaudio2`. Máy chỉ ghi mà không chạy trạm thì không cần thư viện nào khác.
2. Cắm từng micro một, chạy `python scripts/ghi_tieng.py` để xem tên. Trên Linux, cột đầu là cổng USB, như `1-1.2`; dán nhãn tên tổ lên đúng cổng đó.
3. Đặt micro vào tổ, nghe thử một phút trước khi rời thùng. Máy nói tiếng vào tốt không và có nghe ra tiếng ong không.
4. Chạy thật. Mỗi giờ các micro cùng ghi năm phút, mỗi tổ một tệp.

```bash
python scripts/ghi_tieng.py                                    # xem tên micro
python scripts/ghi_tieng.py D:/trai "Khu A/To 1=1-1.2" --thu   # nghe thử một phút
python scripts/ghi_tieng.py D:/trai "Khu A/To 1=1-1.2" "Khu A/To 2=1-1.3" --khoe
```

Bên trái dấu bằng là thư mục của tổ, bên phải là micro. `--khoe` chỉ thêm khi vừa mở tổ thấy chúa và trứng mới; đậy nắp, chờ ong yên lại rồi mới chạy. Mười hai bản đầu vào thư mục `khoe`, các bản sau vào thư mục của tổ.

- **Gọi micro bằng cổng USB, hoặc bằng tên, đừng bằng số.** Khởi động lại máy thì số có thể đổi chỗ; cổng thì không. Hai tổ được gán cùng một micro thì chương trình không ghi tổ nào cả và nói rõ.
- **Dây ngắn.** Cáp USB dài tối đa 5 m, nên một máy chỉ lo được vài thùng ở gần. Trại rộng thì mỗi cụm thùng một máy, cùng cất vào một thư mục chia sẻ.
- **Giờ phải đúng.** Phần lớn máy Raspberry Pi không giữ giờ khi mất điện, bật lên mà không có mạng là sai giờ. Chương trình báo khi đồng hồ chạy lùi so với bản ghi trước.
- **Máy tính xách tay thì cắm điện và đừng gập lại.** Máy ngủ là không ghi. Trên Windows, chương trình ghi và trạm tự giữ cho máy không ngủ lúc không ai dùng; máy khác thì tắt chế độ ngủ trong phần cài đặt nguồn.
- **Chỗ chứa.** Mỗi tổ 230 MB một ngày. Trại 40 tổ mỗi ngày chừng 9 GB, ổ 500 GB chứa được gần hai tháng. Trạm tự tính còn chỗ cho mấy ngày và nhắn trước khi đầy. Trạm không tự xóa bản ghi nào: bản ghi quanh ngày mất chúa là thứ nhóm cần nhất.
- **Micro hỏng thì điện thoại biết.** Sau mỗi giờ, chương trình ghi lại micro nào không có tiếng, tiếng quá nhỏ hay bị vỡ. Hỏng hai lần liền là trạm nhắn.
- **Bo micro tự chỉnh âm lượng cũng được,** như loại MAX9814: thử bằng máy tính thì đèn ra màu khác ở 9 trong 100 giờ, trong mức cho phép ([câu 29 phần phản biện](phan_bien.md#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không)). Chưa thử bằng bo thật.
- **Micro nghe được cả tiếng người** đứng nói cạnh thùng. Báo trước cho người trong trại.

**Nhận tiếng của máy ghi tự ráp**

Đặt cho trạm một khóa, rồi chạy trạm có `--web`. Trạm in ra dòng `tram = …` để chép vào `may-ghi.txt` trên thẻ của từng máy:

```bash
# Windows PowerShell:  $env:NGHE_TO_KHOA = "khoa-cua-trai"
export NGHE_TO_KHOA=khoa-cua-trai
python scripts/tram.py D:/trai --web 8000
```

- Mỗi giờ máy ghi xong thì gửi, trạm cất đúng thư mục của tổ. Rớt mạng thì bản ghi nằm chờ trên thẻ, giờ sau gửi bù, mỗi giờ nhiều nhất mười hai bản.
- Mọi máy ghi lấy giờ của trạm, nên cả trại chung một giờ. Đồng hồ của trạm sai là cả trại sai.
- Trạm chỉ nhận tệp WAV có tên theo giờ, chỉ cất vào thư mục của tổ, không ghi đè lên bản đã có. Máy nào nói sai khóa thì bị từ chối.
- Khóa đi trong Wi-Fi không được mã hóa: chỉ dùng trong mạng của trại, và đừng lấy mật khẩu đang dùng chỗ khác.

## 4. Chạy trạm

> **Mục tiêu:** có tin đầu tiên trên điện thoại trong mười phút.\
> **Điểm nhấn:** thử một lần với `--mot-lan` trước, thấy đúng rồi mới để chạy liên tục.

**Trên Windows, bấm đúp `mo-tram.cmd`.** Lần đầu trạm tự tải thư viện rồi hỏi ba câu: thư mục của trại ở đâu, điện thoại nào nhận tin, có tự chạy mỗi khi bật máy không. Nó tạo sẵn thư mục cho từng tổ, nối với điện thoại qua ntfy hoặc Zalo, gửi tin thử tới khi điện thoại hiện lên. Từ lần sau bấm đúp là trạm nghe luôn. Máy chưa có Python thì nó chỉ chỗ cài. Muốn đổi câu trả lời thì mở cửa sổ lệnh ở thư mục này, gõ `mo-tram.cmd --hoi-lai`. Máy khác Windows: `pip install -r requirements-tram.txt` rồi `python scripts/mo_tram.py`, cũng ba câu ấy.

**Nhận tin bằng ntfy hay Zalo?** Muốn chắc nhất thì đặt cả hai, chương trình có hỏi.

| | ntfy | Zalo |
| --- | --- | --- |
| Phải cài gì | Một ứng dụng | Không, dùng Zalo đang có |
| Phải làm gì | Gõ tên kênh mà trạm đặt cho | Tự tạo một bot, chừng năm phút |
| Máy trạm mất điện, mất mạng | Điện thoại vẫn có tin, sau 12 giờ | **Không báo được** |
| Đã thử tới đâu | Máy chủ ntfy thật, chạy trên máy tính. Chưa thử trên điện thoại | Máy chủ giả, trả lời đúng theo [tài liệu của Zalo](https://bot.zapps.me/docs/). Chưa gửi qua Zalo thật, vì nhóm chưa có bot |

**Đặt Zalo, bốn bước**

1. Trên máy trạm, mở chat.zalo.me rồi đăng nhập Zalo của bạn, để lát nữa chép mã khỏi phải gõ tay.
2. Trên điện thoại, mở Zalo, tìm **Zalo Bot Manager**, vào menu của khung chat, bấm **Tạo bot**. Tên phải bắt đầu bằng chữ *Bot*, ví dụ *Bot Trại Ong*. Zalo nhắn lại cho bạn mã của bot (*Bot Token*).
3. Bấm đúp `mo-tram.cmd`, tới câu nhận tin thì gõ **2** rồi dán mã. Trạm đã đặt từ trước thì chạy `mo-tram.cmd --hoi-lai`.
4. Từ mỗi điện thoại sẽ nhận tin, nhắn cho bot một chữ, ví dụ *alo*. Trạm gửi lại tin thử; điện thoại hiện lên là xong.

- **Bước 4 không bỏ được:** Zalo chỉ cho bot nhắn cho người đã nhắn cho nó.
- **Gói miễn phí** cho mỗi bot 50 người và 3.000 tin một tháng (đọc trên trang của Zalo ngày 27/12/2026). Bốn tổ đã thử, tổ nào cũng có chuyện, hết 25 tin trong 64 ngày. Theo nhịp đó trại 40 tổ gửi chừng 500 tin một tháng tới mỗi điện thoại, nên đủ cho sáu máy.
- **Ai có mã của bot** thì gửi tin được thay bot. Lỡ lộ thì chặn bot cũ trên mỗi điện thoại, tạo bot khác rồi làm lại từ bước 2.

**Muốn tự đặt từng thứ,** hay dùng Telegram:

1. Trên điện thoại, cài ứng dụng **ntfy**, bấm dấu cộng, đặt tên kênh khó đoán, ví dụ `trai-ong-7f3kq2`. Ai biết tên kênh đều đọc được tin, nên đừng đặt tên dễ như `trai-ong`.
2. Trên máy tính:

```bash
# Windows PowerShell:  $env:NGHE_TO_NTFY = "https://ntfy.sh/trai-ong-7f3kq2"
export NGHE_TO_NTFY=https://ntfy.sh/trai-ong-7f3kq2
python scripts/tram.py D:/trai --mot-lan      # xem một lần rồi thôi
python scripts/tram.py D:/trai                # cứ 5 phút xem một lần
python scripts/tram.py D:/trai --web 8000     # mở thêm trang cho điện thoại cùng Wi-Fi, có mã vào
```

| Muốn gửi tới | Đặt biến | Ghi chú |
| --- | --- | --- |
| ntfy | `NGHE_TO_NTFY` | Địa chỉ đầy đủ của kênh. Có thể tự dựng máy chủ ntfy |
| Zalo | `NGHE_TO_ZALO_TOKEN`, `NGHE_TO_ZALO_CHAT` | Nhiều điện thoại thì cách nhau bằng dấu phẩy. Để `mo-tram.cmd` tìm số của từng máy thì nhanh hơn |
| Telegram | `NGHE_TO_TELEGRAM_TOKEN`, `NGHE_TO_TELEGRAM_CHAT` | Tạo bot bằng BotFather |
| Nơi khác | `NGHE_TO_WEBHOOK` | Nhận một gói JSON: tiêu đề, nội dung, tổ, khu, màu đèn, giờ, đường dẫn mở tổ. Tin chung của cả trại thì phần tổ để trống |

**Muốn nghe luôn trên điện thoại** thì đặt thêm `NGHE_TO_GUI_TIENG=1`. Sau tin chữ của một tổ sẽ có một đoạn mười giây: năm giây lúc tổ khỏe, rồi năm giây ở chỗ làm đèn đổi màu. Hai bên được chỉnh to bằng nhau, để tai chỉ còn so kiểu kêu. Đoạn tiếng tới sau và không đổ chuông thêm; không gửi được thì tin chữ vẫn tới. Mặc định trạm **không** gửi tiếng, vì tiếng phải đi qua máy chủ của ntfy, Zalo hay Telegram, mà micro trong thùng có khi nghe cả người nói bên cạnh. Trên ntfy.sh, đoạn tiếng [chỉ giữ ba giờ](https://docs.ntfy.sh/publish/).

**Mở trang trên điện thoại.** Có `--web` (hoặc chạy bằng `mo-tram.cmd`) thì trên máy chạy trạm, ở **Trại của tôi**, bấm **Mở trên điện thoại**: quét mã hiện ra bằng điện thoại cùng Wi-Fi là vào được. **In nhãn dán thùng** cũng ở đó: quét mã trên nhãn bằng điện thoại nào của trại cũng mở đúng tổ.

**Trạm có khóa: mã sáu số, mỗi điện thoại nhập một lần.** Lần đầu chạy, trạm tự đặt mã, hiện nó ở cửa sổ của trạm và ở mục *Mở trên điện thoại*. Quét ô vuông ở mục đó thì khỏi phải gõ. Điện thoại nào mở trang theo cách khác, kể cả quét nhãn dán thùng, thì trang hỏi mã một lần rồi nhớ luôn. Máy đang chạy trạm thì không bị hỏi.

- **Muốn đổi mã,** khi mất điện thoại hay có người nghỉ việc: chạy `python scripts/tram.py D:/trai --web 8000 --doi-ma`, hoặc xóa tệp `so-khoa.json` trong thư mục của trại rồi chạy lại trạm. Mọi điện thoại phải nhập lại.
- **Nhập sai mười lần trong mười phút** thì trạm thôi nhận máy mới cho tới hết mười phút. Máy đã vào vẫn dùng bình thường.
- Không muốn khóa thì thêm `--khong-khoa`. Khi đó ai cùng mạng Wi-Fi đều xem được sổ và nghe được bản ghi.

**Giữ địa chỉ của máy trạm đứng yên.** Địa chỉ này do bộ phát Wi-Fi cấp, có thể đổi khi máy hay bộ phát khởi động lại; đổi rồi thì nhãn đã in và máy ghi gửi qua Wi-Fi đều tìm không ra trạm. Trước khi in nhãn, vào trang cài đặt của bộ phát, chọn máy trạm rồi giữ cố định địa chỉ cho nó (mục này thường tên là *DHCP reservation*, *Address reservation* hoặc *Gán IP tĩnh*).

Khóa, tên kênh và mã của bot chỉ nằm trong biến môi trường, không ghi vào sổ, không hiện trên màn hình. Đặt bằng `mo-tram.cmd` thì chúng nằm trong một tệp riêng của tài khoản Windows đó, ngoài kho mã và ngoài thư mục của trại.

## 5. Trạm nhắn gì, khi nào

> **Mục tiêu:** đọc tin là đi được ngay, không phải mở máy tính.\
> **Điểm nhấn:** đèn phải giữ một màu ba bản ghi liền thì trạm mới nhắn, nên số tin ít hơn hẳn số lần đèn đổi màu.

Một tin thật, trạm vừa nghe xong mười hai bản ghi của một tổ mất chúa:

```text
Tổ 1, khu A: ong chúa có vấn đề
Vì sao: 4 giờ nay đàn kêu khác nhiều so với lúc khỏe.
Làm gì: mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa.
Nghe thử: tệp 20261225_235429.ogg, giây 5 đến 10.
Máy có thể nhầm, nhất là sau mưa to, gió lớn. Mở tổ mới biết chắc.
```

Chạy kèm `--web` thì bấm vào tin là trang mở đúng tổ đó: hình 3D của thùng, tiếng lúc khỏe và lúc máy báo, bốn chỗ cần nhìn. Điện thoại phải đang dùng Wi-Fi của trại.

| Tin | Khi nào |
| --- | --- |
| **Tổ 1, khu A: đã có tiếng lúc khỏe** | Vừa đủ tiếng để so, mỗi tổ một lần. Tin hỏi lại: lúc ấy có mưa to, máy nổ hay loa chạy gần không. Có, dù chỉ một giờ, thì xóa bản ấy rồi ghi lại, vì mọi ngày sau đều so với tiếng này. Chưa tới sáu bản thì tin này và mọi tin đèn vàng, đèn đỏ đều nhắc là **đèn chưa chắc**, tới khi ghi đủ |
| **Tổ 3, khu B: tổ gần như im tiếng** | Máy vẫn ghi đều mà ba bản liền, tiếng ong chưa bằng một phần mười lúc khỏe: đàn có thể đã bỏ đi hoặc chết, micro có thể bị rơi, bị bít |
| **Tổ 4, khu A: ong chúa có vấn đề** | Đèn đỏ ba bản ghi liền |
| **Tổ 7, khu B: tiếng hơi lạ** | Đèn vàng ba bản ghi liền, trước đó đang xanh |
| **Tổ 4, khu A: đèn đã xanh lại** | Đèn xanh ba bản ghi liền sau khi đã nhắc |
| **5 tổ (khu A, khu B): tiếng hơi lạ** | Hơn ba tổ cùng có một chuyện trong một lượt thì gộp một tin, mỗi tổ một dòng |
| **Trại hôm nay, 26/12: 2 tổ cần mở (khu A)** | Mỗi sáng một lần, 6 giờ. Mỗi tổ cần mở một dòng, kèm khu và lý do. Tổ đã mở, đang chờ ngày hẹn thì nằm mục riêng. Tổ nào ghi bằng tệp nén mạnh quá, micro nào hỏng, ổ đĩa còn dưới mười ngày thì có thêm một dòng |

Tin mỗi sáng xếp sẵn theo việc phải làm. Tin dưới đây do trạm viết khi nghe bản ghi thật xếp thành một trại năm tổ; hai lần mở tổ thì đặt ra để thử:

```text
Trại hôm nay, 27/12: 2 tổ cần mở (khu B, khu A)
TỚI HẸN XEM LẠI:
- Tổ 4, khu B: Trên cầu đã đánh dấu có mũ chúa mới không?
MỞ TỔ hôm nay hoặc ngày mai, nghi ong chúa có vấn đề:
- Tổ 1, khu A: 4 giờ nay đàn kêu khác nhiều so với lúc khỏe.
Tìm ong chúa, trứng mới, mũ chúa.
CHỜ NGÀY HẸN:
- Tổ 2, khu A: có mũ chúa, xem lại 22/01.
Chưa cần mở: Tổ 3, Tổ 5.
Máy có thể nhầm, nhất là sau mưa to, gió lớn. Mở tổ mới biết chắc.
```

Máy móc có chuyện thì trạm cũng nhắn, mỗi chuyện một lần, để máy hỏng không trông giống tổ yên ổn:

| Tin | Khi nào |
| --- | --- |
| **Tổ 5, khu B: không có bản ghi** | Quá 36 giờ không có tệp mới |
| **Tổ 6, khu B: không nghe rõ ong** | Tệp mới vẫn tới, mà quá 36 giờ không bản nào nghe rõ tiếng ong |
| **Tổ 2, khu A: cần xem lại micro** | Micro không ghi được, hoặc tiếng quá nhỏ hay bị vỡ, hai lần liền |
| **Máy ghi đã dừng: 6 tổ (khu A)** | Máy thu tiếng im quá ba giờ |
| **Tổ 3, khu A: ngày giờ của máy ghi bị sai** | Có bản ghi mang ngày của tương lai. Trạm bỏ qua bản đó |
| **Ổ đĩa của trạm sắp đầy** | Chỉ còn chỗ cho dưới ba ngày ghi âm |
| **Trạm không nghe được trại** | Ba lượt liền không đọc được thư mục: ổ rời ra, mất đường mạng, ổ đầy. Có lại thì nhắn tiếp một tin và tự nghe bù |
| **Tổ 7, khu B: không thấy thư mục** | Thư mục của tổ không còn trong ba lượt liền |
| **Tổ 1, khu A: không mở được thư mục** | Thư mục còn đó mà ba lượt liền không đọc được, như khi thẻ nhớ hỏng một chỗ. Các tổ khác vẫn được nghe. Mở lại được thì nhắn tiếp một tin |

Hai dòng đầu là chuyện của từng tổ, nên sáng nào danh sách cũng còn nhắc, dưới mục *Máy không nghe được tổ*, tới khi máy nghe lại được.

**Mở tổ xong, bấm *Lưu vào sổ* trên trang là trạm biết.** Mọi điện thoại trong trại đều thấy tổ đó đã mở, thấy gì, hẹn ngày nào, nên không ai mở lại lần nữa. Trạm thôi giục tổ đó, cả trong tin mỗi sáng lẫn khi đèn xanh rồi đỏ lại; tới ngày hẹn thì nhắc xem lại. Đèn xấu đi sau lần mở thì trạm vẫn giục như thường. Lúc ghi mà điện thoại ở ngoài sóng Wi-Fi thì về tới nơi, mở trang là tự gửi bù.

**Quay mật, dời trại, chia đàn cũng ghi trên điện thoại,** một lần cho cả trại: [Ghi việc vừa làm](huong_dan_nguoi_nuoi.md#9-quay-mật-dời-trại-chia-đàn-ghi-một-lần-cho-máy-biết). Trạm cho đèn nghỉ hoặc bỏ tiếng khỏe cũ theo từng việc, và trong lúc đó không gửi tin đèn đỏ. Tổ gần như im tiếng thì vẫn gửi ngay.

**Im lặng không có nghĩa là trại yên.** Máy trạm mất điện, mất mạng hay bị tắt thì nó không tự nhắn được nữa. Nên cứ mỗi giờ trạm gửi sẵn cho ntfy một tin hẹn giờ, và tin gửi sau thay tin gửi trước:

- Trạm còn chạy thì tin đó không bao giờ tới điện thoại.
- Trạm im quá 12 giờ thì điện thoại nhận **Trạm im từ 14:05 ngày 27/12**, kèm việc phải xem. Rơi vào ban đêm thì tin chờ tới 6 giờ 15 sáng.
- Trạm chạy lại thì nhắn **Trạm đã chạy lại** và tự nghe bù.
- Bấm Ctrl+C để tắt trạm có chủ ý thì tin hẹn được rút lại. Đóng cửa sổ bằng dấu ✕ hay tắt máy thì không, vì trạm không kịp rút.

Zalo, Telegram và webhook không giữ được tin hẹn giờ, máy chủ ntfy tự dựng thì phải từ bản 2.16 (tháng 1/2026). Trại nhận tin bằng đường đó thì nhớ một điều: ngày nào lúc 6 giờ sáng cũng có tin của trại, **sáng nào không có là ra xem máy trạm.** Trang đang mở trên điện thoại mà không nối được với trạm thì tự ghi rõ đèn là của lúc mấy giờ.

Về đàn ong, trạm chỉ nhắn hai chuyện: ong chúa, và tổ gần như im tiếng. Nó chưa nghe ra bệnh ấu trùng hay ve, nên không có tin nào nói tổ bị bệnh.

Mất mạng thì tin nằm lại trong sổ và gửi ở lần xem sau, riêng cho từng nơi nhận. Tệp hỏng được ghi vào sổ kèm lý do, không làm dừng trạm.

Đem luật này chạy lại trên sổ của bốn tổ thật (điểm lấy từ bản chưa từng nghe tổ đang chấm):

| Tổ | Theo dõi | Lần đèn đổi màu | Tin gửi ra | Trong đó là lời nhắc | Nhắc nhầm | Tin đầu tiên sau khi mất chúa |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| S1 | 30 ngày | 17 | 9 | 5 | 3 | 45 giờ, tiếng hơi lạ |
| S3 | 7 ngày | 26 | 7 | 5 | 1 | 20 giờ, tiếng hơi lạ |
| S4 | 21 ngày | 17 | 6 | 4 | 2 | 5 giờ, tiếng hơi lạ |
| S5 | 6 ngày | 6 | 3 | 2 | 0 | 39 giờ, tiếng hơi lạ |

Cả bốn tổ mất chúa đều được nhắn, chậm nhất sau 45 giờ. Đổi lại, 6 trong 16 lời nhắc là nhầm. Tổ S1 và S3 mỗi tổ có một lần báo đỏ khi chúa vẫn còn; những lần nhầm còn lại rơi vào lúc đàn đã nhận chúa mới.

Máy ghi bắt đầu sớm hay muộn vài giây thì các con số này xê dịch: ước tính từ 15 đến 21 lời nhắc, trong đó 5 đến 9 là nhầm. Cả bốn lần mất chúa vẫn được nhắn, miễn là mỗi giờ ghi đủ năm phút ([câu 26 phần phản biện](phan_bien.md#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)).

Con số ba bản ghi được chọn vì dễ giải thích, không phải vì thử nhiều số rồi lấy số đẹp nhất. Nó chỉ quyết định lúc nhắn, không đổi mô hình hay hai vạch.

## 6. Để trạm tự chạy

> **Mục tiêu:** mất điện, có điện lại là trạm tự nghe tiếp; để cả năm không ai phải đụng tới.\
> **Điểm nhấn:** một lượt chỉ tốn công cho phần mới. Sổ của 40 tổ ghi suốt một năm vẫn xem xong trong 8 giây.

**Windows:** bấm đúp `mo-tram.cmd`, trả lời *c* ở câu thứ ba. Từ đó mỗi lần có người đăng nhập vào máy là trạm tự chạy trong một cửa sổ thu nhỏ. Thôi không muốn nữa thì chạy lại với `--hoi-lai` và trả lời *k*. Trạm giữ cho máy không tự ngủ; máy xách tay thì cắm điện và đừng gập lại.

**Linux:** lưu đoạn sau thành `/etc/systemd/system/nghe-to.service`, sửa tên người dùng, ba đường dẫn và tên kênh, rồi chạy `sudo systemctl enable --now nghe-to`. Xem trạm đang nói gì: `journalctl -u nghe-to -f`.

```ini
[Unit]
Description=Tram Nghe To
After=network-online.target
Wants=network-online.target

[Service]
User=ong
WorkingDirectory=/home/ong/beehive-audio-classification
Environment=NGHE_TO_NTFY=https://ntfy.sh/trai-ong-7f3kq2
ExecStart=/home/ong/beehive-audio-classification/.venv/bin/python scripts/tram.py /home/ong/trai --web 8000
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
```

Micro cắm vào máy tính thì làm y như vậy cho `scripts/ghi_tieng.py`, bỏ `--khoe` đi sau ngày đầu.

**Những gì trạm tự lo khi không có ai ở cạnh**

- Mất thư mục chia sẻ, ổ đĩa rời ra, một tệp lạ: lượt đó bỏ dở, lượt sau làm lại, và không tin nào mất. Trạm không tắt.
- Thư mục của một tổ không mở được: các tổ khác vẫn được nghe.
- Cúp điện lúc đang ghi sổ: sổ cũ còn nguyên, vì sổ mới chỉ thay chỗ khi đã nằm trọn trên đĩa. Sổ hỏng vì đĩa thì trạm lấy sổ của ngày hôm trước và nghe lại phần còn thiếu.
- Mạng trả lời lung tung, như trang đăng nhập của nhà nghỉ, hay một nơi nhận tin bị hỏng: tin được giữ lại, các nơi khác vẫn nhận, cửa sổ của trạm nói nơi nào chưa gửi được.
- Lỡ chạy thêm một trạm trên cùng thư mục: trạm sau tự dừng và nói vì sao, nên không tin nào tới hai lần.
- Không có gì mới thì mỗi giờ chỉ ghi sổ nhiều nhất một lần, để thẻ nhớ của máy nhỏ bền hơn.
- Điện thoại mở trang chỉ tải sổ khi sổ có gì mới, và chỉ phần 45 ngày gần nhất của mỗi tổ. Sổ của trạm vẫn giữ đủ.

## 7. Giới hạn

> **Mục tiêu:** biết trước chỗ nào trạm có thể sai.\
> **Điểm nhấn:** trạm làm cho việc nhắc tự động, không làm cho mô hình chính xác hơn.

- Độ đúng của đèn là độ đúng của mô hình: 81 trên 100 lần so ở tổ chưa từng nghe, 56 ở một trại lạ. Xem [câu hỏi phản biện](phan_bien.md).
- **Mưa to, gió lớn làm đèn sai, kể cả một ngày sau khi tạnh.** Trong phép thử, sáu giờ mưa to ngang tiếng ong đổi đèn ở 53 trong 100 giờ ([câu 27](phan_bien.md#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)). Trạm không tự biết trời mưa. Nhiều tổ đổi đèn cùng một lúc thì tin nhắn có nhắc chờ đủ 24 giờ khô ráo. Mùa mưa dầm thì mở tổ theo lịch định kỳ, đừng dựa vào đèn.
- **Máy nổ, loa, đường xe sát thùng cũng làm đèn sai như vậy**, nặng nhất là khi nó chạy đúng lúc ghi tiếng khỏe ([câu 38](phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)). Trạm không tự biết.
- **Đàn bỏ đi thì chưa chắc trạm báo được.** Trên bảy đàn còn đông ong, 76 ngày ghi âm, lời nhắc "tổ gần như im tiếng" chưa lần nào nhầm. Còn bắt trúng được bao nhiêu thì chưa đo, vì chưa có bản ghi nào của một thùng đã trống. Chỗ đặt ồn, hay máy ghi tự chỉnh âm lượng, thì dấu hiệu này dễ mất ([câu 33](phan_bien.md#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)).
- **Khóa của trang chặn người tò mò, không chặn người rành mạng.** Trang chạy bằng `http`, nên ai nghe lén được mạng Wi-Fi thì đọc được cả mã lẫn sổ. Giữ mật khẩu Wi-Fi của trại, và đừng mở cổng này ra Internet ([câu 35](phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại)).
- Trạm và phần ghi từ micro chưa chạy dài ngày ở một trại thật. Con số 8 giây đo trên máy hai nhân với sổ dựng sẵn 350.400 bản ghi, chưa tính lúc mô hình nghe bản mới (mỗi bản chừng một phần tư giây). Phần đã thử: tệp âm thanh thật của ba tổ ở hai khu đi qua mô hình thật, bấm tin rồi mở đúng tổ trên trang cỡ điện thoại, tin và đoạn tiếng gửi tới một máy chủ giả đứng thay ntfy, Zalo và Telegram, và bộ kiểm thử cho từng luật ở trên ([trạm](../tests/test_station.py), [Zalo](../tests/test_zalo.py), [micro](../tests/test_micro.py), [máy ghi tự ráp](../tests/test_may_ghi.py)).
