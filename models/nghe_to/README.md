# Thẻ mô hình: Nghe Tổ 2.0.0

> **Mục tiêu:** cho biết mô hình làm gì, tin được tới đâu, khi nào không được dùng.\
> **Điểm nhấn:** dùng để *xếp thứ tự tổ cần kiểm tra*. Không dùng để kết luận một tổ khỏe hay mất chúa.

| Nhìn nhanh | Trong một câu |
| --- | --- |
| **Vào** | Âm thanh trong tổ, mỗi giờ một bản khoảng năm phút, không nén hoặc nén từ 128 kbit/s; giờ ghi; 12 giờ đầu được đánh dấu là lúc tổ còn ổn |
| **Ra** | Một trong ba mức mỗi ngày: Ổn, Theo dõi, Báo động, kèm điểm và lý do chưa chắc |
| **Học từ** | 4 tổ, 7.100 đoạn một phút, 118 giờ, California 2022; 1.135 đoạn trong đó [bị lỗi từ nguồn](#dữ-liệu-học) |
| **Nghe gì khi báo đỏ** | Dải 300–600 Hz: trả riêng dải này về như lúc khỏe thì 97 trên 100 giờ đỏ tắt |
| **Tin được tới đâu** | AUROC 0,81 trên tổ lạ; 0,69 ở máy ghi lạ, chưa chắc vì một tổ xếp ngược; **0,59 ở đợt thay chúa lạ và 0,56 ở trại lạ, chưa hơn đoán mò** |
| **Phát hành** | 08/12/2026, không đổi từ đó |
| **Giấy phép** | MIT; khi phân phối lại cần [ghi công NU-Hive](../../NOTICE.md) |

## Dùng khi nào

> **Mục tiêu:** dùng đúng chỗ.\
> **Điểm nhấn:** cần mốc của chính tổ và cần ghi đều mỗi giờ. Thiếu một trong hai thì đừng dùng.

| Nên dùng | Không nên dùng |
| --- | --- |
| Xếp thứ tự tổ cần mở khi có nhiều tổ | Kết luận tổ khỏe vì máy không nhắc |
| Theo dõi một tổ qua nhiều ngày, có mốc | Đoán từ một bản ghi lẻ, không mốc (AUROC 0,57) |
| Khi 24 giờ qua khô ráo, lặng gió, không có máy nổ hay loa sát thùng | Trong lúc mưa to, gió lớn, ồn sát thùng và một ngày sau đó ([câu 27](../../docs/phan_bien.md#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không), [câu 38](../../docs/phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)) |
| Nghiên cứu, học tập, so cách chấm | So mức tuyệt đối giữa hai tổ hoặc hai máy ghi |
| Kèm việc mở tổ kiểm tra bằng mắt | Tự động ra quyết định thay người nuôi |

**Sai theo hướng nào thì hại gì.** Nhắc nhầm làm người nuôi mở tổ thừa một lần, đàn bị xáo trộn. Bỏ sót nguy hiểm hơn: đàn mất chúa lâu ngày khó cứu. Mức theo dõi bỏ sót 35% số giờ có vấn đề, nên lịch kiểm tra định kỳ vẫn phải giữ.

## Tính như thế nào

> **Mục tiêu:** đủ chi tiết để làm lại.\
> **Điểm nhấn:** phần quan trọng nhất không nằm trong mô hình mà nằm ở hai bước sau nó: trừ mốc và gộp ngày.

1. Đưa âm thanh về 8 kHz, cắt thành đoạn 5 giây. Đoạn không có tiếng ong bị loại bởi một mô hình riêng (LightGBM, 322 đặc trưng).
2. Mỗi phút thành 522 đặc trưng tả *độ dao động* của phổ âm. Mức trung bình của độ to và màu âm bị bỏ, vì chúng đi theo micro; chỉ giữ phần chúng dao động.
3. Hồi quy logistic (C = 0,01) và rừng ngẫu nhiên (400 cây, lá 15) cho ba con số cộng lại bằng 1: có chúa, mất chúa, chúa mới chưa được nhận. Đó là điểm, [không phải phần trăm chắc chắn](../../docs/phan_bien.md#41-điểm-của-máy-có-phải-là-phần-trăm-chắc-chắn-không). Lấy trung bình hai mô hình.
4. Điểm thô là logit của "không phải có chúa". Trừ điểm trung bình của các bản ghi làm mốc.
5. Lấy trung bình 24 giờ gần nhất, không tính bản ghi làm mốc, rồi so với hai vạch: 0,1201 là theo dõi, 0,2366 là báo động.

Hai vạch được đặt sao cho 80% và 90% số giờ yên ổn trên tổ lạ không bị nhắc. Mức đó tính cả các phút bị lỗi của dữ liệu gốc; bỏ chúng đi thì còn 75% và 87%.

**522 đặc trưng gồm những gì.** Mỗi đoạn 5 giây được đo riêng; một phút lấy trung bình của 12 đoạn và độ lệch chuẩn giữa 12 đoạn đó.

| Đo gì | Tên cột | Trung bình trong phút | Dao động giữa 12 đoạn |
| --- | --- | ---: | ---: |
| Mỗi dải tần to nhỏ thất thường tới đâu | `band_std` | 64 | 64 |
| Mỗi dải tần đổi nhanh tới đâu sau 20 ms | `band_flux` | 64 | 64 |
| Tiếng ong lên xuống theo nhịp nào: 6 vùng tần số, 8 nhịp từ 0,5 đến 25 Hz | `mod` | 48 | 48 |
| Dáng phổ thay đổi tới đâu | `mfcc_std` | 20 | 20 |
| Dáng phổ đổi nhanh tới đâu | `delta_mean` | 20 | 20 |
| Màu âm: dải nào to hơn dải nào | `band_mean`, `mfcc_mean` | bỏ | 84 |
| Độ to | `level_*`, `crest_db` | bỏ | 6 |
| **Tổng** | | **216** | **306** |

**Các thông số còn lại**

- *Phổ âm:* 8 kHz, FFT 512 điểm (64 ms), bước 20 ms, 64 dải Mel từ 50 đến 4.000 Hz.
- *Trước khi học:* ô trống thay bằng trung vị, mọi cột đưa về cùng thang.
- *Khi học:* hai mô hình đều cân theo trạng thái ong chúa, không cân theo tổ. Mỗi nút của rừng xét căn bậc hai số cột; hạt giống 42.
- *Mã:* [`features.py`](../../src/beehive/features.py) tính đặc trưng, [`06_export.py`](../../scripts/06_export.py) học và đóng gói.

## Kết quả

> **Mục tiêu:** xem cùng lúc con số đẹp và con số chưa đẹp.\
> **Điểm nhấn:** chỉ dòng đầu là nhận ra được; hai dòng cuối là lý do mô hình chưa được gọi là "phát hiện mất chúa".

| Phép thử | AUROC | Khoảng 95% | Câu mất chúa | Câu hồi phục |
| --- | ---: | ---: | ---: | ---: |
| Tổ chưa nghe | 0,81 | 0,70–0,91 | 0,78 | 0,82 |
| Máy ghi chưa nghe (tổ S3 xếp ngược) | 0,69 | 0,56–0,82 | 0,61 | 0,71 |
| Đợt thay chúa chưa nghe | 0,59 | 0,45–0,73 | 0,58 | 0,60 |
| Trại chưa nghe (UrBAN, Montréal) | 0,56 | 0,45–0,73 | | |

**0,81 tùy vào lúc lấy mốc.** Con số ấy dùng mười hai giờ đầu của mỗi tổ. Lấy mười hai giờ khỏe khác thì ở giữa là 0,76, chín phần mười số cách nằm giữa 0,64 và 0,84. Hai mốc của cùng một tổ cho đèn khác màu ở 36 trong 100 giờ ([câu 40 phần phản biện](../../docs/phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)).

**So với mốc đơn giản nhất.** Một con số duy nhất, chọn trong 24 con số mà không nhìn tổ đem chấm, được 0,67 ở tổ lạ, 0,69 ở máy ghi lạ và 0,66 ở đợt lạ. Vậy 522 đặc trưng chỉ có ích rõ ở tổ lạ ([câu 7 phần phản biện](../../docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)).

Tính cả khâu chọn mô hình giữa 24 cấu hình, con số trên tổ lạ là 0,77. Bỏ các đoạn bị lỗi lúc chấm thì là 0,78. Tính lại bảng này: `python scripts/check_report.py`; học lại ba dòng đầu: `python scripts/check_training.py`.

## Vì sao mô hình báo

> **Mục tiêu:** đọc được lý do đứng sau một lần báo, và biết lý do đó nói được gì.\
> **Điểm nhấn:** lý do chỉ ra máy dựa vào đâu, không chứng minh tổ mất chúa: 74 trong 77 giờ đỏ báo nhầm cũng dựa vào đúng dải này.

Mỗi điểm được chia thành bảy phần cộng lại đúng bằng nó: sáu dải tần và một phần cho dáng chung của cả phổ (quy tắc Shapley, [`explain.py`](../../src/beehive/explain.py)). `analyze` trả bảy phần đó trong mỗi kết quả, `monitor` gộp chúng cho cả ngày. Phép thử, giới hạn và cách tự kiểm nằm ở [câu 7 phần phản biện](../../docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa).

## Dữ liệu học

> **Mục tiêu:** biết mô hình đã nghe gì, để đoán nó sẽ lạ lẫm với gì.\
> **Điểm nhấn:** một nơi, một mùa hè, hai máy ghi cùng kiểu, hai ngày bắt chúa.

- **Trạng thái ong chúa:** [Smart Bee Colony Monitor](https://www.kaggle.com/datasets/annajyang/beehive-sounds) (CC0), 4 tổ ở California, tháng 6 và 7/2022. Chúa bị bắt đi ngày 8/6 và 25/6, mỗi ngày hai tổ, rồi tổ này được thả chúa của tổ kia. Trong lúc chờ đàn nhận chúa, tổ bị mở mỗi ngày. Giờ "đàn đã nhận chúa" do người xem phim định: nếu nó sớm quá một ngày thì 0,81 còn 0,76, học lại còn 0,63 ([câu 5](../../docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)).
- **Máy ghi:** hai chiếc cùng thiết kế, ESP32 với micro INMP441 và cảm biến BME280. Bộ dữ liệu không ghi máy nằm ở đâu trong thùng.
- **Có tiếng ong hay không:** thêm [NU-Hive](https://doi.org/10.5281/zenodo.1321278) (CC BY 4.0), 2 tổ. Bước này thô: AUROC 0,68, chỉ loại được 19% số đoạn vắng ong.
- **Lỗi có sẵn:** 1.135 trong 7.100 đoạn một phút của bộ này là 4,2 giây lặp lại cho đủ phút. Mô hình đang phát hành đã học cả các đoạn đó; học lại khi bỏ chúng thì 0,90 trên tổ lạ nhưng vẫn 0,57 ở trại mới, nên chưa thay ([câu 5](../../docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)). Bản ghi nào của bộ này cũng mở đầu bằng 0,4 giây tiếng bật máy ([câu 26](../../docs/phan_bien.md#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)).
- **Không dùng để học:** nhiệt độ, độ ẩm, thời tiết (chúng nhớ lịch thí nghiệm); dữ liệu Bulić (không ghi giấy phép); UrBAN (chỉ để chấm).

## Dùng trong Python

> **Mục tiêu:** từ bản ghi tới kết luận trong ngày.\
> **Điểm nhấn:** gọi `monitor` để lấy kết luận; kết quả của `analyze` chỉ là một bản ghi.

```python
import sys
sys.path.insert(0, "src")
from pathlib import Path
from beehive.inference import HiveAnalyzer, decode, monitor

model = HiveAnalyzer.load()
notebook = []
for i, name in enumerate(["s4-queenright0-1", "s4-queenright0-2", "s4-queenless1-1", "s4-queenless1-2"]):
    y, sr = decode(Path(f"web/static/samples/{name}.ogg").read_bytes())
    verdict = model.analyze(y, sr)["verdict"]
    notebook.append({"t": f"2026-06-{1 + 10 * (i > 1):02d}T{8 + i}:00", "score_raw": verdict["score_raw"], "mark": i < 2})

day = monitor(notebook, model.card["rules"])
print(day["title"], day["score"], day["close_call"])
```

Ví dụ này in `Cần theo dõi` kèm ba lý do chưa chắc, vì chỉ có hai bản ghi làm mốc và hai bản ghi trong ngày. Dùng thật cần đủ 12 bản ghi mốc và ít nhất 8 bản ghi mỗi ngày.

## Các tệp

> **Mục tiêu:** biết mở tệp nào, và mở an toàn.\
> **Điểm nhấn:** `gbm.joblib` là tệp pickle: chỉ mở bản tải từ kho này và kiểm mã băm trước.

| Tệp | Là gì | SHA-256 |
| --- | --- | --- |
| `gbm.joblib` | Hai mô hình, 8 MB. Cần scikit-learn 1.5.0 và LightGBM 4.6.0 | `efb3b0a7d979bf83d70db2fc0960dd3bdc12cd65a5f6d5bbb56f7abf9296401e` |
| `card.json` | Bộ luật, ngưỡng, độ tin đã đo | `613289f976f955738e3784d94cda7aa073aee213bc496797fc579c2562b31951` |
| [`nghe-to.bin`](../../web/static/model/nghe-to.bin) | Cùng mô hình cho trình duyệt, 1,3 MB, không phải pickle | `bcfa635b5357e1768485de73a8f4c02596b23bcf3745d40b5493980177b13ca5` |

Mô hình chỉ được thay khi qua [điều kiện nhận một thay đổi](../../docs/quan_ly_van_hanh.md#7-điều-kiện-nhận-một-thay-đổi).
