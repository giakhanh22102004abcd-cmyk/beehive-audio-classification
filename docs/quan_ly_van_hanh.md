# Vận hành Nghe Tổ

> **Mục tiêu:** chạy được, theo dõi được, sửa được và làm lại được từ đầu, chỉ với tài liệu này.\
> **Điểm nhấn:** trang web tự phân tích trong trình duyệt nên không cần máy chủ; máy chủ chỉ cần khi muốn có API và mã truy vết.

| Bạn muốn | Xem |
| --- | --- |
| Mở trang và phân tích một bản ghi | [1. Chạy sản phẩm](#1-chạy-sản-phẩm) |
| Nghe nhiều tổ cùng lúc, tự nhắn điện thoại | [Trạm ở trại](tram_o_trai.md) |
| Chấm xem máy có ích ở một trại thật không | [Thử máy ở một trại thật](thu_o_trai.md) |
| Biết tệp nào nhận, tệp nào không | [2. Giới hạn đầu vào](#2-giới-hạn-đầu-vào) |
| Gọi từ chương trình khác | [3. API](#3-api) |
| Tìm lại một câu trả lời đã đưa ra | [4. Theo dõi từng lần phân tích](#4-theo-dõi-từng-lần-phân-tích) |
| Sửa khi có người báo sai | [5. Gỡ lỗi](#5-gỡ-lỗi-từ-lời-báo-tới-chỗ-sửa) |
| Làm lại mọi con số từ âm thanh gốc | [6. Chạy lại từ đầu](#6-chạy-lại-từ-đầu) |
| Đổi mô hình mà không tự lừa mình | [7. Điều kiện nhận một thay đổi](#7-điều-kiện-nhận-một-thay-đổi) |
| Biết ai được làm gì, để lại dấu vết gì | [8. Quy trình và phân quyền](#8-quy-trình-và-phân-quyền) |

Cập nhật 27/12/2026, cho mô hình 2.0.0.

## 1. Chạy sản phẩm

> **Mục tiêu:** chọn đúng cách chạy.\
> **Điểm nhấn:** hai cách cho cùng kết luận; khác nhau ở chỗ âm thanh được xử lý ở đâu.

| | Trang tĩnh | Có máy chủ |
| --- | --- | --- |
| Lệnh | Windows: bấm đúp `mo-trang.cmd`. Máy khác: `python -m http.server 8000 --bind 127.0.0.1 --directory web/static` | `python web/server.py` |
| Cần cài | Windows: không cần gì. Máy khác: Python 3.8 trở lên | Python từ 3.11 đến 3.15 và `requirements-tram.txt` (71 MB) |
| Âm thanh đi đâu | Ở lại trong trình duyệt | Tới máy chủ trên cùng máy, không được lưu |
| Mã truy vết | Không | Có, mỗi lần phân tích một mã |
| API cho chương trình khác | Không | Có |
| Mở được khi mất mạng | Có, nếu đã mở một lần | Như bên trái |
| Đèn của trạm hiện trên trang | Không | Có, khi đặt `NGHE_TO_TRAI` là thư mục của trại |
| Đưa lên mạng | GitHub Pages hoặc bất kỳ nơi nào chứa tệp tĩnh | Phải chặn `/api/stats` và `/api/trace` trước |

**Sổ của người nuôi** nằm trong trình duyệt (IndexedDB `nghe-to-so`, mỗi tổ một ngăn), không rời khỏi máy. Chỉ khi mở trang từ trạm của trại thì các lần mở tổ mới được chép về trạm đó, ngay trong Wi-Fi của trại. Mỗi tổ giữ đủ chi tiết của 48 bản ghi mới nhất; bản cũ hơn chỉ giữ giờ ghi, điểm và bảy phần của điểm, đủ để tính lại mọi màu đèn. *Sao lưu sổ* ghi cả trại ra một tệp JSON có cùng khung với sổ của trạm, nên trang mở được cả hai loại; khi mở, từng trường được kiểm lại, thứ lạ bị bỏ. Tệp không chứa âm thanh. Thử với 40 tổ trong 60 ngày, mỗi giờ một bản (57.600 bản ghi): tệp nặng 12 MB, mở lại trang mất chừng một giây trên máy tính hai nhân.

**Trên điện thoại,** thông báo và mở khi mất mạng chỉ chạy khi trang nằm ở địa chỉ `https`; trình duyệt không cho phép ở địa chỉ `http` thường, trừ `127.0.0.1`. Bản lưu để mở khi mất mạng (khoảng 7 MB, không gồm 29 bản ghi mẫu) do `web/static/sw.js` giữ. Tệp này được `build_page.py` ghi lại mỗi lần dựng trang, kèm phiên bản mới, nên người dùng nhận bản mới ở lần mở kế tiếp có mạng.

**Trang có nhẹ không?** Lighthouse 13.9 của Google, giả làm điện thoại tầm trung trên mạng 4G chậm, cho tốc độ 95–97 trên 100; ba mục dễ tiếp cận, đúng chuẩn và dễ tìm đều 100. Lần mở đầu tải 0,7 MB. Mô hình 3D (1,7 MB) tải sau, khi trang đã hiện; lần đo này chưa có nó vì máy đo không có chip đồ họa. Máy chủ lúc đo nén tệp như GitHub Pages; lệnh `http.server` ở trên không nén nên tốc độ còn 86–88. Chưa đo trên điện thoại thật.

**Chạy trên trình duyệt nào?** Chrome, Edge, Firefox và Safari. Mỗi lần đẩy lên, GitHub tự mở trang rồi làm việc của người nuôi (đưa cả thẻ nhớ vào, nghe tiếng, mở tổ từng bước, in nhãn, dùng lúc mất mạng) trên Chrome, Firefox và nhân của Safari; trên Windows thì mở thử bằng Edge. Bản cũ thì đã mở và xem bằng mắt ở Chrome 92, Chrome 110 và nhân của Safari 15.4. Nhân của Safari ở đây chạy trên máy tính; chưa ai mở trang trên iPhone thật. Riêng việc phát tiếng thì trên nhân này GitHub chỉ đo tệp mà trang đưa ra chứ không bấm phát: bản chạy trên Linux dùng bộ phát khác iPhone, và hay treo ở máy không có loa.

Hai cách chạy cùng một mô hình: `scripts/09_web_model.py` chép mô hình trong `models/nghe_to/` thành một tệp 1,3 MB, không học lại gì. Trang, trạm và máy chủ cùng đọc tệp đó. Vì vậy trạm chỉ cần numpy ([`light.py`](../src/beehive/light.py)); torch, scikit-learn và LightGBM chỉ còn dùng để học lại. [Hai](../tests/test_browser_engine.py) [bộ thử](../tests/test_light.py) so từng cách với bản đầy đủ trên cùng bản ghi.

## 2. Giới hạn đầu vào

> **Mục tiêu:** biết trước tệp nào sẽ bị từ chối, và chỉnh máy ghi thế nào cho đèn chắc nhất.\
> **Điểm nhấn:** mỗi giờ năm phút, tệp WAV, cùng một chỗ đặt máy.

| Giới hạn | Trang tĩnh | Có máy chủ |
| --- | --- | --- |
| Định dạng | WAV và OGG Vorbis luôn được; FLAC, MP3, M4A tùy trình duyệt | WAV, FLAC, OGG, MP3 |
| Dung lượng | Tùy bộ nhớ của máy | 200 MB |
| Độ dài | 1 giây tới 30 phút; tệp WAV dài hơn thì lấy năm phút đầu của mỗi giờ | 1 giây tới 30 phút |
| Tần số lấy mẫu | Bất kỳ, tự đổi về 8 kHz | Như bên trái |
| Số bản ghi | Mỗi lần tối đa 200.000 tệp; sổ tùy bộ nhớ của trình duyệt | 5.000 mỗi lần gộp |

Tệp hỏng hoặc sai định dạng cho một câu báo lỗi bằng tiếng Việt, nói rõ phải làm gì.

**Ghi bao lâu.** Đo trên bốn tổ, chấm bằng bản chưa nghe tổ đó ([câu 24 phần phản biện](phan_bien.md#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)):

| Mỗi giờ ghi | AUROC tổ lạ | Đỏ nhầm trong 100 giờ yên ổn | Dung lượng một tổ mỗi ngày (WAV 16 kHz, một kênh) |
| --- | ---: | ---: | ---: |
| 1 phút | 0,74 | 18 | 46 MB |
| 2 phút | 0,76 | 15 | 92 MB |
| 3 phút | 0,77 | 13 | 138 MB |
| **5 phút** | **0,78** | **13** | 230 MB |

**Loại tệp.** WAV và FLAC giữ nguyên tiếng. MP3 và M4A từ 128 kbit/s cho đèn như WAV; nén mạnh hơn thì đèn có thể đổi vì tệp, nên trang và trạm nhắc chỉnh lại máy ghi ([câu 25](phan_bien.md#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)). Chọn loại nào thì giữ loại đó từ lúc ghi tiếng lúc khỏe. Nút *Thu âm* của trang ghi thẳng ra WAV.

## 3. API

> **Mục tiêu:** dùng Nghe Tổ từ chương trình khác.\
> **Điểm nhấn:** hai lời gọi là đủ: phân tích từng bản ghi, rồi gộp thành kết luận trong ngày.

| Lời gọi | Gửi gì | Nhận gì |
| --- | --- | --- |
| `POST /api/analyze` | Tệp âm thanh; có thể kèm mốc của tổ và số đo cảm biến | Điểm thô, từng đoạn 5 giây, mỗi dải tần góp bao nhiêu vào điểm, ghi chú, mã truy vết |
| `POST /api/monitor` | Danh sách bản ghi của một tổ: giờ, điểm thô, có phải mốc không | Mức Ổn, Theo dõi hoặc Báo động, và vì sao |
| `GET /api/model` | | Thẻ mô hình: luật, ngưỡng, độ tin đã đo |
| `GET /api/stats?days=7` | | Các con số theo dõi ở mục 4 |
| `GET /api/trace/<mã>` | | Dòng truy vết của một lần phân tích |
| `GET /api/yard` | | Đèn mới nhất của mọi tổ mà [trạm](tram_o_trai.md) đang nghe: khu, lý do, chỗ nên nghe |
| `GET /api/yard/<khu>/<tổ>/<tệp>` | Có thể kèm `?giay=` để lấy năm phút của tệp dài | Một bản ghi của trạm để nghe trên trang; chỉ trả tệp có trong sổ của trạm |
| `PUT /api/mo/<khu>/<tổ>` | JSON một lần mở tổ: giờ, thấy gì, đèn lúc đó, ngày hẹn | `{"moi": true}`, hoặc `false` nếu đã có. Chỉ nhận cho tổ trạm đang nghe |
| `POST /api/vao` | JSON `{"ma": "482913"}` | Đúng mã thì điện thoại giữ một thẻ (cookie) và không bị hỏi nữa. Trạm có khóa thì mọi đường dẫn ở bảng này, trừ `/api/health`, đòi thẻ đó; máy đang chạy trạm thì không ([ai xem được](phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại)) |

Khi máy chủ đang chạy, `/api/docs` cho thử từng lời gọi ngay trên trang.

Đừng dùng kết quả của một lần gọi `/api/analyze` làm kết luận. Kết luận của tổ là kết quả của `/api/monitor` trên các bản ghi trong 24 giờ, có mốc.

## 4. Theo dõi từng lần phân tích

> **Mục tiêu:** trả lời được "vì sao hôm đó máy nói vậy".\
> **Điểm nhấn:** mỗi lần phân tích trên máy chủ để lại một dòng, không chứa âm thanh hay tên tệp.

| Nhóm | Ghi gì | Để làm gì |
| --- | --- | --- |
| Ai trả lời | Tên, phiên bản, mã băm của mô hình và bộ luật | Biết câu trả lời đến từ mô hình nào |
| Nhận gì | Mã băm âm thanh, số byte, định dạng, độ dài, tần số mẫu | Xác nhận đúng tệp khi người dùng gửi lại |
| Từng bước | Thời gian giải mã, nạp mô hình, phân tích | Biết chậm ở đâu |
| Trả gì | Kết luận, điểm 0 đến 1 của mô hình ([không phải phần trăm chắc chắn](phan_bien.md#41-điểm-của-máy-có-phải-là-phần-trăm-chắc-chắn-không)), điểm thô, mốc, ngưỡng, lý do chưa chắc | Giải thích kết luận |
| Lỗi | Bước hỏng, loại lỗi, lời báo | Gỡ lỗi |

Tệp nằm ở `data/traces/suy_luan-NGÀY.jsonl`, giữ 90 ngày, không vào Git. Đổi thư mục bằng `BEEHIVE_TRACE_DIR`, tắt bằng `BEEHIVE_TRACE=0`. Ghi truy vết hỏng thì chỉ đếm, không làm hỏng lần phân tích.

```bash
python scripts/trace_report.py --days 7     # các con số trong tuần
python scripts/trace_report.py --failed     # các lần hỏng
python scripts/trace_report.py --id <mã>    # một lần cụ thể
```

Các số nên nhìn mỗi tuần. Mức "nên xem lại" là điểm bắt đầu do nhóm chọn, chưa đo trên người dùng thật.

| Số | Ý nghĩa | Nên xem lại khi |
| --- | --- | --- |
| `failed` / `requests` | Phần yêu cầu bị hỏng | Trên 10%, hoặc hỏng ở bước `analyze` hay `load_model` |
| `ms_p95` | 5% lần chậm nhất | Gấp đôi tuần trước |
| `share_no_mark` | Người dùng chưa đặt mốc cho tổ | Trên một nửa |
| `share_not_confident` | Kết luận sát ngưỡng | Tăng dần qua các tuần |
| `share_nobee` | Bản ghi không có tiếng ong | Trên 20% |
| `score_raw_mean` | Điểm thô trung bình | Lệch hẳn so với tuần trước: thường do đổi máy ghi hoặc đổi mùa |
| `models` | Mô hình nào đã trả lời | Có hai mã băm trong một ngày mà không có lần phát hành nào |

## 5. Gỡ lỗi: từ lời báo tới chỗ sửa

> **Mục tiêu:** đi từ "máy báo sai" tới một kiểm thử bắt được lỗi đó.\
> **Điểm nhấn:** phân biệt hai việc khác nhau: máy *hỏng* và máy *đoán sai*.

1. Lấy mã truy vết hiện cạnh kết quả, rồi chạy `python scripts/trace_report.py --id <mã>`.
2. `ok` là sai: máy hỏng. Xem `error.stage`. `validate` và `decode` là lỗi của tệp gửi lên; `load_model`, `analyze`, `monitor` là lỗi của chương trình.
3. `ok` là đúng: máy đoán sai. Xem `output.close_call`: `no_mark` là chưa dùng mốc, `alarm_threshold` là điểm sát ngưỡng, `counts.nobee` lớn là bản ghi ít tiếng ong.
4. So `model` trong dòng truy vết với `models/nghe_to/card.json` để biết mô hình đã đổi chưa.
5. Dựng lại: xin người dùng tệp, mã băm trong dòng truy vết xác nhận đúng tệp, chạy lại rồi so `output`.
6. Sửa, và thêm một kiểm thử trong `tests/` bắt đúng trường hợp đó.

## 6. Chạy lại từ đầu

> **Mục tiêu:** đi từ âm thanh gốc tới từng con số và từng hình trong báo cáo.\
> **Điểm nhấn:** không cần làm hết. Đặc trưng và điểm từng giờ đã có trong kho, nên có thể bắt đầu từ giữa.

| Bắt đầu từ | Lệnh | Cần gì |
| --- | --- | --- |
| Điểm từng giờ | `python scripts/check_report.py` | Chỉ Python 3.8 trở lên, khoảng 5 giây |
| Đặc trưng | `python scripts/check_training.py` | `requirements.txt`, khoảng 3 phút |
| Âm thanh gốc | Bảng dưới đây | Khoảng 40 GB ổ trống; GPU cho bước 02 và 04 |

| Bước | Lệnh | Ra gì |
| --- | --- | --- |
| Tải dữ liệu chính (20,7 GB) | `python scripts/download_kaggle.py` | `data/raw/sbcm/` |
| Tải NU-Hive (3,2 GB) | `python scripts/download_nuhive.py` | `data/raw/nuhive/`, có kiểm mã băm |
| 01. Kho âm thanh 8 kHz | `python scripts/01_build_store.py` | `data/processed/` |
| 02. Đặc trưng | `python scripts/02_features.py` | 322 cột mỗi 5 giây, hai loại biểu diễn học sẵn |
| 03. Mô hình cổ điển | `python scripts/03_ml.py <việc>` với `ladder`, `zoo`, `env`, `nested`, `final`, `hives`, `recorder`, `window`, `bee` | `reports/tables/ml_*.csv` |
| 04. Mạng sâu | `python scripts/04_deep.py hive` | `reports/tables/deep.csv` |
| 05. Từ dự đoán ra con số công bố | `python scripts/05_analysis.py --models <tên> --final ml_final` | `reports/final.json`, `reports/tables/final_*.csv` |
| 06. Đóng gói mô hình | `python scripts/06_export.py` | `models/nghe_to/` |
| 07. Dữ liệu cho trang web | `python scripts/07_web_data.py` | `web/static/data/`, `web/static/samples/` |
| 08. Hình | `python scripts/08_figures.py` | `reports/figures/` |
| 09. Mô hình cho trình duyệt | `python scripts/09_web_model.py` | `web/static/model/` |
| 10. Lý do của đèn | `python scripts/10_why.py` | `reports/why.json`, `reports/tables/why_bands.csv`, `web/static/data/why.json`. Thêm `--pieces` khi có âm thanh, để lấy lại các đoạn nghe |
| Trang web | `python web/build_page.py` | `web/static/index.html`, `web/static/sw.js` |
| Tờ tóm tắt để in | `python web/build_summary.py` (cần Playwright) | [`docs/tom-tat-mot-trang.pdf`](tom-tat-mot-trang.pdf) |
| Thùng ong 3D, khi muốn đổi hình | `python web/scene/build.py` | `web/static/hive/`, xem [cách dựng](../web/scene/README.md) |

**Đổi lời nói với người nuôi** thì sửa một chỗ: [`keeper.py`](../src/beehive/keeper.py). Trang và tin nhắn của trạm cùng lấy chữ từ đó. Tám động tác mở tổ, tám phiếu việc và nguồn của chúng nằm ở [`acts.js`](../web/static/acts.js); sửa ở đó thì sửa luôn câu ấy trong [hướng dẫn cho người nuôi](huong_dan_nguoi_nuoi.md). Kiểm thử giữ ba điều: không có thuật ngữ, không nói máy nghe ra bệnh, trang và hướng dẫn khớp từng câu.

**Mã trang nằm ở đâu.** Trong `web/static/`: `engine.js` phân tích âm thanh, `app.js` sổ và phần kỹ thuật (kèm `analyst.js` ai phân tích bản ghi mới, `chart.js` vẽ biểu đồ, `analysis.js` một bản phân tích, `shelf.js` tiếng được cất lại), `card.js` đưa cả thẻ nhớ vào, `paper.js` và `qr.js` những gì in ra giấy, `book.js` cất và sao lưu sổ, `sound.js` phát tiếng trên mọi điện thoại, `visit.js` mở tổ, `why.js` lý do của đèn. Khung trang ở `web/page/index.template.html`.

Phần của người nuôi do `field.js` dựng lên từ nhiều mảnh, mỗi mảnh một tệp làm một việc: `keeper.js` giữ lời của từng màu đèn và tình trạng một tổ, `hero.js` màn đầu, `today.js` trại hôm nay, `rows.js` danh sách tổ, `round.js` lượt đi và tin gửi người khác, `notebook.js` sổ của từng tổ, `alerts.js` lời nhắc và lịch, `labour.js` tính công, `loud.js` thử chỗ ồn, `from-station.js` nối với trạm, `lazy3d.js` tải hình 3D khi sắp cuộn tới.

iPhone trước iOS 18.4 không đọc được tệp OGG, nên `sound.js` có bộ đọc riêng: `vorbis.wasm`, dựng lại bằng `bash web/vorbis/build.sh`.

**Sửa mã trang** (`web/static/*.js`, `web/static/css/`, `web/scene/src/`) thì soi lại bằng `cd web && npm install && npm run lint`: ESLint tìm lỗi, Prettier giữ một kiểu viết. GitHub chạy lại lệnh này ở mỗi lần đẩy lên. Trang không cần Node để chạy.

**Rồi dùng thử trang như người nuôi,** bằng một trình duyệt thật do máy điều khiển, khoảng một phút rưỡi:

```bash
pip install -e ".[web,dev,browser]" && python -m playwright install --with-deps chromium
python -m pytest tests/test_in_browser.py
```

[Bộ thử này](../tests/test_in_browser.py) mở trang ở bảy cỡ màn hình, từ điện thoại nhỏ tới màn hình lớn, và báo khi có nút bị che hay chữ tràn ra ngoài. Ở năm bề ngang, nó đo cả khoảng cách giữa chữ và khung trong từng trạng thái của trang: chữ đè chữ, chữ dính khung, chữ bị cắt, nút chạm mép. Nó đi trọn một lượt mở tổ, đưa cả thẻ nhớ vào, tắt mạng rồi làm lại, bấm vào tin của trạm, xoay hình 3D. Lần nào nó cũng xem trang có lỗi ngầm không và có gọi ra ngoài không: âm thanh của người dùng không được rời máy. GitHub chạy lại ở mỗi lần đẩy lên. Để biết bộ thử có bắt được lỗi thật, nhóm cố ý làm hỏng trang sáu kiểu; cả sáu đều bị bắt.

**Tệp bấm đúp trên Windows** gồm `mo-trang.cmd` và [`mo_trang.ps1`](../web/mo_trang.ps1), viết cho PowerShell 5.1 có sẵn trong Windows 10 và 11. Nó chỉ nghe ở `127.0.0.1` và chỉ đưa ra tệp trong `web/static/`. [Bộ thử riêng](../tests/test_launcher.py) chạy trên một máy Windows của GitHub ở mỗi lần đẩy lên: so từng tệp, xin thử tệp ngoài trang, bấm hai lần, cổng đang bận, rồi mở trang bằng Edge. `mo-tram.cmd` thì đặt trạm: nó dựng một chỗ riêng cho Python ở `.venv-tram`, còn ba câu hỏi nằm ở [`mo_tram.py`](../scripts/mo_tram.py), cũng [được thử](../tests/test_mo_tram.py) trên chính máy Windows đó, từ bấm đúp tới lúc tin thử được gửi đi.

**Sửa mã Python** thì soi lại bằng `pip install -e ".[dev]"`, rồi `ruff check .` và `mypy`: lệnh trước tìm lỗi, lệnh sau xem kiểu dữ liệu có khớp từ đầu tới cuối không. GitHub cũng chạy lại cả hai.

**Thư viện có lỗ hổng đã biết** thì soi bằng `pip-audit -r requirements.txt --no-deps --disable-pip`. Ngày 27/12/2026, pillow, requests, python-multipart và pytest đã lên bản vá; 17 hình của báo cáo vẽ lại không lệch điểm ảnh nào. Riêng `pillow 13.0.0` còn một lỗi chưa ai vá, nằm ở phép chia của `ImageMath`, phần mà kho không dùng. `torch 2.5.1` và `lightgbm 4.6.0` giữ nguyên, vì mô hình phát hành tính và lưu bằng đúng hai bản đó. Lỗ hổng còn lại của chúng chỉ khai thác được khi mở tệp mô hình của kẻ xấu hoặc chạy mã lạ ngay trên máy, nên chỉ mở mô hình của chính kho. Máy chủ không nhận tệp mô hình nào, còn trang tĩnh không dùng thư viện Python.

Mỗi lần thử sau bản phát hành là một tệp trong [`scripts/experiments/`](../scripts/experiments), có luật và lệnh chạy ở đầu tệp. Muốn để dữ liệu ở ổ khác thì đặt `BEEHIVE_DATA_DIR`.

`06_export.py` ghi đè mô hình đang phát hành. Chỉ chạy sau khi qua mục 7.

## 7. Điều kiện nhận một thay đổi

> **Mục tiêu:** không thay mô hình vì một con số may mắn.\
> **Điểm nhấn:** hiện tại câu trả lời luôn là *chưa*: cần thêm 5 lần mất chúa mới, có ghi ngày, trước khi xét bất cứ mô hình nào. Mô hình đẹp nhất trên bốn tổ đã rơi về 0,47 ở trại mới.

Khi đã đủ sự kiện, một thay đổi phải qua hết các điều sau, ghi ở đầu tệp trước khi chạy:

1. Công thức đang phát hành được chạy lại trong cùng tệp và ra đúng số cũ.
2. Chấm như sản phẩm: mốc của chính tổ, trung bình 24 giờ, lấy số *yếu hơn* giữa câu mất chúa và câu hồi phục, trên cả tổ lạ lẫn máy ghi lạ.
3. Hơn công thức cũ ít nhất 0,03, trung bình trên 3 hạt giống ngẫu nhiên.
4. Không tình huống nào tụt quá 0,01, kể cả ở trại ngoài.
5. Mức tăng không dồn vào một tổ, và còn đúng trong ít nhất 90% số lần lấy mẫu lại theo ngày.
6. Chỉ phương án chính đã khai báo trước mới được nhận.

Tệp luật phải được đẩy lên GitHub *trước* khi chấm, như vòng 15 đã làm, để người ngoài kiểm được thứ tự. Lý do của từng điều: [bộ quy tắc](../reports/chung_cat/quy_tac.md).

## 8. Quy trình và phân quyền

> **Mục tiêu:** ai cũng biết việc của mình bắt đầu từ đâu, qua cửa nào, để lại gì.\
> **Điểm nhấn:** không quy trình nào được nhảy cóc; một ý tưởng không đi thẳng tới bản phát hành.

| Quy trình | Việc làm | Cửa phải qua | Dấu vết để lại |
| --- | --- | --- | --- |
| 1. Dữ liệu | Kiểm giấy phép, mã tổ, ngày ghi; tải; dựng kho | Quy tắc 7, 8, 9, 30 | [`NOTICE.md`](../NOTICE.md) |
| 2. Thí nghiệm | Viết mã, ghi luật nhận hay bỏ, rồi mới chạy | Quy tắc 5 | `scripts/experiments/`, `reports/tables/` |
| 3. Đánh giá | So với luật đã ghi, ghi cả khi thua | Mục 7 | Một dòng trong [nhật ký](../reports/nhat_ky_huan_luyen.md) |
| 4. Phát hành | Xuất mô hình và bộ luật | Chủ dự án đồng ý, kiểm thử qua | `card.json`, mã băm, commit |
| 5. Suy luận | Phân tích bản ghi của người nuôi | Tệp hợp lệ, có tiếng ong | Một dòng truy vết |
| 6. Sự cố | Tìm, dựng lại, sửa | Kiểm thử mới bắt được lỗi cũ | Commit và quy tắc mới |

Nhóm có dùng trợ lý lập trình AI. Phạm vi của nó được đặt sẵn:

| Mức | Việc |
| --- | --- |
| Tự làm | Đọc mã và dữ liệu, viết và chạy thí nghiệm, chạy kiểm thử, ghi nhật ký, tìm tài liệu, đẩy thay đổi làm kho tốt hơn |
| Phải hỏi trước | Đổi `models/nghe_to/`, đổi luật trong `card.json`, tải bộ dữ liệu mới, cài thư viện mới, sửa README hay trang web, xóa tệp của người khác |
| Không bao giờ | Học trên dữ liệu không có giấy phép, đổi luật sau khi thấy số, đưa mật khẩu vào tệp, ghi âm thanh hay tên tệp của người dùng vào log |

Một phiên làm việc được coi là xong khi người đọc sau trả lời được bốn câu, chỉ bằng tệp trong kho: đã thử gì, luật có ghi trước không, số có chạy lại được không, sản phẩm có bị đổi không. Đổi kết quả hay tính năng thì README phải được sửa trong cùng lần đó.

## 9. Chưa có

> **Mục tiêu:** nói trước những chỗ phải làm thêm nếu muốn đưa vào dùng thật.\
> **Điểm nhấn:** chưa có đăng nhập, chưa chạy dài ngày ở một trại thật.

- Các con số ở mục 4 phải có người mở ra xem.
- Thông báo của trang chỉ hiện khi trang đang mở. Muốn nhận tin cả khi đã đóng trang thì dùng [trạm](tram_o_trai.md) hoặc lịch nhắc.
- Máy chủ không có đăng nhập, và chỉ mở trên chính máy đang chạy (`127.0.0.1`).
- Sổ nằm ở trình duyệt, chưa tự đồng bộ giữa các máy; chuyển máy bằng tệp *Sao lưu sổ*.
- Chưa có thiết bị ghi âm đi kèm; người nuôi tự đặt máy ghi và đưa tệp vào.
